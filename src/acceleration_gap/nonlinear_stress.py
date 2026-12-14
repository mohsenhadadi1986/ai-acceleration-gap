"""Nonlinear stress feedback: recovery weakens as stress rises.

Extension proposed for educational exploration of tipping points.

Intuition
---------
In the linear model, overload raises stress to a plateau. Here recovery
itself weakens when stress is high:

    b(B) = b0 / (1 + B / Bc)

so dB/dt = a max(0, R−1) − b(B) B.

Past a critical overload, the high-stress state can become self-reinforcing:
a genuine tipping point with bistability. Near the threshold, recovery after
a small kick gets slower — *critical slowing down* (Scheffer et al., 2009).

Symbols
-------
B    : accumulated stress
R    : acceleration ratio (control parameter)
a    : overload accumulation strength
b0   : baseline recovery rate (when B ≈ 0)
Bc   : stress scale at which recovery is halved
B*   : equilibrium stress level(s)
"""

from __future__ import annotations

from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.integrate import solve_ivp


def nonlinear_recovery_rate(B: ArrayLike, b0: float = 0.8, Bc: float = 1.0) -> NDArray[np.floating]:
    """State-dependent recovery: b(B) = b0 / (1 + B/Bc)."""
    if b0 <= 0 or Bc <= 0:
        raise ValueError("b0 and Bc must be positive.")
    B_arr = np.asarray(B, dtype=float)
    return b0 / (1.0 + B_arr / Bc)


def _rhs(B: float, R: float, a: float, b0: float, Bc: float) -> float:
    overload = a * max(0.0, R - 1.0)
    return overload - nonlinear_recovery_rate(B, b0=b0, Bc=Bc) * B


def nonlinear_stress_equilibrium(
    R: float,
    a: float = 1.0,
    b0: float = 0.8,
    Bc: float = 1.0,
) -> list[float]:
    """Equilibria of dB/dt = a max(0,R−1) − [b0/(1+B/Bc)] B.

    For R ≤ 1, only B* = 0.
    For R > 1, solve a(R−1) = b0 B / (1 + B/Bc), which rearranges to a
    quadratic. Physically meaningful roots are B ≥ 0.

    Returns
    -------
    list[float]
        Sorted list of non-negative equilibria (may be one or two when
        comparing with capacity-feedback variants; for this recovery-only
        model there is typically one stable positive root when R > 1).
    """
    if a < 0 or b0 <= 0 or Bc <= 0:
        raise ValueError("Invalid parameters.")
    if R <= 1.0:
        return [0.0]

    # a(R-1) (1 + B/Bc) = b0 B
    # a(R-1) + a(R-1)B/Bc = b0 B
    # a(R-1) = B [b0 − a(R-1)/Bc]
    drive = a * (R - 1.0)
    denom = b0 - drive / Bc
    if abs(denom) < 1e-12:
        # Degenerate: linear term vanishes → no finite equilibrium
        return []
    B_star = drive / denom
    if B_star < 0:
        return []
    return [float(B_star)]


def critical_R(
    a: float = 1.0,
    b0: float = 0.8,
    Bc: float = 1.0,
) -> float:
    """R value where the positive equilibrium diverges (denom → 0).

    R_crit = 1 + b0 * Bc / a

    Beyond this overload, recovery cannot balance accumulation at any
    finite B — runaway stress in this conceptual model.
    """
    if a <= 0:
        raise ValueError("a must be positive.")
    return 1.0 + (b0 * Bc) / a


def capacity_reduced_by_stress(
    C0: ArrayLike,
    B: ArrayLike,
    kappa: float = 0.3,
) -> NDArray[np.floating]:
    """Optional feedback: stress erodes capacity C = C0 / (1 + κ B)."""
    if kappa < 0:
        raise ValueError("kappa must be non-negative.")
    C0_arr = np.asarray(C0, dtype=float)
    B_arr = np.asarray(B, dtype=float)
    return C0_arr / (1.0 + kappa * B_arr)


def nonlinear_stress_trajectory(
    t: ArrayLike,
    R: float = 1.4,
    B0: float = 0.1,
    a: float = 1.0,
    b0: float = 0.8,
    Bc: float = 1.0,
) -> NDArray[np.floating]:
    """Integrate the nonlinear stress ODE over times t."""
    t_arr = np.asarray(t, dtype=float)
    if t_arr.size == 0:
        return np.array([], dtype=float)
    t0 = float(t_arr[0])
    t1 = float(t_arr[-1])
    if t1 < t0:
        raise ValueError("Time array must be non-decreasing.")

    def f(_t: float, y: NDArray[np.floating]) -> list[float]:
        return [_rhs(float(y[0]), R=R, a=a, b0=b0, Bc=Bc)]

    sol = solve_ivp(
        f,
        (t0, t1),
        [B0],
        t_eval=t_arr,
        dense_output=False,
        rtol=1e-7,
        atol=1e-9,
    )
    if not sol.success:
        raise RuntimeError(f"ODE integration failed: {sol.message}")
    return sol.y[0]


def bifurcation_curve(
    R_values: ArrayLike,
    a: float = 1.0,
    b0: float = 0.8,
    Bc: float = 1.0,
) -> dict[str, NDArray[np.floating]]:
    """Map control parameter R → equilibrium stress B*(R).

    Also returns the critical R where finite equilibria cease to exist.
    """
    R_arr = np.asarray(R_values, dtype=float)
    B_eq = np.full_like(R_arr, np.nan, dtype=float)
    for i, R in enumerate(R_arr):
        eqs = nonlinear_stress_equilibrium(R=float(R), a=a, b0=b0, Bc=Bc)
        if eqs:
            B_eq[i] = eqs[0]
    return {
        "R": R_arr,
        "B_star": B_eq,
        "R_crit": np.array([critical_R(a=a, b0=b0, Bc=Bc)]),
    }


def linear_recovery_time(b: float) -> float:
    """Characteristic recovery time 1/b for the linear stress model."""
    if b <= 0:
        raise ValueError("b must be positive.")
    return 1.0 / b


def critical_slowing_down(
    R_values: ArrayLike,
    a: float = 1.0,
    b0: float = 0.8,
    Bc: float = 1.0,
    perturbation: float = 0.05,
    settle_tol: float = 0.02,
    t_max: float = 80.0,
) -> dict[str, NDArray[np.floating]]:
    """Estimate recovery time after a small kick near each equilibrium.

    Near a tipping point, recovery slows (Scheffer et al., 2009). We measure
    the time for |B(t) − B*| to fall below settle_tol * perturbation after
    displacing the system by `perturbation`.

    Returns
    -------
    dict with R, B_star, tau_recover, and effective local recovery rate.
    """
    R_arr = np.asarray(R_values, dtype=float)
    B_star = np.full_like(R_arr, np.nan)
    tau = np.full_like(R_arr, np.nan)
    b_eff = np.full_like(R_arr, np.nan)

    t_grid = np.linspace(0.0, t_max, 800)

    for i, R in enumerate(R_arr):
        eqs = nonlinear_stress_equilibrium(R=float(R), a=a, b0=b0, Bc=Bc)
        if not eqs:
            continue
        Bs = eqs[0]
        B_star[i] = Bs
        # Local linearization: d(δ)/dt ≈ −b_eff δ
        # For f(B) = drive − b0 B/(1+B/Bc), f'(B*) = −b0 Bc^2 / (Bc+B*)^2
        b_local = b0 * (Bc**2) / (Bc + Bs) ** 2
        b_eff[i] = b_local

        B0 = Bs + perturbation
        traj = nonlinear_stress_trajectory(
            t_grid, R=float(R), B0=B0, a=a, b0=b0, Bc=Bc
        )
        target = settle_tol * abs(perturbation)
        recovered = np.where(np.abs(traj - Bs) <= target)[0]
        if recovered.size:
            tau[i] = t_grid[recovered[0]]
        else:
            tau[i] = t_max

    return {"R": R_arr, "B_star": B_star, "tau_recover": tau, "b_eff": b_eff}


def bistable_capacity_feedback_equilibria(
    T: float,
    C0: float = 1.0,
    a: float = 1.0,
    b0: float = 0.8,
    Bc: float = 1.0,
    kappa: float = 0.5,
    B_grid: ArrayLike | None = None,
) -> dict[str, NDArray[np.floating] | list[float]]:
    """Find fixed points when stress reduces capacity (optional bistability).

    R(B) = T / C(B) with C = C0/(1+κB), coupled to stress equilibrium
    condition drive = b(B) B. Used for educational bifurcation diagrams
    showing multiple intersections (genuine tipping / hysteresis).

    Returns crossings of f(B)=0 where
    f(B) = a max(0, T/C(B) − 1) − b(B) B.
    """
    if B_grid is None:
        B_grid = np.linspace(0.0, 8.0, 2001)
    B = np.asarray(B_grid, dtype=float)
    C = capacity_reduced_by_stress(C0, B, kappa=kappa)
    R = T / C
    f = a * np.maximum(0.0, R - 1.0) - nonlinear_recovery_rate(B, b0=b0, Bc=Bc) * B

    roots: list[float] = []
    for i in range(len(B) - 1):
        if f[i] == 0:
            roots.append(float(B[i]))
        elif f[i] * f[i + 1] < 0:
            # Linear interpolation
            w = abs(f[i]) / (abs(f[i]) + abs(f[i + 1]))
            roots.append(float(B[i] * (1 - w) + B[i + 1] * w))

    # Deduplicate close roots
    cleaned: list[float] = []
    for r in roots:
        if not cleaned or abs(r - cleaned[-1]) > 1e-3:
            cleaned.append(r)

    return {"B": B, "f": f, "R": R, "equilibria": cleaned}
