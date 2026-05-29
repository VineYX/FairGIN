"""
Sensitivity: ESIT mask ratio rho  ->  figures/sensitivity_esit.{png,pdf}
"""
import matplotlib.pyplot as plt
import numpy as np
import os

rho    = [0.05, 0.10, 0.15, 0.20, 0.25]
mae    = [2.56,  2.38,  2.23,  2.34,  2.58]
rfg    = [1.48,  1.31,  1.14,  1.22,  1.39]
x      = np.arange(len(rho))
labels = ['0.05', '0.10', '0.15', '0.20', '0.25']

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
os.makedirs(OUT, exist_ok=True)

fig, ax = plt.subplots(figsize=(6, 4))

ax.plot(x, mae, marker='o', color='#4472C4', linewidth=2.5,
        markersize=8, label='MAE')
ax.plot(x, rfg, marker='s', color='#ED7D31', linewidth=2.5,
        markersize=8, label='RFG')

ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=13)
ax.set_ylim(0.85, 2.85)
ax.tick_params(axis='y', labelsize=13)
ax.grid(True, linestyle='--', alpha=0.5)
ax.legend(loc='center right', fontsize=18, frameon=True)

plt.tight_layout()
base = os.path.join(OUT, 'sensitivity_esit')
plt.savefig(base + '.png', dpi=300, bbox_inches='tight')
print(f'Saved {base}.png')
plt.close()
