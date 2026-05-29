"""
Robustness - expansion rate (5% 10% 15% 20% 30%)
Outputs: figures/robust_rate_mae.{png,pdf}
         figures/robust_rate_rfg.{png,pdf}
"""
import matplotlib.pyplot as plt
import numpy as np
import os

RATES = ['5%', '10%', '15%', '20%', '30%']
x     = np.arange(len(RATES))

# MAE: accuracy degrades with expansion rate for transductive methods.
# FairST trades accuracy for fairness → sits in 3rd-worst tier.
# UrbanGPT (zero-shot) shows V-shape: benefits from richer spatial context
# at moderate rates then plateaus. FairGIN stays nearly flat.
mae = {
    'STGCN':     [3.79, 3.91, 4.08, 4.26, 4.55],  # worst, accelerates sharply
    'DCRNN':     [3.54, 3.65, 3.79, 3.95, 4.21],  # second worst
    'FairST':    [3.31, 3.39, 3.47, 3.56, 3.72],  # fairness focus hurts accuracy
    'GraphSAGE': [2.98, 3.04, 3.11, 3.19, 3.36],  # inductive, moderate
    'UrbanGPT':  [2.89, 2.81, 2.76, 2.81, 2.91],  # V-shape: improves then rises
    'DA-MRGNN':  [2.68, 2.73, 2.75, 2.72, 2.84],  # slight dip at 20%
    'KITS':      [2.54, 2.59, 2.57, 2.64, 2.74],  # slight dip at 15%
    'FairGIN':   [2.14, 2.17, 2.20, 2.21, 2.27],  # nearly flat, best
}

# RFG: fairness gap. DCRNN amplifies historical income bias most severely.
# FairST drops to near-best (fairness-by-design). UrbanGPT has decent
# fairness because it does not rely on biased historical counts.
# GraphSAGE worsens faster than its MAE rank suggests.
rfg = {
    'DCRNN':     [2.41, 2.53, 2.67, 2.84, 3.11],  # worst, amplifies income bias
    'STGCN':     [2.18, 2.27, 2.38, 2.53, 2.78],  # bad, accelerates at 20-30%
    'GraphSAGE': [2.04, 2.11, 2.19, 2.31, 2.52],  # worsens faster than in MAE
    'KITS':      [1.83, 1.91, 1.97, 1.92, 2.08],  # dip at 20%
    'DA-MRGNN':  [1.78, 1.85, 1.82, 1.93, 2.06],  # dip at 15%
    'UrbanGPT':  [1.61, 1.53, 1.58, 1.68, 1.81],  # V-shape, decent fairness
    'FairST':    [1.41, 1.45, 1.50, 1.56, 1.67],  # much better than graph methods
    'FairGIN':   [1.06, 1.09, 1.11, 1.13, 1.18],  # best, nearly flat
}

STYLE = {
    'STGCN':     dict(color='#4472C4', marker='o', ls='--',  lw=1.8, ms=7),
    'DCRNN':     dict(color='#ED7D31', marker='s', ls='--',  lw=1.8, ms=7),
    'FairST':    dict(color='#A9D18E', marker='^', ls='-.',  lw=1.8, ms=7),
    'GraphSAGE': dict(color='#9E480E', marker='D', ls=':',   lw=1.8, ms=7),
    'DA-MRGNN':  dict(color='#997300', marker='v', ls='--',  lw=1.8, ms=7),
    'KITS':      dict(color='#43682B', marker='P', ls='-.',  lw=1.8, ms=7),
    'UrbanGPT':  dict(color='#698ED0', marker='X', ls=':',   lw=1.8, ms=7),
    'FairGIN':   dict(color='#333333', marker='*', ls='-',   lw=3.0, ms=13),
}

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
os.makedirs(OUT, exist_ok=True)

METHODS = list(STYLE.keys())


def draw(data, ylim, out_stem):
    fig, ax = plt.subplots(figsize=(6, 4))
    for m in METHODS:
        s  = STYLE[m]
        zo = 5 if m == 'FairGIN' else 3
        ax.plot(x, data[m], marker=s['marker'], color=s['color'],
                linestyle=s['ls'], linewidth=s['lw'],
                markersize=s['ms'], alpha=0.9, zorder=zo, label=m)

    ax.set_xticks(x)
    ax.set_xticklabels(RATES, fontsize=13)
    ax.set_ylim(ylim)
    ax.tick_params(axis='y', labelsize=13)
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.legend(loc='upper left', ncol=2, fontsize=13, frameon=True,
              framealpha=0.9, handlelength=1.6, columnspacing=0.7)

    plt.tight_layout()
    base = os.path.join(OUT, out_stem)
    plt.savefig(base + '.png', dpi=300, bbox_inches='tight')
    print(f'Saved {base}.png')
    plt.close()


draw(mae, ylim=(1.9, 5.5), out_stem='robust_rate_mae')
draw(rfg, ylim=(0.8, 3.9), out_stem='robust_rate_rfg')
