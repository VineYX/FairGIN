import numpy as np
import torch
from torch_geometric.data import Data
from data.preprocessing import _haversine_matrix
from sklearn.metrics.pairwise import cosine_similarity


def _cosine_sim_matrix(A, B):
    """Vectorised cosine similarity between rows of A and rows of B. Returns [N, M]."""
    A_n = A / (np.linalg.norm(A, axis=1, keepdims=True) + 1e-8)
    B_n = B / (np.linalg.norm(B, axis=1, keepdims=True) + 1e-8)
    return A_n @ B_n.T


def build_dynamic_graph(existing_df, new_df,
                        spatial_feats_A, spatial_feats_B,
                        temporal_feats_A,
                        alpha=0.4, beta=0.3, gamma=0.3,
                        distance_threshold=1500):
    """
    Build the asymmetric dynamic bike-sharing graph.

    Edge types:
      Existing → Existing: α·sim_sp + β·dist_decay + γ·sim_tp
      Existing → New:      α·sim_sp + β·dist_decay
      New → Existing:      α·sim_sp + β·dist_decay
      New → New:           excluded (no OD semantics for unobserved stations)

    Fully vectorised: no Python-level station×station loops.
    """
    N = len(existing_df)
    M = len(new_df)
    total = N + M

    all_lats = np.concatenate([existing_df['lat'].values, new_df['lat'].values])
    all_lons = np.concatenate([existing_df['lon'].values, new_df['lon'].values])
    all_sp   = np.concatenate([spatial_feats_A, spatial_feats_B], axis=0)

    # ── Distance matrix [total, total] in metres ──────────────────────────
    dist_mat = _haversine_matrix(all_lats, all_lons, all_lats, all_lons)

    # ── Spatial cosine similarity [total, total] ──────────────────────────
    sim_sp = _cosine_sim_matrix(all_sp, all_sp)

    # ── Distance-decay weight [total, total] ─────────────────────────────
    dist_decay = np.maximum(0.0, 1.0 - dist_mat / distance_threshold)

    # ── Temporal cosine similarity (A×A only) [total, total] ─────────────
    tp_norm = temporal_feats_A / (np.linalg.norm(temporal_feats_A, axis=1, keepdims=True) + 1e-8)
    sim_tp_AA = tp_norm @ tp_norm.T           # [N, N]
    sim_tp = np.zeros((total, total), dtype=np.float32)
    sim_tp[:N, :N] = sim_tp_AA

    # ── Edge weight matrix ────────────────────────────────────────────────
    w = alpha * sim_sp + beta * dist_decay    # base (no temporal)
    aa_mask = np.zeros((total, total), dtype=bool)
    aa_mask[:N, :N] = True
    w[aa_mask] += gamma * sim_tp[aa_mask]     # add temporal for A→A edges

    # ── Validity mask ─────────────────────────────────────────────────────
    within_dist = dist_mat <= distance_threshold
    not_self    = ~np.eye(total, dtype=bool)
    is_existing = np.arange(total) < N
    # Exclude new→new edges
    nn_mask = (~is_existing)[:, None] & (~is_existing)[None, :]
    valid = within_dist & not_self & ~nn_mask & (w > 0)

    # ── Collect edges ─────────────────────────────────────────────────────
    rows, cols = np.where(valid)
    weights    = w[rows, cols].astype(np.float32)

    edge_index  = torch.tensor(np.stack([rows, cols], axis=0), dtype=torch.long)
    edge_weight = torch.tensor(weights, dtype=torch.float32)

    node_type = torch.zeros(total, dtype=torch.long)
    node_type[N:] = 1      # 0 = existing, 1 = new

    return edge_index, edge_weight, node_type


def build_graph_data(existing_df, new_df,
                     spatial_feats_A, spatial_feats_B,
                     temporal_feats_A, demand_A,
                     income_labels_A, income_labels_B,
                     population_A, population_B,
                     cfg, demand_B=None):
    """
    Assemble a PyG Data object for the full expanding graph.
    """
    edge_index, edge_weight, node_type = build_dynamic_graph(
        existing_df, new_df,
        spatial_feats_A, spatial_feats_B,
        temporal_feats_A,
        alpha=cfg['graph']['alpha'],
        beta=cfg['graph']['beta'],
        gamma=cfg['graph']['gamma'],
        distance_threshold=cfg['graph']['distance_threshold']
    )

    N = len(existing_df)
    sp_A = torch.tensor(spatial_feats_A, dtype=torch.float32)
    sp_B = torch.tensor(spatial_feats_B, dtype=torch.float32)
    tp_A = torch.tensor(temporal_feats_A, dtype=torch.float32)
    tp_B = torch.zeros(len(new_df), temporal_feats_A.shape[1], dtype=torch.float32)

    x_sp = torch.cat([sp_A, sp_B], dim=0)
    x_tp = torch.cat([tp_A, tp_B], dim=0)

    y_A = torch.tensor(demand_A, dtype=torch.float32)
    y_B = torch.tensor(demand_B, dtype=torch.float32) if demand_B is not None \
          else torch.zeros(len(new_df), dtype=torch.float32)
    y = torch.cat([y_A, y_B], dim=0)

    income = torch.tensor(
        list(income_labels_A) + list(income_labels_B), dtype=torch.long
    )
    population = torch.tensor(
        list(population_A) + list(population_B), dtype=torch.float32
    )

    data = Data(
        x_sp=x_sp,
        x_tp=x_tp,
        y=y,
        edge_index=edge_index,
        edge_weight=edge_weight,
        node_type=node_type,
        income=income,
        population=population,
        num_existing=N
    )
    return data
