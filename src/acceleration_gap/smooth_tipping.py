"""Smooth overload → fold bifurcation and critical slowing down.

Replace discontinuous max(0, R−1) with a softplus so equilibria move
continuously and a saddle-node (fold) appears as a control parameter
varies. Near the fold, recovery time after a kick rises — justifying
early-warning indicators (Scheffer et al. 2009).

    softplus_ε(x) = ε log(1 + exp(x/ε))
    R = R₀ (1 + κ B)
    dB/dt = a · softplus_ε(R − 1) − b B
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def softplus(x: ArrayLike, eps: float = 0.15) -> NDArray[np.floating]:
    """Smooth approximation to max(0, x)."""
    if eps <= 0:
        raise ValueError("eps must be positive.")
    x_arr = np.asarray(x, dtype=float)
    z = x_arr / eps
    # For large positive z, softplus(x)≈x; avoid overflow in exp(z)
    return np.where(z > 40.0, x_arr, eps * np.log1p(np.exp(np.clip(z, -40.0, 40.0))))


def smooth_rhs(
    B: float,
    R0: float,
    a: float,
    b: float,
    kappa: float,
    eps: float,
) -> float:
    R = R0 * (1.0 + kappa * B)
    return float(a * softplus(R - 1.0, eps=eps) - b * B)


def smooth_equilibria(
    R0: float,
    a: float = 1.0,
    b: float = 0.45,
    kappa: float = 0.55,
    eps: float = 0.15,
    B_max: float = 25.0,
    n_grid: int = 2000,
) -> list[float]:
    """Find non-negative roots of f(B)=0 on [0, B_max]."""
    B = np.linspace(0.0, B_max, n_grid)
    f = np.array([smooth_rhs(bi, R0, a, b, kappa, eps) for bi in B])
    roots: list[float] = []
    for i in range(len(B) - 1):
        if f[i] == 0.0:
            roots.append(float(B[i]))
        elif f[i] * f[i + 1] < 0:
            try:
                root = brentq(
                    lambda x: smooth_rhs(x, R0, a, b, kappa, eps),
                    B[i],
                    B[i + 1],
                )
                roots.append(float(root))
            except ValueError:
                continue
    cleaned: list[float] = []
    for r in roots:
        if not cleaned or abs(r - cleaned[-1]) > 1e-3:
            cleaned.append(r)
    return cleaned


def fold_bifurcation_curve(
    R0_values: ArrayLike,
    a: float = 1.0,
    b: float = 0.45,
    kappa: float = 0.55,
    eps: float = 0.15,
) -> dict[str, NDArray[np.floating] | float]:
    """Map control R₀ → equilibrium branches (may be 1 or 2)."""
    R0_arr = np.asarray(R0_values, dtype=float)
    low = np.full_like(R0_arr, np.nan)
    high = np.full_like(R0_arr, np.nan)
    n_eq = np.zeros_like(R0_arr)
    for i, R0 in enumerate(R0_arr):
        eqs = smooth_equilibria(float(R0), a=a, b=b, kappa=kappa, eps=eps)
        n_eq[i] = len(eqs)
        if len(eqs) >= 1:
            low[i] = eqs[0]
        if len(eqs) >= 2:
            high[i] = eqs[-1]
        elif len(eqs) == 1 and eqs[0] > 1.0:
            high[i] = eqs[0]
            low[i] = np.nan
    # Approximate fold location: last R0 with two equilibria, scanning upward
    fold_R0 = float("nan")
    for i in range(len(R0_arr) - 1):
        if n_eq[i] >= 2 and n_eq[i + 1] < 2:
            fold_R0 = float(R0_arr[i])
            break
    return {"R0": R0_arr, "B_low": low, "B_high": high, "n_eq": n_eq, "fold_R0": fold_R0}


def smooth_trajectory(
    t: ArrayLike,
    B0: float,
    R0: float = 0.88,
    a: float = 1.0,
    b: float = 0.45,
    kappa: float = 0.55,
    eps: float = 0.15,
) -> NDArray[np.floating]:
    t_arr = np.asarray(t, dtype=float)

    def f(_t: float, y: NDArray[np.floating]) -> list[float]:
        return [smooth_rhs(float(y[0]), R0, a, b, kappa, eps)]

    sol = solve_ivp(
        f,
        (float(t_arr[0]), float(t_arr[-1])),
        [max(0.0, B0)],
        t_eval=t_arr,
        rtol=1e-7,
        atol=1e-9,
    )
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.y[0]


def recovery_time_vs_control(
    R0_values: ArrayLike,
    a: float = 1.0,
    b: float = 0.45,
    kappa: float = 0.55,
    eps: float = 0.15,
    perturbation: float = 0.08,
    settle_frac: float = 0.2,
    t_max: float = 60.0,
) -> dict[str, NDArray[np.floating]]:
    """Recovery time after a kick near the low-stress equilibrium."""
    R0_arr = np.asarray(R0_values, dtype=float)
    tau = np.full_like(R0_arr, np.nan)
    B_eq = np.full_like(R0_arr, np.nan)
    t_grid = np.linspace(0.0, t_max, 600)
    for i, R0 in enumerate(R0_arr):
        eqs = smooth_equilibria(float(R0), a=a, b=b, kappa=kappa, eps=eps)
        if not eqs:
            continue
        Bs = eqs[0]
        B_eq[i] = Bs
        traj = smooth_trajectory(
            t_grid, B0=Bs + perturbation, R0=float(R0), a=a, b=b, kappa=kappa, eps=eps
        )
        target = settle_frac * abs(perturbation)
        hit = np.where(np.abs(traj - Bs) <= target)[0]
        tau[i] = float(t_grid[hit[0]]) if hit.size else t_max
    return {"R0": R0_arr, "B_eq": B_eq, "tau_recover": tau}
