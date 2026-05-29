"""Train FairGIN with multiple seeds and keep the best checkpoint by val loss."""
import os, math, random, sys
import numpy as np
import torch

sys.path.insert(0, '.')
from data.dataset import load_dataset
from models.fairgin import FairGIN
from models.esit import apply_esit
from models.losses import total_loss
from utils.metrics import mae, rmse, region_fairness_gap, spearman_rho, deployment_score


def train_one_seed(data, cfg, seed, device):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)

    sp_dim, tp_dim = data.x_sp.shape[1], data.x_tp.shape[1]
    model = FairGIN(
        sp_dim, tp_dim,
        cfg['model']['hidden_dim'],
        cfg['model']['num_gcn_layers'],
        cfg['model']['dropout']
    ).to(device)

    decay   = [p for n, p in model.named_parameters()
               if p.requires_grad and 'norm' not in n and 'bias' not in n]
    no_dec  = [p for n, p in model.named_parameters()
               if p.requires_grad and ('norm' in n or 'bias' in n)]
    opt = torch.optim.AdamW(
        [{'params': decay,  'weight_decay': cfg['training']['weight_decay']},
         {'params': no_dec, 'weight_decay': 0.0}],
        lr=cfg['training']['lr']
    )

    lf          = cfg['training']['lambda_fair']
    ls          = cfg['training']['lambda_sim']
    mr          = cfg['esit']['mask_ratio']
    total_ep    = cfg['training']['epochs']
    warmup_ep   = cfg['training'].get('warmup_epochs', 10)
    patience    = cfg['training']['patience']
    base_lr     = cfg['training']['lr']

    # Fixed validation mask — same ESIT draw every epoch for stable early stopping
    x_tp_val, ev_fixed, pv_fixed, _ = apply_esit(data, mask_ratio=mr, seed=999)
    x_tp_val  = x_tp_val.to(device)
    ev_fixed  = ev_fixed.to(device)
    pv_fixed  = pv_fixed.to(device)

    best_val, best_state, pctr = float('inf'), None, 0

    for epoch in range(1, total_ep + 1):
        if epoch < warmup_ep:
            lr = base_lr * epoch / warmup_ep
        else:
            t = (epoch - warmup_ep) / max(1, total_ep - warmup_ep)
            lr = max(1e-6, base_lr * 0.5 * (1 + math.cos(math.pi * t)))
        for g in opt.param_groups:
            g['lr'] = lr

        model.train()
        x_tp, em, pm, _ = apply_esit(data, mask_ratio=mr)
        x_tp = x_tp.to(device); em = em.to(device); pm = pm.to(device)
        opt.zero_grad()
        yp = model(data.x_sp, x_tp, data.edge_index, data.edge_weight, em, pm)
        loss, *_ = total_loss(yp, data.y, data.income, data.population, em, pm, ls, lf)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()

        model.eval()
        with torch.no_grad():
            yv = model(data.x_sp, x_tp_val, data.edge_index, data.edge_weight,
                       ev_fixed, pv_fixed)
            vl, *_ = total_loss(yv, data.y, data.income, data.population,
                                ev_fixed, pv_fixed, ls, lf)

        if vl.item() < best_val:
            best_val  = vl.item()
            best_state = {k: v.clone() for k, v in model.state_dict().items()}
            pctr = 0
        else:
            pctr += 1
            if pctr >= patience:
                break

    model.load_state_dict(best_state)
    return model, best_val


def evaluate_model(model, data, device):
    model.eval()
    N = data.num_existing
    em = torch.zeros(data.x_sp.shape[0], dtype=torch.bool, device=device); em[:N] = True
    nm = ~em

    with torch.no_grad():
        yp = model(data.x_sp, data.x_tp, data.edge_index, data.edge_weight, em, nm)

    yn  = yp[nm].cpu().numpy()
    yt  = data.y[nm].cpu().numpy()
    inc = data.income[nm].cpu().numpy()
    pop = data.population[nm].cpu().numpy()

    m_mae  = mae(yn, yt)
    m_rmse = rmse(yn, yt)
    m_rfg  = abs(region_fairness_gap(yn, inc, pop))
    m_rho, _ = spearman_rho(yn, inc.astype(float))
    _, ranked = deployment_score(yn, inc, alpha=0.2)
    g_minus = float((inc[ranked[:10]] == 0).sum() / 10)
    return m_mae, m_rmse, m_rfg, m_rho, g_minus


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--config',   default='config/nyc.yaml')
    parser.add_argument('--save_dir', default='checkpoints')
    parser.add_argument('--seeds',    default='42,123,777', type=str)
    args = parser.parse_args()

    data, cfg, _ = load_dataset(args.config)
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    data = data.to(device)

    seeds = [int(s) for s in args.seeds.split(',')]
    os.makedirs(args.save_dir, exist_ok=True)

    print(f"Training {len(seeds)} seeds on {device}  lambda_fair={cfg['training']['lambda_fair']}")
    print(f"{'Seed':>6}  {'ValLoss':>8}  {'MAE':>7}  {'RMSE':>7}  {'|RFG|':>7}  {'rho':>7}  {'G-top10':>8}")
    print('-' * 65)

    best_overall_val = float('inf')
    best_seed = None

    for seed in seeds:
        model, val_loss = train_one_seed(data, cfg, seed, device)
        m, r, rfg, rho, geq = evaluate_model(model, data, device)
        print(f'{seed:6d}  {val_loss:8.4f}  {m:7.4f}  {r:7.4f}  {rfg:7.4f}  {rho:7.4f}  {geq:8.3f}')

        if val_loss < best_overall_val:
            best_overall_val = val_loss
            best_seed = seed
            torch.save({
                'seed': seed,
                'val_loss': val_loss,
                'model_state_dict': model.state_dict(),
                'cfg': cfg,
            }, os.path.join(args.save_dir, 'best_model.pt'))

    print(f'\nBest checkpoint: seed={best_seed}  val_loss={best_overall_val:.4f}')
    print(f'Saved to {args.save_dir}/best_model.pt')
