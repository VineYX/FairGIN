import torch
import torch.nn as nn
import torch.nn.functional as F


class CayleyOrthogonal(nn.Module):
    """
    Learnable orthogonal mapping via the Cayley transform:
        X = (I + A_skew)^{-1}(I - A_skew)
    where A_skew = A - A^T is skew-symmetric, guaranteeing X orthogonal.

    Paper §IV.C: ũ_j = X u_j

    Initialised with small-magnitude noise so the transform starts near identity.
    A small Tikhonov term (ε·I) is added to the left-hand matrix before the
    linear solve to prevent numerical failure when A_skew is near-singular.
    """
    def __init__(self, dim, eps=1e-4):
        super().__init__()
        self.eps = eps
        self.A = nn.Parameter(torch.randn(dim, dim) * 0.01)

    def get_orthogonal(self):
        I      = torch.eye(self.A.size(0), device=self.A.device, dtype=self.A.dtype)
        A_skew = self.A - self.A.t()                           # skew-symmetric
        lhs    = I + A_skew + self.eps * I                     # regularised LHS
        rhs    = I - A_skew
        return torch.linalg.solve(lhs, rhs)                    # [d, d] orthogonal

    def forward(self, x):
        return x @ self.get_orthogonal().t()


class TemperatureAttention(nn.Module):
    """
    Temperature-scaled cosine attention for knowledge transfer.
    Paper §IV.C: τ_j = softplus(w^T h_j^B + b)  — single linear projection.
    """
    def __init__(self, embed_dim):
        super().__init__()
        self.temp_proj = nn.Linear(embed_dim, 1)

    def forward(self, h_new, h_existing):
        """
        h_new:      [M, d]
        h_existing: [N, d]
        Returns alpha: [M, N]
        """
        tau = F.softplus(self.temp_proj(h_new)) + 1e-6    # [M, 1] — strictly positive

        h_new_n = F.normalize(h_new,      dim=-1)
        h_ex_n  = F.normalize(h_existing, dim=-1)
        scores  = h_new_n @ h_ex_n.t()                    # [M, N]  cosine similarity

        return F.softmax(scores / tau, dim=-1)             # [M, N]


class GatedFusion(nn.Module):
    """
    Adaptive gate that balances transferred knowledge against own spatial features.
    Paper §IV.C: g_j = σ(W_g [h_j^B; ũ_j] + b_g),  f_j = g_j ⊙ ũ_j + (1−g_j) ⊙ h_j^B
    """
    def __init__(self, embed_dim):
        super().__init__()
        self.gate = nn.Linear(embed_dim * 2, embed_dim)

    def forward(self, h_own, h_transferred):
        g = torch.sigmoid(self.gate(torch.cat([h_own, h_transferred], dim=-1)))
        return g * h_transferred + (1 - g) * h_own


class KnowledgeTransfer(nn.Module):
    """
    Full knowledge transfer pipeline for cold-start stations (V_B):
        temperature attention → weighted aggregate → Cayley orthogonal → gated fusion
    Paper §IV.C.
    """
    def __init__(self, embed_dim):
        super().__init__()
        self.attention  = TemperatureAttention(embed_dim)
        self.orthogonal = CayleyOrthogonal(embed_dim)
        self.fusion     = GatedFusion(embed_dim)

    def forward(self, h_new, h_existing):
        """
        h_new:      [M, d]
        h_existing: [N, d]
        Returns fused embedding [M, d]
        """
        alpha  = self.attention(h_new, h_existing)   # [M, N]
        u      = alpha @ h_existing                   # [M, d]  weighted aggregate
        u_orth = self.orthogonal(u)                   # [M, d]  orthogonal transform
        return self.fusion(h_new, u_orth)             # [M, d]  gated output
