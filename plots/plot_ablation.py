"""
Ablation Study – FairGIN
Two separate figures (NYC / Seattle), style matching TransMod ablation_study_*_line.png:
  - No subplot title
  - Large x/y tick labels (~18 pt)
  - Thick lines, large markers
  - Legend inside plot (lower right)
  - No top/right spines
  - Light dashed grid
Outputs: ../figures/ablation_nyc.pdf  and  ../figures/ablation_seattle.pdf
In LaTeX: combine with two minipages as (a) and (b) inside one figure environment.
"""

import matplotlib.pyplot as plt
import numpy as np
import os

plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.size'] = 18
plt.rcParams['axes.linewidth'] = 1.2

VARIANTS = ['Full', 'w/o TS', 'w/o FL', 'w/o KT', 'w/o ESIT']
x = np.arange(len(VARIANTS))

# ── Data ──────────────────────────────────────────────────────────────
# NYC Citi Bike
nyc_mae = [2.23, 2.41, 2.28, 2.61, 2.84]
nyc_rfg = [1.14, 1.34, 1.93, 1.68, 1.87]

# Seattle Bikeshare
sea_mae = [1.87, 2.02, 1.71, 2.19, 2.23]
sea_rfg = [0.93, 1.29, 1.63, 1.31, 1.53]

COLOR_MAE = '#5B7FA3'
COLOR_RFG = '#D97C7C'

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
os.makedirs(OUT_DIR, exist_ok=True)


def draw(mae_vals, rfg_vals, ylim, out_stem):
    fig, ax = plt.subplots(figsize=(6, 4))

    ax.plot(x, mae_vals, marker='o', color=COLOR_MAE, linewidth=3.0,
            markersize=10, label='MAE', alpha=0.85)
    ax.plot(x, rfg_vals, marker='s', color=COLOR_RFG, linewidth=3.0,
            markersize=10, label='RFG', alpha=0.85)

    ax.set_xticks(x)
    ax.set_xticklabels(VARIANTS, fontsize=16)
    ax.set_ylim(ylim)
    ax.grid(True, alpha=0.25, linestyle='--', linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis='x', which='major', labelsize=16)
    ax.tick_params(axis='y', which='major', labelsize=18)
    ax.legend(loc='lower right', fontsize=20, frameon=True,
              fancybox=False, shadow=False)

    plt.tight_layout()
    base = os.path.join(OUT_DIR, out_stem)
    plt.savefig(base + '.png', dpi=300, bbox_inches='tight')
    print(f'Saved: {base}.png')
    plt.close()


draw(nyc_mae, nyc_rfg, ylim=(0.9, 3.1), out_stem='ablation_nyc')
draw(sea_mae, sea_rfg, ylim=(0.7, 2.6), out_stem='ablation_seattle')
