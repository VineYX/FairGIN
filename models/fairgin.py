import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv

from models.encoders import SpatialEncoder, TemporalEncoder
from models.attention import KnowledgeTransfer


class FairGIN(nn.Module):
    """
    FairGIN: Fairness-aware Graph Inductive Network for bike-sharing demand
    prediction at newly deployed (cold-start) stations.

    Architecture (paper §IV.A–§IV.C):
      Encoding
        V_A (existing): h = ctx_proj([sp(x_sp); tp(x_tp)])   ← spatial + temporal
        V_B (new):      h = sp(x_sp)                          ← spatial only
      Propagation
        L rounds of GCN with Pre-LN residual connections (more stable than Post-LN)
      Knowledge Transfer (V_B only)
        temperature attention → weighted aggregate → Cayley orthogonal → gated fusion
      Prediction
        shared MLP head applied to both V_A and V_B representations
    """

    def __init__(self, sp_in_dim, tp_in_dim, hidden_dim=128,
                 num_gcn_layers=2, dropout=0.3):
        super().__init__()
        self.hidden_dim = hidden_dim

        # ── Encoders ──────────────────────────────────────────────────────
        self.sp_encoder = SpatialEncoder(sp_in_dim, hidden_dim, hidden_dim, dropout)
        self.tp_encoder = TemporalEncoder(tp_in_dim, hidden_dim, hidden_dim, dropout)

        # Fuse [h_sp ; h_tp] → hidden_dim for V_A
        self.ctx_proj = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.GELU(),
        )

        # ── GCN propagation (Pre-LN style) ────────────────────────────────
        self.gcn_layers = nn.ModuleList([
            GCNConv(hidden_dim, hidden_dim) for _ in range(num_gcn_layers)
        ])
        self.gcn_norms = nn.ModuleList([
            nn.LayerNorm(hidden_dim) for _ in range(num_gcn_layers)
        ])
        self.dropout = nn.Dropout(dropout)

        # ── Knowledge Transfer ────────────────────────────────────────────
        self.kt = KnowledgeTransfer(hidden_dim)

        # ── Shared prediction head ────────────────────────────────────────
        self.predictor = nn.Sequential(
            nn.LayerNorm(hidden_dim),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim // 2, 1),
        )

    # ------------------------------------------------------------------ #

    def encode(self, x_sp, x_tp, existing_mask):
        """
        Dual encoding path (paper §IV.A):
          V_A (existing): h = ctx_proj([sp(x_sp); tp(x_tp)])
          V_B (new):      h = sp(x_sp)   — spatial only; temporal is unavailable
        """
        h_sp = self.sp_encoder(x_sp)        # [N+M, d]
        h    = h_sp.clone()

        if existing_mask.any():
            h_tp = self.tp_encoder(x_tp[existing_mask])            # [|V_A'|, d]
            h[existing_mask] = self.ctx_proj(
                torch.cat([h_sp[existing_mask], h_tp], dim=-1)
            )
        return h                             # V_B rows = sp(x_sp) unchanged

    def gcn_forward(self, h, edge_index, edge_weight):
        """
        L rounds of GCN with Pre-LN residual connection.

        Pre-LN form: h ← h + dropout(GELU(GCN(LayerNorm(h), edge)))
        This is more stable than Post-LN during early training and avoids
        the need for careful learning-rate warm-up to prevent large activations.
        """
        for conv, norm in zip(self.gcn_layers, self.gcn_norms):
            h_normed = norm(h)
            h = h + self.dropout(F.gelu(conv(h_normed, edge_index, edge_weight)))
        return h

    def forward(self, x_sp, x_tp, edge_index, edge_weight,
                existing_mask, new_mask):
        """
        existing_mask: bool [N+M] — nodes with full temporal history this step
        new_mask:      bool [N+M] — cold-start nodes (ESIT pseudo-new or true V_B)
        """
        # 1. Encode: separate V_A / V_B paths
        h = self.encode(x_sp, x_tp, existing_mask)

        # 2. GCN message passing over the full graph (V_A ∪ V_B)
        h = self.gcn_forward(h, edge_index, edge_weight)

        # 3. Knowledge Transfer for new / pseudo-new stations
        h_existing = h[existing_mask]        # [|V_A'|, d]
        h_new      = h[new_mask]             # [|V_B'|, d]

        if h_new.shape[0] > 0:
            h_new_fused = self.kt(h_new, h_existing)
        else:
            h_new_fused = h_new

        # 4. Shared prediction head
        out = torch.zeros(h.shape[0], device=h.device)
        out[existing_mask] = self.predictor(h_existing).squeeze(-1)
        if h_new_fused.shape[0] > 0:
            out[new_mask] = self.predictor(h_new_fused).squeeze(-1)

        return out
