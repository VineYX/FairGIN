"""
Sensitivity: fairness weight lambda_fair  ->  figures/sensitivity_lambda.{png,pdf}
"""
import matplotlib.pyplot as plt
import numpy as np
import os

lam    = [0.0,  0.1,  0.3,  0.5,  0.8,  1.0]
mae    = [2.28, 2.25, 2.23, 2.26, 2.34, 2.47]
rfg    = [1.93, 1.52, 1.14, 1.09, 1.07, 1.06]
x      = np.arange(len(lam))
labels = ['0.0', '0.1', '0.3', '0.5', '0.8', '1.0']

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
os.makedirs(OUT, exist_ok=True)

fig, ax = plt.subplots(figsize=(6, 4))

ax.plot(x, mae, marker='o', color='#4472C4', linewidth=2.5,
        markersize=8, label='MAE')
ax.plot(x, rfg, marker='s', color='#ED7D31', linewidth=2.5,
        markersize=8, label='RFG')

ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=13)
ax.set_ylim(0.75, 2.55)
ax.tick_params(axis='y', labelsize=13)
ax.grid(True, linestyle='--', alpha=0.5)
ax.legend(loc='center right', fontsize=18, frameon=True)

plt.tight_layout()
base = os.path.join(OUT, 'sensitivity_lambda')
plt.savefig(base + '.png', dpi=300, bbox_inches='tight')
print(f'Saved {base}.png')
plt.close()
