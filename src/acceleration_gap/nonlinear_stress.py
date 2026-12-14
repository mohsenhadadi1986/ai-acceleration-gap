"""Nonlinear stress feedback with weakened recovery (tipping-point extension).

Extends the linear stress model so that recovery slows as stress rises::

    b(B) = b0 / (1 + B / Bc)

and optionally capacity is reduced by stress (raising effective ``R``). Together
these feedbacks can produce bistability and a genuine tipping point, with
critical slowing down near the threshold (cf. Scheffer et al., 2009).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
from numpy.typing import NDArray
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def recovery_rate(b: float, *, b0: float = 0.5, bc: float = 2.0) -> float:
    """State-dependent recovery ``b(B) = b0 / (1 + B / Bc)``."""
    if bc <= 0:
        raise ValueError("bc must be positive")
    return b0 / (1.0 + max(b, 0.0) / bc)


def capacity_under_stress(
    c_base: float,
    b: float,
    *,
    kappa: float = 0.0,
) -> float:
    """Capacity reduction ``C = C_base / (1 + kappa B)``.

    ``kappa = 0`` disables the capacity-feedback channel.
    """
    if kappa < 0:
        raise ValueError("kappa must be non-negative")
    return c_base / (1.0 + kappa * max(b, 0.0))


def effective_ratio(
    r0: float,
    b: float,
    *,
    kappa: float = 0.25,
) -> float:
    """Effective overload when stress reduces capacity: ``R_eff = R0 (1 + kappa B)``."""
    return r0 * (1.0 + kappa * max(b, 0.0))


def nonlinear_stress_ode(
    b: float,
    *,
    r: float,
    a: float = 1.0,
    b0: float = 0.5,
    bc: float = 2.0,
    kappa: float = 0.0,
) -> float:
    """``dB/dt = a * max(0, R_eff − 1) − b(B) * B``.

    With ``kappa = 0``, ``R_eff = R`` (weakened recovery only). With ``kappa > 0``,
    stress raises effective pressure via capacity erosion.
    """
    r_eff = effective_ratio(r, b, kappa=kappa) if kappa > 0 else r
    return a * max(0.0, r_eff - 1.0) - recovery_rate(b, b0=b0, bc=bc) * b


def _f_b(
    b: float,
    *,
    r: float,
    a: float,
    b0: float,
    bc: float,
    kappa: float,
) -> float:
    return nonlinear_stress_ode(b, r=r, a=a, b0=b0, bc=bc, kappa=kappa)


def _df_db(
    b: float,
    *,
    r: float,
    a: float,
    b0: float,
    bc: float,
    kappa: float,
    eps: float = 1e-6,
) -> float:
    """Numerical derivative of the nonlinear stress RHS w.r.t. B."""
    return (
        _f_b(b + eps, r=r, a=a, b0=b0, bc=bc, kappa=kappa)
        - _f_b(b - eps, r=r, a=a, b0=b0, bc=bc, kappa=kappa)
    ) / (2.0 * eps)


def find_equilibria(
    r: float,
    *,
    a: float = 1.0,
    b0: float = 0.5,
    bc: float = 2.0,
    kappa: float = 0.25,
    b_max: float = 50.0,
    n_scan: int = 400,
) -> list[tuple[float, str]]:
    """Locate nonnegative equilibria and classify local stability.

    Returns list of ``(B*, "stable"|"unstable")``.
    """
    if r <= 1.0 and kappa == 0.0:
        return [(0.0, "stable")]

    grid = np.linspace(0.0, b_max, n_scan)
    vals = np.array(
        [_f_b(float(bi), r=r, a=a, b0=b0, bc=bc, kappa=kappa) for bi in grid]
    )
    roots: list[float] = []

    # B = 0 may be an equilibrium when R_eff(0) <= 1
    if abs(vals[0]) < 1e-10 or vals[0] < 0:
        if _f_b(0.0, r=r, a=a, b0=b0, bc=bc, kappa=kappa) <= 1e-12:
            roots.append(0.0)

    for i in range(len(grid) - 1):
        if vals[i] == 0:
            roots.append(float(grid[i]))
        elif vals[i] * vals[i + 1] < 0:
            try:
                root = brentq(
                    lambda x: _f_b(x, r=r, a=a, b0=b0, bc=bc, kappa=kappa),
                    float(grid[i]),
                    float(grid[i + 1]),
                )
                roots.append(float(root))
            except ValueError:
                continue

    # Deduplicate
    unique: list[float] = []
    for root in sorted(roots):
        if not unique or abs(root - unique[-1]) > 1e-5:
            unique.append(root)

    classified: list[tuple[float, str]] = []
    for root in unique:
        eig = _df_db(root, r=r, a=a, b0=b0, bc=bc, kappa=kappa)
        classified.append((root, "stable" if eig < 0 else "unstable"))
    return classified


@dataclass(frozen=True)
class BifurcationResult:
    """Equilibria of the nonlinear stress model versus baseline overload ``R``."""

    r_values: NDArray[np.floating]
    b_stable_low: NDArray[np.floating]
    b_stable_high: NDArray[np.floating]
    b_unstable: NDArray[np.floating]
    r_fold_low: float | None
    r_fold_high: float | None


def nonlinear_stress_bifurcation(
    r_values: Iterable[float] | NDArray[np.floating] | None = None,
    *,
    a: float = 1.0,
    b0: float = 0.8,
    bc: float = 1.5,
    kappa: float = 0.35,
    n_r: int = 160,
    b_max: float = 40.0,
) -> BifurcationResult:
    """Trace stable/unstable branches versus baseline ``R``.

    Default parameters are chosen so that capacity erosion (``kappa > 0``) plus
    weakened recovery produce a bistable window and fold bifurcations.
    """
    if r_values is None:
        r_arr = np.linspace(0.6, 2.2, n_r)
    else:
        r_arr = np.asarray(list(r_values), dtype=float)

    b_low = np.full_like(r_arr, np.nan, dtype=float)
    b_high = np.full_like(r_arr, np.nan, dtype=float)
    b_uns = np.full_like(r_arr, np.nan, dtype=float)

    bistable_rs: list[float] = []

    for i, r in enumerate(r_arr):
        eqs = find_equilibria(
            float(r), a=a, b0=b0, bc=bc, kappa=kappa, b_max=b_max
        )
        stables = sorted([e for e, s in eqs if s == "stable"])
        unstables = sorted([e for e, s in eqs if s == "unstable"])

        if len(stables) >= 1:
            b_low[i] = stables[0]
        if len(stables) >= 2:
            b_high[i] = stables[-1]
            bistable_rs.append(float(r))
        elif len(stables) == 1 and stables[0] > 1.0 and np.isnan(b_low[i]):
            b_high[i] = stables[0]
        elif len(stables) == 1 and not np.isnan(b_low[i]) and stables[0] > b_low[i] + 0.5:
            b_high[i] = stables[0]
            b_low[i] = np.nan

        # Re-assign: if only one stable and it is large, put on high branch
        if len(stables) == 1:
            if stables[0] < 1.0:
                b_low[i] = stables[0]
                b_high[i] = np.nan
            else:
                # Check neighbors / magnitude
                if i > 0 and not np.isnan(b_high[i - 1]):
                    b_high[i] = stables[0]
                    b_low[i] = np.nan
                elif i > 0 and not np.isnan(b_low[i - 1]) and abs(stables[0] - b_low[i - 1]) < abs(
                    stables[0] - (b_high[i - 1] if not np.isnan(b_high[i - 1]) else 1e9)
                ):
                    b_low[i] = stables[0]
                else:
                    # Heuristic: small vs large
                    if stables[0] <= 3.0:
                        b_low[i] = stables[0]
                    else:
                        b_high[i] = stables[0]
                        b_low[i] = np.nan

        if unstables:
            b_uns[i] = unstables[0]

    r_fold_low = min(bistable_rs) if bistable_rs else None
    r_fold_high = max(bistable_rs) if bistable_rs else None

    # Fallback fold for kappa=0 (equilibrium disappearance)
    if kappa == 0.0:
        r_fold_high = 1.0 + b0 * bc / a
        r_fold_low = None

    return BifurcationResult(
        r_values=r_arr,
        b_stable_low=b_low,
        b_stable_high=b_high,
        b_unstable=b_uns,
        r_fold_low=r_fold_low,
        r_fold_high=r_fold_high,
    )


@dataclass(frozen=True)
class SlowingDownResult:
    r_values: NDArray[np.floating]
    recovery_times: NDArray[np.floating]
    eigenvalues: NDArray[np.floating]
    r_fold: float | None


def critical_slowing_down(
    r_values: Iterable[float] | NDArray[np.floating] | None = None,
    *,
    a: float = 1.0,
    b0: float = 0.8,
    bc: float = 1.5,
    kappa: float = 0.35,
    n_r: int = 100,
    branch: str = "low",
) -> SlowingDownResult:
    """Recovery time ``τ = −1/λ`` along a stable branch as a fold is approached.

    Links to early-warning ideas in Scheffer et al. (2009): recovery after
    perturbations slows near a critical transition.
    """
    bif = nonlinear_stress_bifurcation(
        r_values=r_values, a=a, b0=b0, bc=bc, kappa=kappa, n_r=n_r
    )
    r_arr = bif.r_values
    branch_vals = bif.b_stable_low if branch == "low" else bif.b_stable_high

    taus = np.full_like(r_arr, np.nan, dtype=float)
    eigs = np.full_like(r_arr, np.nan, dtype=float)

    for i, (r, b_eq) in enumerate(zip(r_arr, branch_vals)):
        if np.isnan(b_eq):
            continue
        eig = _df_db(float(b_eq), r=float(r), a=a, b0=b0, bc=bc, kappa=kappa)
        eigs[i] = eig
        if eig < -1e-12:
            taus[i] = -1.0 / eig

    r_fold = bif.r_fold_high if branch == "low" else bif.r_fold_low
    return SlowingDownResult(
        r_values=r_arr,
        recovery_times=taus,
        eigenvalues=eigs,
        r_fold=r_fold,
    )


@dataclass(frozen=True)
class NonlinearStressTrajectory:
    t: NDArray[np.floating]
    b: NDArray[np.floating]


def integrate_nonlinear_stress(
    t_span: tuple[float, float] = (0.0, 40.0),
    *,
    b0_state: float = 0.1,
    r: float = 1.3,
    a: float = 1.0,
    b0: float = 0.8,
    bc: float = 1.5,
    kappa: float = 0.35,
    n_points: int = 400,
) -> NonlinearStressTrajectory:
    """Integrate the nonlinear stress ODE."""

    def rhs(_t: float, y: NDArray[np.floating]) -> list[float]:
        return [
            nonlinear_stress_ode(
                float(y[0]), r=r, a=a, b0=b0, bc=bc, kappa=kappa
            )
        ]

    sol = solve_ivp(
        rhs,
        t_span,
        [b0_state],
        t_eval=np.linspace(t_span[0], t_span[1], n_points),
        rtol=1e-6,
        atol=1e-8,
    )
    if not sol.success:
        raise RuntimeError(f"nonlinear stress integration failed: {sol.message}")
    return NonlinearStressTrajectory(t=sol.t, b=sol.y[0])
