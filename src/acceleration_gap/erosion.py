"""Capacity-erosion tipping on the software-team overload ratio R_dev.

Model
-----
Unresolved stress B erodes *validation capacity* (not an abstract civilizational C):

    V = V₀ / (1 + κ B)

With generation G held fixed on the tipping timescale,

    R_dev = G / V = R_dev0 (1 + κ B),    R_dev0 = G / V₀ < 1.

Stress dynamics (piecewise overload):

    dB/dt = a · max(0, R_dev − 1) − b B

When R_dev0 < 1 and a κ R_dev0 > b, the critical stress is

    B_c = a (1 − R_dev0) / (a κ R_dev0 − b)

Small shocks with B(0) < B_c recover to 0; B(0) > B_c runs away.

The civilizational ratio R = T/C is *not* used here — it appears only in the
closing analogy section of the educational article.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.integrate import solve_ivp


def _resolve_R_dev0(R_dev0: float | None, R0: float | None) -> float:
    """Accept R_dev0 (preferred) or legacy R0 alias."""
    if R_dev0 is not None:
        return float(R_dev0)
    if R0 is not None:
        return float(R0)
    raise TypeError("R_dev0 is required (legacy alias: R0).")


def eroded_validation(V0: float, B: ArrayLike, kappa: float) -> NDArray[np.floating]:
    """V = V₀ / (1 + κ B)."""
    if V0 <= 0 or kappa < 0:
        raise ValueError("V0 must be positive and kappa non-negative.")
    B_arr = np.asarray(B, dtype=float)
    return V0 / (1.0 + kappa * B_arr)


# Backward-compatible alias used by older call sites / docs.
eroded_capacity = eroded_validation


def ratio_with_erosion(
    R_dev0: float | None = None,
    B: ArrayLike = 0.0,
    kappa: float = 0.5,
    *,
    R0: float | None = None,
) -> NDArray[np.floating]:
    """R_dev = R_dev0 (1 + κ B)."""
    r0 = _resolve_R_dev0(R_dev0, R0)
    B_arr = np.asarray(B, dtype=float)
    return r0 * (1.0 + kappa * B_arr)


def critical_stress(
    R_dev0: float | None = None,
    a: float = 1.0,
    b: float = 0.4,
    kappa: float = 0.5,
    *,
    R0: float | None = None,
) -> float:
    """Analytic tipping threshold B_c = a(1−R_dev0)/(a κ R_dev0 − b).

    Requires R_dev0 < 1 and a κ R_dev0 > b.
    """
    r0 = _resolve_R_dev0(R_dev0, R0)
    if not 0.0 < r0 < 1.0:
        raise ValueError("R_dev0 must be in (0, 1) for this tipping derivation.")
    if a <= 0 or b <= 0 or kappa <= 0:
        raise ValueError("a, b, kappa must be positive.")
    denom = a * kappa * r0 - b
    if denom <= 0:
        raise ValueError(
            "Need a·κ·R_dev0 > b for a finite positive B_c; "
            f"got a·κ·R_dev0 − b = {denom:.4g}."
        )
    return a * (1.0 - r0) / denom


def overload_onset_stress(
    R_dev0: float | None = None,
    kappa: float = 0.5,
    *,
    R0: float | None = None,
) -> float:
    """B where R_dev first hits 1: B_th = (1 − R_dev0)/(κ R_dev0)."""
    r0 = _resolve_R_dev0(R_dev0, R0)
    if not 0.0 < r0 < 1.0 or kappa <= 0:
        raise ValueError("Need 0 < R_dev0 < 1 and kappa > 0.")
    return (1.0 - r0) / (kappa * r0)


def erosion_rhs(
    B: float,
    R_dev0: float | None = None,
    a: float = 1.0,
    b: float = 0.4,
    kappa: float = 0.5,
    *,
    R0: float | None = None,
) -> float:
    r0 = _resolve_R_dev0(R_dev0, R0)
    R_dev = float(ratio_with_erosion(R_dev0=r0, B=B, kappa=kappa))
    return a * max(0.0, R_dev - 1.0) - b * B


def erosion_trajectory(
    t: ArrayLike,
    B0: float,
    R_dev0: float | None = None,
    a: float = 1.0,
    b: float = 0.4,
    kappa: float = 0.5,
    *,
    R0: float | None = None,
) -> NDArray[np.floating]:
    """Integrate the erosion ODE from initial stress B0."""
    r0 = _resolve_R_dev0(R_dev0, R0)
    t_arr = np.asarray(t, dtype=float)
    t0, t1 = float(t_arr[0]), float(t_arr[-1])

    def f(_t: float, y: NDArray[np.floating]) -> list[float]:
        return [erosion_rhs(float(y[0]), R_dev0=r0, a=a, b=b, kappa=kappa)]

    sol = solve_ivp(f, (t0, t1), [max(0.0, B0)], t_eval=t_arr, rtol=1e-7, atol=1e-9)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.y[0]


def classify_outcome(
    B0: float,
    R_dev0: float | None = None,
    a: float = 1.0,
    b: float = 0.4,
    kappa: float = 0.5,
    t_max: float = 40.0,
    runaway_level: float = 20.0,
    *,
    R0: float | None = None,
) -> dict[str, float | str | bool]:
    """Integrate and report recover vs runaway relative to B_c."""
    r0 = _resolve_R_dev0(R_dev0, R0)
    B_c = critical_stress(R_dev0=r0, a=a, b=b, kappa=kappa)
    t = np.linspace(0.0, t_max, 400)
    traj = erosion_trajectory(t, B0=B0, R_dev0=r0, a=a, b=b, kappa=kappa)
    runaway = bool(traj[-1] > runaway_level or traj[-1] > 2.0 * max(B_c, B0 + 1.0))
    return {
        "B_c": B_c,
        "B0": B0,
        "R_dev0": r0,
        "above_threshold": B0 > B_c,
        "final_B": float(traj[-1]),
        "outcome": "runaway" if runaway else "recover",
        "runaway": runaway,
    }
