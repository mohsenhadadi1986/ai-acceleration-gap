"""Capacity-erosion tipping point with analytic threshold B_c.

Model
-----
Capacity falls as stress rises: C = C₀ / (1 + κ B).
With fixed pressure T, R = T/C = R₀ (1 + κ B), R₀ = T/C₀ < 1.

Stress (piecewise overload):

    dB/dt = a max(0, R − 1) − b B

When R₀ < 1 and a κ R₀ > b, the critical stress is

    B_c = a (1 − R₀) / (a κ R₀ − b)

Small shocks with B(0) < B_c recover to 0; B(0) > B_c runs away.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.integrate import solve_ivp


def eroded_capacity(C0: float, B: ArrayLike, kappa: float) -> NDArray[np.floating]:
    """C = C₀ / (1 + κ B)."""
    if C0 <= 0 or kappa < 0:
        raise ValueError("C0 must be positive and kappa non-negative.")
    B_arr = np.asarray(B, dtype=float)
    return C0 / (1.0 + kappa * B_arr)


def ratio_with_erosion(R0: float, B: ArrayLike, kappa: float) -> NDArray[np.floating]:
    """R = R₀ (1 + κ B)."""
    B_arr = np.asarray(B, dtype=float)
    return R0 * (1.0 + kappa * B_arr)


def critical_stress(
    R0: float,
    a: float = 1.0,
    b: float = 0.4,
    kappa: float = 0.5,
) -> float:
    """Analytic tipping threshold B_c = a(1−R₀)/(a κ R₀ − b).

    Requires R₀ < 1 and a κ R₀ > b.
    """
    if not 0.0 < R0 < 1.0:
        raise ValueError("R0 must be in (0, 1) for this tipping derivation.")
    if a <= 0 or b <= 0 or kappa <= 0:
        raise ValueError("a, b, kappa must be positive.")
    denom = a * kappa * R0 - b
    if denom <= 0:
        raise ValueError(
            "Need a·κ·R0 > b for a finite positive B_c; "
            f"got a·κ·R0 − b = {denom:.4g}."
        )
    return a * (1.0 - R0) / denom


def overload_onset_stress(R0: float, kappa: float) -> float:
    """B where R first hits 1: B_th = (1 − R₀)/(κ R₀)."""
    if not 0.0 < R0 < 1.0 or kappa <= 0:
        raise ValueError("Need 0 < R0 < 1 and kappa > 0.")
    return (1.0 - R0) / (kappa * R0)


def erosion_rhs(
    B: float,
    R0: float,
    a: float,
    b: float,
    kappa: float,
) -> float:
    R = float(ratio_with_erosion(R0, B, kappa))
    return a * max(0.0, R - 1.0) - b * B


def erosion_trajectory(
    t: ArrayLike,
    B0: float,
    R0: float = 0.85,
    a: float = 1.0,
    b: float = 0.4,
    kappa: float = 0.5,
) -> NDArray[np.floating]:
    """Integrate the erosion ODE from initial stress B0."""
    t_arr = np.asarray(t, dtype=float)
    t0, t1 = float(t_arr[0]), float(t_arr[-1])

    def f(_t: float, y: NDArray[np.floating]) -> list[float]:
        return [erosion_rhs(float(y[0]), R0=R0, a=a, b=b, kappa=kappa)]

    sol = solve_ivp(f, (t0, t1), [max(0.0, B0)], t_eval=t_arr, rtol=1e-7, atol=1e-9)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.y[0]


def classify_outcome(
    B0: float,
    R0: float = 0.85,
    a: float = 1.0,
    b: float = 0.4,
    kappa: float = 0.5,
    t_max: float = 40.0,
    runaway_level: float = 20.0,
) -> dict[str, float | str | bool]:
    """Integrate and report recover vs runaway relative to B_c."""
    B_c = critical_stress(R0=R0, a=a, b=b, kappa=kappa)
    t = np.linspace(0.0, t_max, 400)
    traj = erosion_trajectory(t, B0=B0, R0=R0, a=a, b=b, kappa=kappa)
    runaway = bool(traj[-1] > runaway_level or traj[-1] > 2.0 * max(B_c, B0 + 1.0))
    return {
        "B_c": B_c,
        "B0": B0,
        "above_threshold": B0 > B_c,
        "final_B": float(traj[-1]),
        "outcome": "runaway" if runaway else "recover",
        "runaway": runaway,
    }
