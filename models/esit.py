import torch
import numpy as np


def apply_esit(data, mask_ratio=0.15, seed=None):
    """
    Expansion-Simulated Increment Training (ESIT).

    Randomly designates `mask_ratio` of existing stations (V_A) as
    pseudo-new nodes for one training step: their temporal demand features
    are zeroed while their true demand labels are retained as L_sim targets.

    Args:
        data:        PyG Data with fields x_sp, x_tp, num_existing
        mask_ratio:  fraction of V_A to mask as pseudo-new  (0 < ratio < 1)
        seed:        optional int for reproducible draws (e.g. validation)

    Returns:
        x_tp_sim:        [N+M, T]  — x_tp with pseudo-new rows zeroed
        existing_mask:   bool [N+M] — truly observed nodes this step (V_A')
        pseudo_new_mask: bool [N+M] — simulated new nodes (V_B')
        true_new_mask:   bool [N+M] — real new stations (always cold-start)
    """
    if not (0.0 < mask_ratio < 1.0):
        raise ValueError(f"mask_ratio must be in (0, 1), got {mask_ratio}")

    if seed is not None:
        torch.manual_seed(seed)
        np.random.seed(seed)

    N     = data.num_existing
    total = data.x_sp.shape[0]

    if N < 2:
        raise ValueError(f"Need at least 2 existing stations for ESIT, got {N}")

    n_mask = max(1, int(N * mask_ratio))
    perm   = torch.randperm(N)
    masked_idx = perm[:n_mask]

    existing_mask = torch.ones(total, dtype=torch.bool)
    existing_mask[masked_idx] = False
    existing_mask[N:] = False            # real new stations are never "observed"

    pseudo_new_mask = torch.zeros(total, dtype=torch.bool)
    pseudo_new_mask[masked_idx] = True

    true_new_mask = torch.zeros(total, dtype=torch.bool)
    true_new_mask[N:] = True

    x_tp_sim = data.x_tp.clone()
    x_tp_sim[masked_idx] = 0.0          # zero temporal features of pseudo-new stations

    return x_tp_sim, existing_mask, pseudo_new_mask, true_new_mask
