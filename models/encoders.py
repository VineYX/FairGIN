import math
import torch
import torch.nn as nn


class SpatialEncoder(nn.Module):
    """
    Two-layer MLP for location-based features (POI counts, weather, taxi flow).
    Applied to every node (V_A and V_B alike) — paper §IV.A: h_sp = MLP_sp(x_sp).
    """
    def __init__(self, in_dim, hidden_dim, out_dim, dropout=0.3):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, out_dim),
            # No final activation: preserves full representational range
        )

    def forward(self, x):
        return self.net(x)


class TemporalEncoder(nn.Module):
    """
    GRU encoder for the hourly demand sequence of V_A stations.
    V_B nodes are passed zero-filled sequences and handled in FairGIN.encode()
    — their output is discarded in favour of the spatial-only path.

    Input per time step:  [demand_count, sin(2π·t/24), cos(2π·t/24)]
    The sinusoidal hour encoding helps the GRU distinguish morning/evening
    demand peaks without relying solely on positional order.

    Paper §IV.A: h_tp = GRU(x_tp)
    """
    def __init__(self, seq_len, hidden_dim, out_dim, dropout=0.3):
        super().__init__()
        # 3 input features: (demand, sin_hour, cos_hour)
        self.gru  = nn.GRU(3, hidden_dim, batch_first=True, bidirectional=False)
        self.norm = nn.LayerNorm(hidden_dim)
        self.proj = nn.Linear(hidden_dim, out_dim)
        self.drop = nn.Dropout(dropout)

        # Pre-computed hour encodings — fixed, not learnable
        t = torch.arange(seq_len).float()
        self.register_buffer('sin_enc', torch.sin(2 * math.pi * t / 24))  # [T]
        self.register_buffer('cos_enc', torch.cos(2 * math.pi * t / 24))  # [T]

    def forward(self, x):
        """x: [N, T]  (z-score normalised hourly demand)"""
        N, T = x.shape
        demand = x.unsqueeze(-1)                                    # [N, T, 1]
        sin_e  = self.sin_enc[:T].unsqueeze(0).unsqueeze(-1).expand(N, T, 1)
        cos_e  = self.cos_enc[:T].unsqueeze(0).unsqueeze(-1).expand(N, T, 1)
        inp    = torch.cat([demand, sin_e, cos_e], dim=-1)          # [N, T, 3]

        _, h = self.gru(inp)           # h: [1, N, hidden_dim]
        h = self.norm(h.squeeze(0))    # [N, hidden_dim]
        return self.proj(self.drop(h))
