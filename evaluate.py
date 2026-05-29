"""
FairGIN evaluation script.
Loads a trained checkpoint and reports full cold-start metrics on V_B stations.
"""

import argparse
import numpy as np
import torch

from data.dataset import load_dataset
from models.fairgin import FairGIN
from utils.metrics import (
    mae, rmse, region_fairness_gap,
    individual_fairness_gap, spearman_rho, deployment_score,
)


def evaluate(config_path, checkpoint_path, alpha=None):
    data, cfg, meta = load_dataset(config_path)
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    ckpt   = torch.load(checkpoint_path, map_location=device, weights_only=False)
    sp_dim = data.x_sp.shape[1]
    tp_dim = data.x_tp.shape[1]

    model = FairGIN(
        sp_in_dim=sp_dim,
        tp_in_dim=tp_dim,
        hidden_dim=cfg['model']['hidden_dim'],
        num_gcn_layers=cfg['model']['num_gcn_layers'],
        dropout=cfg['model']['dropout']
    ).to(device)
    model.load_state_dict(ckpt['model_state_dict'])
    model.eval()

    data = data.to(device)
    N     = data.num_existing
    total = data.x_sp.shape[0]

    # Cold-start inference: V_A has full history, V_B has no temporal data
    existing_mask = torch.zeros(total, dtype=torch.bool, device=device)
    existing_mask[:N] = True
    new_mask = ~existing_mask

    with torch.no_grad():
        y_pred = model(
            data.x_sp, data.x_tp,
            data.edge_index, data.edge_weight,
            existing_mask, new_mask
        )

    yn  = y_pred[new_mask].cpu().numpy()
    yt  = data.y[new_mask].cpu().numpy()
    inc = data.income[new_mask].cpu().numpy()         # 0=G-, 1=G+
    pop = data.population[new_mask].cpu().numpy()

    # ── Prediction quality ────────────────────────────────────────────────
    m_mae  = mae(yn, yt)
    m_rmse = rmse(yn, yt)

    # ── Fairness metrics ──────────────────────────────────────────────────
    m_rfg = region_fairness_gap(yn, inc, pop)

    # Individual fairness gap: continuous income weights
    # Treat income group as a weight proxy (0 → G-, 1 → G+)
    w_plus  = inc.astype(float)
    w_minus = (1.0 - inc).astype(float)
    m_ifg = individual_fairness_gap(yn, w_plus, w_minus, pop)

    # Spearman correlation between predicted demand and income group
    rho, pval = spearman_rho(yn, inc.astype(float))

    # ── Deployment equity ─────────────────────────────────────────────────
    _alpha = alpha if alpha is not None else cfg['deployment']['alpha']
    top_k  = cfg['deployment']['top_k']

    _, ranked_fair   = deployment_score(yn, inc, alpha=_alpha)
    _, ranked_demand = deployment_score(yn, inc, alpha=0.0)

    def equity_ratio(ranked, income, k):
        return float((income[ranked[:k]] == 0).sum() / k)

    M = len(yn)

    # ── Report ────────────────────────────────────────────────────────────
    print('\n' + '=' * 60)
    print(f'Evaluation  |  checkpoint: {checkpoint_path}')
    print(f'New stations: M={M}  (G+={(inc==1).sum()}, G-={(inc==0).sum()})')
    print('=' * 60)

    print('\n── Prediction Quality ──────────────────────────────────────')
    print(f'  MAE  : {m_mae:.4f}')
    print(f'  RMSE : {m_rmse:.4f}')

    print('\n── Fairness Metrics ─────────────────────────────────────────')
    print(f'  RFG            : {m_rfg:+.4f}  (>0 favours G+, <0 favours G-)')
    print(f'  |RFG|          : {abs(m_rfg):.4f}  (lower is fairer)')
    print(f'  IFG            : {m_ifg:+.4f}')
    print(f'  Spearman ρ     : {rho:+.4f}  (p={pval:.3f})')

    print(f'\n── Deployment Equity  (α={_alpha}) ───────────────────────────')
    print(f'  {"k":>4}  {"Demand-only  G-":>16}  {"FairGIN  G-":>12}  {"Δ":>6}')
    ks = sorted({3, 5, 10, 15, 20, top_k} & set(range(1, M + 1)))
    for k in ks:
        r_d = equity_ratio(ranked_demand, inc, k)
        r_f = equity_ratio(ranked_fair,   inc, k)
        mark = '  ← top_k' if k == top_k else ''
        print(f'  {k:>4}  {r_d:>16.3f}  {r_f:>12.3f}  {r_f - r_d:>+6.3f}{mark}')

    print('\n── Group-level Demand ───────────────────────────────────────')
    gp_pred = yn[inc == 1]
    gm_pred = yn[inc == 0]
    gp_true = yt[inc == 1]
    gm_true = yt[inc == 0]
    print(f'  G+  pred mean={gp_pred.mean():.4f}  true mean={gp_true.mean():.4f}')
    print(f'  G-  pred mean={gm_pred.mean():.4f}  true mean={gm_true.mean():.4f}')
    print('=' * 60 + '\n')

    return {
        'MAE': m_mae, 'RMSE': m_rmse,
        'RFG': m_rfg, 'IFG': m_ifg, 'Spearman_rho': rho,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--config',     type=str,   default='config/nyc.yaml')
    parser.add_argument('--checkpoint', type=str,   default='checkpoints/best_model.pt')
    parser.add_argument('--alpha',      type=float, default=None)
    args = parser.parse_args()
    evaluate(args.config, args.checkpoint, args.alpha)
