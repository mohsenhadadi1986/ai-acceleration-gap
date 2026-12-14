"""Estimate g and ηQ from before/after (or low/high adoption) windows.

Educational estimator — not a causal identification strategy.
"""

from __future__ import annotations

from typing import Any, Sequence


def estimate_g_etaQ(
    *,
    G_before: float,
    G_after: float,
    V_before: float,
    V_after: float,
    A_before: float = 0.0,
    A_after: float = 1.0,
    V_quality_before: float | None = None,
    V_quality_after: float | None = None,
) -> dict[str, Any]:
    """Compare two windows to estimate generation boost g and ηQ.

    With G = G0(1 + g A) and V_q = V0(1 + ηQ A), a two-point estimate is

        g   ≈ (G_after/G_before − 1) / ΔA
        ηQ  ≈ (Vq_after/Vq_before − 1) / ΔA

    where Vq defaults to raw validation throughput V (merged/week) unless a
    quality-adjusted series is supplied (e.g. merged − reverted/reopened).

    Caveats (always returned in the payload):
    - Merged/week is *throughput*, not review *capacity*.
    - ΔA must be known or assumed; defaulting A: 0 → 1 overstates adoption.
    - Confounders (hiring, releases, holidays) are not controlled.
    """
    dA = float(A_after) - float(A_before)
    if abs(dA) < 1e-9:
        raise ValueError("A_after − A_before must be nonzero.")
    if G_before <= 0 or V_before <= 0:
        raise ValueError("Before-window G and V must be positive.")

    Vq_b = float(V_quality_before if V_quality_before is not None else V_before)
    Vq_a = float(V_quality_after if V_quality_after is not None else V_after)
    if Vq_b <= 0:
        raise ValueError("Quality-weighted V_before must be positive.")

    g_hat = (float(G_after) / float(G_before) - 1.0) / dA
    etaQ_hat = (Vq_a / Vq_b - 1.0) / dA
    worsens = g_hat > etaQ_hat

    return {
        "g_hat": g_hat,
        "etaQ_hat": etaQ_hat,
        "delta": g_hat - etaQ_hat,
        "worsens": worsens,
        "A_before": float(A_before),
        "A_after": float(A_after),
        "delta_A": dA,
        "G_before": float(G_before),
        "G_after": float(G_after),
        "V_before": float(V_before),
        "V_after": float(V_after),
        "V_quality_before": Vq_b,
        "V_quality_after": Vq_a,
        "worked_example": (
            f"ĝ≈{g_hat:.3f}, ηQ̂≈{etaQ_hat:.3f} ⇒ "
            f"{'ĝ > ηQ̂ (overload worsens with A)' if worsens else 'ĝ ≤ ηQ̂ (overload eases with A)'}"
        ),
        "caveats": [
            "PRs merged/week measure throughput, not unused review capacity.",
            "Quality-weighted V should subtract reverts/reopens when available.",
            "ΔA must be estimated; assuming 0→1 overstates adoption change.",
            "Not a causal claim — confounders (staffing, release cadence) remain.",
        ],
    }


def estimate_from_weekly_series(
    G: Sequence[float],
    V: Sequence[float],
    *,
    split: int | None = None,
    A_before: float = 0.2,
    A_after: float = 0.7,
    reopened: Sequence[float] | None = None,
) -> dict[str, Any]:
    """Split a weekly series into before/after halves (or at `split`) and estimate."""
    n = len(G)
    if n < 2 or len(V) != n:
        raise ValueError("Need at least 2 matched G,V weeks for a before/after split.")
    idx = split if split is not None else n // 2
    if not 1 <= idx <= n - 1:
        raise ValueError("split must leave both windows nonempty.")

    Gb = sum(G[:idx]) / idx
    Ga = sum(G[idx:]) / (n - idx)
    Vb = sum(V[:idx]) / idx
    Va = sum(V[idx:]) / (n - idx)

    Vqb = Vqa = None
    if reopened is not None and len(reopened) == n:
        Vqb = max(1e-9, (sum(V[:idx]) - sum(reopened[:idx])) / idx)
        Vqa = max(1e-9, (sum(V[idx:]) - sum(reopened[idx:])) / (n - idx))

    out = estimate_g_etaQ(
        G_before=Gb,
        G_after=Ga,
        V_before=Vb,
        V_after=Va,
        A_before=A_before,
        A_after=A_after,
        V_quality_before=Vqb,
        V_quality_after=Vqa,
    )
    out["split_index"] = idx
    out["n_weeks"] = n
    return out
