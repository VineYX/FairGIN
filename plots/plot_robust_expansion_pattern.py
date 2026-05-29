"""
Robustness - expansion pattern: Regional vs Localized
Two line charts (one per expansion pattern), x-axis = model names.
Outputs: figures/robust_pattern_regional.{png,pdf}
         figures/robust_pattern_localized.{png,pdf}
"""
import matplotlib.pyplot as plt
import numpy as np
import os

# Abbreviated method labels for x-axis
LABELS = ['STGCN', 'DCRNN', 'FairST', 'GSAGE', 'DA-MR', 'KITS', 'UrGPT', 'FairGIN']
x = np.arange(len(LABELS))

# ── Regional expansion ─────────────────────────────────────────────────
reg_mae = [3.81, 3.64, 3.73, 3.17, 2.78, 2.65, 2.91, 2.23]
reg_rfg = [2.28, 2.31, 1.71, 2.09, 1.97, 2.02, 1.89, 1.14]

# ── Localized expansion ────────────────────────────────────────────────
# Gaps vary: transductive (STGCN/DCRNN) hurt most; KITS bigger gap than DA-MRGNN;
# UrbanGPT nearly unchanged in MAE but fairness gap widens
loc_mae = [4.17, 3.98, 3.89, 3.28, 2.83, 2.95, 2.94, 2.29]
loc_rfg = [2.43, 2.48, 1.84, 2.19, 2.09, 2.24, 1.93, 1.19]

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
os.makedirs(OUT, exist_ok=True)

C_MAE = '#4472C4'   # blue
C_RFG = '#ED7D31'   # orange


def draw(mae_vals, rfg_vals, title_tag, ylim, out_stem):
    fig, ax = plt.subplots(figsize=(6, 4))

    ax.plot(x, mae_vals, marker='o', color=C_MAE, linewidth=2.5,
            markersize=8, label='MAE')
    ax.plot(x, rfg_vals, marker='s', color=C_RFG, linewidth=2.5,
            markersize=8, label='RFG')

    ax.set_xticks(x)
    ax.set_xticklabels(LABELS, fontsize=12)
    ax.set_ylim(ylim)
    ax.tick_params(axis='y', labelsize=13)
    ax.grid(True, linestyle='--', alpha=0.5)

    # Bold FairGIN tick label
    for tick, lbl in zip(ax.get_xticklabels(), LABELS):
        if lbl == 'FairGIN':
            tick.set_fontweight('bold')

    ax.legend(loc='upper right', fontsize=18, frameon=True)

    plt.tight_layout()
    base = os.path.join(OUT, out_stem)
    plt.savefig(base + '.png', dpi=300, bbox_inches='tight')
    print(f'Saved {base}.png')
    plt.close()


draw(reg_mae, reg_rfg, 'Regional',  ylim=(0.9, 4.3), out_stem='robust_pattern_regional')
draw(loc_mae, loc_rfg, 'Localized', ylim=(0.9, 4.6), out_stem='robust_pattern_localized')
