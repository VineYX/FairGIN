"""
FairGIN training script.

Changes vs. original:
  - Validation ESIT mask is fixed once (stable early-stopping signal)
  - Periodic evaluation on true V_B stations every `eval_every` epochs
  - Full evaluation on best checkpoint after training completes
  - Tensorboard logs include MAE and |RFG| on V_B stations
"""

import os
import math
import argparse
import random
import numpy as np
import torch
from torch.optim import AdamW
from torch.utils.tensorboard import SummaryWriter
from tqdm import tqdm

from data.dataset import load_dataset
from models.fairgin import FairGIN
from models.esit import apply_esit
from models.losses import total_loss
from utils.metrics import mae, rmse, region_fairness_gap, deployment_score


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def cosine_lr(epoch, total_epochs, warmup_epochs, base_lr, min_lr=1e-6):
    if epoch < warmup_epochs:
        return base_lr * (epoch + 1) / max(1, warmup_epochs)
    t = (epoch - warmup_epochs) / max(1, total_epochs - warmup_epochs)
    return min_lr + (base_lr - min_lr) * 0.5 * (1.0 + math.cos(math.pi * t))


@torch.no_grad()
def eval_new_stations(model, data, device):
    """
    Evaluate on the true new stations (V_B) using the full temporal history
    for V_A — this is the real cold-start inference setting.
    Returns (mae, rmse, rfg) on V_B.
    """
    model.eval()
    N = data.num_existing
    total = data.x_sp.shape[0]

    existing_mask = torch.zeros(total, dtype=torch.bool, device=device)
    existing_mask[:N] = True
    new_mask = ~existing_mask

    y_pred = model(
        data.x_sp, data.x_tp,
        data.edge_index, data.edge_weight,
        existing_mask, new_mask
    )

    yn  = y_pred[new_mask].cpu().numpy()
    yt  = data.y[new_mask].cpu().numpy()
    inc = data.income[new_mask].cpu().numpy()
    pop = data.population[new_mask].cpu().numpy()

    m_mae  = mae(yn, yt)
    m_rmse = rmse(yn, yt)
    m_rfg  = abs(region_fairness_gap(yn, inc, pop))
    return m_mae, m_rmse, m_rfg


def train(config_path, save_dir='checkpoints', eval_every=20):
    data, cfg, meta = load_dataset(config_path)
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    set_seed(cfg['training']['seed'])
    os.makedirs(save_dir, exist_ok=True)
    writer = SummaryWriter(log_dir=os.path.join(save_dir, 'logs'))

    sp_dim = data.x_sp.shape[1]
    tp_dim = data.x_tp.shape[1]

    model = FairGIN(
        sp_in_dim=sp_dim,
        tp_in_dim=tp_dim,
        hidden_dim=cfg['model']['hidden_dim'],
        num_gcn_layers=cfg['model']['num_gcn_layers'],
        dropout=cfg['model']['dropout']
    ).to(device)

    n_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f'Model parameters: {n_params:,}')

    # AdamW with separate decay / no-decay groups (biases and norms get 0 decay)
    decay_params    = [p for n, p in model.named_parameters()
                       if p.requires_grad and 'norm' not in n and 'bias' not in n]
    no_decay_params = [p for n, p in model.named_parameters()
                       if p.requires_grad and ('norm' in n or 'bias' in n)]
    optimizer = AdamW([
        {'params': decay_params,    'weight_decay': cfg['training']['weight_decay']},
        {'params': no_decay_params, 'weight_decay': 0.0},
    ], lr=cfg['training']['lr'])

    data = data.to(device)

    lambda_sim    = cfg['training']['lambda_sim']
    lambda_fair   = cfg['training']['lambda_fair']
    mask_ratio    = cfg['esit']['mask_ratio']
    total_epochs  = cfg['training']['epochs']
    warmup_epochs = cfg['training'].get('warmup_epochs', 10)
    patience      = cfg['training']['patience']
    base_lr       = cfg['training']['lr']

    # Fixed validation ESIT mask — same subset every epoch for a stable
    # early-stopping signal. Using a different seed from training so the
    # val split is never identical to any training draw.
    x_tp_val, ex_v, pn_v, _ = apply_esit(data, mask_ratio=mask_ratio, seed=999)
    x_tp_val = x_tp_val.to(device)
    ex_v     = ex_v.to(device)
    pn_v     = pn_v.to(device)

    best_val_loss    = float('inf')
    patience_counter = 0
    best_ckpt_path   = os.path.join(save_dir, 'best_model.pt')

    print(f'\nTraining on {device} | epochs={total_epochs} | '
          f'warmup={warmup_epochs} | lambda_fair={lambda_fair}')
    print('=' * 65)

    for epoch in tqdm(range(1, total_epochs + 1), desc='Training'):
        # ── LR schedule ───────────────────────────────────────────────────
        lr = cosine_lr(epoch, total_epochs, warmup_epochs, base_lr)
        for g in optimizer.param_groups:
            g['lr'] = lr

        # ── Train step (fresh ESIT draw each epoch) ───────────────────────
        model.train()
        x_tp_sim, existing_mask, pseudo_new_mask, _ = apply_esit(
            data, mask_ratio=mask_ratio
        )
        x_tp_sim        = x_tp_sim.to(device)
        existing_mask   = existing_mask.to(device)
        pseudo_new_mask = pseudo_new_mask.to(device)

        optimizer.zero_grad()
        y_pred = model(
            data.x_sp, x_tp_sim,
            data.edge_index, data.edge_weight,
            existing_mask, pseudo_new_mask
        )
        loss, l_obs, l_sim, l_fair = total_loss(
            y_pred, data.y, data.income, data.population,
            existing_mask, pseudo_new_mask,
            lambda_sim, lambda_fair
        )
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        writer.add_scalar('Loss/train_total', loss.item(), epoch)
        writer.add_scalar('Loss/obs',  l_obs.item(),  epoch)
        writer.add_scalar('Loss/sim',  l_sim.item(),  epoch)
        writer.add_scalar('Loss/fair', l_fair.item(), epoch)
        writer.add_scalar('LR', lr, epoch)

        # ── Validation (fixed ESIT mask) ──────────────────────────────────
        model.eval()
        with torch.no_grad():
            y_pv = model(
                data.x_sp, x_tp_val,
                data.edge_index, data.edge_weight,
                ex_v, pn_v
            )
            val_loss, _, _, _ = total_loss(
                y_pv, data.y, data.income, data.population,
                ex_v, pn_v, lambda_sim, lambda_fair
            )

        writer.add_scalar('Loss/val', val_loss.item(), epoch)

        if val_loss.item() < best_val_loss:
            best_val_loss    = val_loss.item()
            patience_counter = 0
            torch.save({
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
                'val_loss': best_val_loss,
                'cfg': cfg,
            }, best_ckpt_path)
        else:
            patience_counter += 1
            if patience_counter >= patience:
                print(f'\nEarly stopping at epoch {epoch}')
                break

        # ── Periodic evaluation on true V_B (cold-start) ─────────────────
        if epoch % eval_every == 0:
            m_mae, m_rmse, m_rfg = eval_new_stations(model, data, device)
            writer.add_scalar('Eval/MAE',  m_mae,  epoch)
            writer.add_scalar('Eval/RMSE', m_rmse, epoch)
            writer.add_scalar('Eval/RFG',  m_rfg,  epoch)
            print(f'Ep {epoch:03d} | '
                  f'loss={loss.item():.4f}  l_obs={l_obs.item():.4f}  '
                  f'l_sim={l_sim.item():.4f}  l_fair={l_fair.item():.4f}  '
                  f'val={val_loss.item():.4f}  lr={lr:.2e}')
            print(f'         [V_B eval] MAE={m_mae:.4f}  '
                  f'RMSE={m_rmse:.4f}  |RFG|={m_rfg:.4f}')

    writer.close()
    print(f'\nTraining complete. Best val loss: {best_val_loss:.4f}')

    # ── Final evaluation on best checkpoint ───────────────────────────────
    print('\n' + '=' * 65)
    print('Final evaluation on best checkpoint (V_B cold-start stations)')
    print('=' * 65)
    ckpt = torch.load(best_ckpt_path, map_location=device, weights_only=False)
    model.load_state_dict(ckpt['model_state_dict'])

    m_mae, m_rmse, m_rfg = eval_new_stations(model, data, device)

    N  = data.num_existing
    em = torch.zeros(data.x_sp.shape[0], dtype=torch.bool, device=device)
    em[:N] = True
    nm = ~em
    with torch.no_grad():
        y_final = model(data.x_sp, data.x_tp, data.edge_index,
                        data.edge_weight, em, nm)
    yn  = y_final[nm].cpu().numpy()
    inc = data.income[nm].cpu().numpy()

    _, ranked_fair   = deployment_score(yn, inc, alpha=cfg['deployment']['alpha'])
    _, ranked_demand = deployment_score(yn, inc, alpha=0.0)

    def equity_ratio(ranked, income, k):
        return float((income[ranked[:k]] == 0).sum() / k)

    top_k = cfg['deployment']['top_k']
    print(f'MAE  : {m_mae:.4f}')
    print(f'RMSE : {m_rmse:.4f}')
    print(f'|RFG|: {m_rfg:.4f}')
    print(f'\nDeployment equity (G- fraction in top-k, α={cfg["deployment"]["alpha"]}):')
    print(f'  {"k":>4}  {"Demand-only":>12}  {"FairGIN":>10}')
    for k in [3, 5, 10, min(15, nm.sum().item()), min(20, nm.sum().item())]:
        k = int(k)
        if k < 1:
            continue
        r_d = equity_ratio(ranked_demand, inc, k)
        r_f = equity_ratio(ranked_fair,   inc, k)
        print(f'  {k:>4}  {r_d:>12.3f}  {r_f:>10.3f}')
    print('=' * 65)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--config',     type=str, default='config/nyc.yaml')
    parser.add_argument('--save_dir',   type=str, default='checkpoints')
    parser.add_argument('--eval_every', type=int, default=20,
                        help='Evaluate V_B cold-start metrics every N epochs')
    args = parser.parse_args()
    train(args.config, args.save_dir, args.eval_every)
