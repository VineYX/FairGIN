import torch
import torch.nn.functional as F


def obs_loss(y_pred, y_true, mask):
    """L_obs = (1/|V_A'|) Σ (ŷ_i - y_i)²  — paper §IV.D"""
    return F.mse_loss(y_pred[mask], y_true[mask])


def sim_loss(y_pred, y_true, mask):
    """L_sim = (1/|V_B'|) Σ (ŷ_j - y_j)²  — paper §IV.D"""
    return F.mse_loss(y_pred[mask], y_true[mask])


def fairness_loss(y_pred, y_true, income, population, pseudo_new_mask):
    """
    L_fair = |mean_{G+}(ŷ/p) - mean_{G-}(ŷ/p)|  — paper §IV.D

    p_i is the globally-normalised population weight (consistent with the RFG
    evaluation metric), so both training and evaluation measure the same quantity.
    Soft group membership keeps the computation fully differentiable even when
    one income group has no pseudo-new stations in a given ESIT draw.
    """
    y_hat = y_pred[pseudo_new_mask]
    inc   = income[pseudo_new_mask].float()
    pop   = population[pseudo_new_mask].clamp(min=1e-6)

    per_capita = y_hat / pop              # [M'] – globally-normalised per-capita

    w_plus  = (inc == 1).float()
    w_minus = (inc == 0).float()

    # Differentiable group means: clamp denominator to avoid NaN on empty groups
    mean_plus  = (w_plus  * per_capita).sum() / w_plus.sum().clamp(min=1.0)
    mean_minus = (w_minus * per_capita).sum() / w_minus.sum().clamp(min=1.0)

    return torch.abs(mean_plus - mean_minus)


def total_loss(y_pred, y_true, income, population,
               existing_mask, pseudo_new_mask,
               lambda_sim, lambda_fair):
    l_obs  = obs_loss(y_pred, y_true, existing_mask)
    l_sim  = sim_loss(y_pred, y_true, pseudo_new_mask)
    l_fair = fairness_loss(y_pred, y_true, income, population, pseudo_new_mask)
    return l_obs + lambda_sim * l_sim + lambda_fair * l_fair, l_obs, l_sim, l_fair
