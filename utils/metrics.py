import numpy as np
from scipy.stats import spearmanr


def mae(y_pred, y_true):
    return float(np.abs(y_pred - y_true).mean())


def rmse(y_pred, y_true):
    return float(np.sqrt(((y_pred - y_true) ** 2).mean()))


def region_fairness_gap(y_pred, income, population):
    """
    RFG = per-capita predicted demand of G+ minus G-.
    A positive value means high-income areas receive more predicted demand.
    income:     0 = G- (below median income), 1 = G+ (above median)
    population: globally normalised population weights (sum to 1 across all stations)
    """
    gplus  = income == 1
    gminus = income == 0

    def per_capita(mask):
        denom = population[mask].sum()
        return float(y_pred[mask].sum() / denom) if denom > 0 else 0.0

    return per_capita(gplus) - per_capita(gminus)


def individual_fairness_gap(y_pred, w_plus, w_minus, population):
    """
    IFG = weighted average per-capita demand for G+ minus G-.
    w_plus, w_minus: continuous income-proportion weights per station (e.g. 0/1 or soft).
    """
    def weighted_pc(w):
        total_w = w.sum()
        if total_w == 0:
            return 0.0
        return float((w * y_pred / np.clip(population, 1e-8, None)).sum() / total_w)

    return weighted_pc(w_plus) - weighted_pc(w_minus)


def spearman_rho(y_pred, income_values):
    """Rank correlation between predicted demand and (continuous) income values."""
    rho, pval = spearmanr(y_pred, income_values)
    return float(rho), float(pval)


def deployment_score(y_pred, income, alpha=0.2):
    """
    Equity-aware deployment score:  Score_j = ŷ_j + α · 1[j ∈ G-]
    Returns (scores, ranked_indices) in descending score order.
    """
    scores = y_pred.copy().astype(float)
    scores[income == 0] += alpha
    ranked = np.argsort(scores)[::-1]
    return scores, ranked


def evaluate_all(y_pred, y_true, income, population,
                 w_plus=None, w_minus=None, income_values=None):
    """
    Compute the full set of FairGIN evaluation metrics.

    income_values: continuous income for Spearman correlation.
                   Defaults to the binary income array cast to float.
    """
    if income_values is None:
        income_values = income.astype(float)
    if w_plus is None:
        w_plus  = income.astype(float)
    if w_minus is None:
        w_minus = (1 - income).astype(float)

    rho, pval = spearman_rho(y_pred, income_values)

    return {
        'MAE':           mae(y_pred, y_true),
        'RMSE':          rmse(y_pred, y_true),
        'RFG':           region_fairness_gap(y_pred, income, population),
        'IFG':           individual_fairness_gap(y_pred, w_plus, w_minus, population),
        'Spearman_rho':  rho,
        'Spearman_pval': pval,
    }
