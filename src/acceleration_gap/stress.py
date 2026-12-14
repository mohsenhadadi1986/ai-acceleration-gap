"""Accumulated systemic stress under overload."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
from numpy.typing import NDArray
from scipy.integrate import solve_ivp


def stress_ode(b: float, *, r: float, a: float = 1.0, b_rate: float = 0.5) -> float:
    """Right-hand side of ``dB/dt = a * max(0, R − 1) − b B``.

    Parameters
    ----------
    b :
        Current stress level.
    r :
        Acceleration ratio ``R``.
    a :
        Stress accumulation coefficient under overload.
    b_rate :
        Linear recovery rate ``b``.
    """
    return a * max(0.0, r - 1.0) - b_rate * b


def stress_equilibrium(*, r: float, a: float = 1.0, b_rate: float = 0.5) -> float:
    """Stationary stress for fixed ``R > 1``: ``B* = a(R − 1) / b``.

    Returns 0 when ``R <= 1``.
    """
    if b_rate <= 0:
        raise ValueError("b_rate must be positive")
    if r <= 1.0:
        return 0.0
    return a * (r - 1.0) / b_rate


@dataclass(frozen=True)
class StressTrajectory:
    t: NDArray[np.floating]
    b: NDArray[np.floating]
    r: NDArray[np.floating]


def stress_trajectory(
    t_span: tuple[float, float] = (0.0, 20.0),
    *,
    b0: float = 0.0,
    r: float | Callable[[float], float] = 1.5,
    a: float = 1.0,
    b_rate: float = 0.5,
    n_points: int = 400,
) -> StressTrajectory:
    """Integrate the linear stress ODE over ``t_span``.

    Parameters
    ----------
    r :
        Constant overload ratio, or a callable ``r(t)``.
    """

    def r_of_t(t: float) -> float:
        if callable(r):
            return float(r(t))
        return float(r)

    def rhs(t: float, y: NDArray[np.floating]) -> list[float]:
        return [stress_ode(float(y[0]), r=r_of_t(t), a=a, b_rate=b_rate)]

    sol = solve_ivp(
        rhs,
        t_span,
        [b0],
        t_eval=np.linspace(t_span[0], t_span[1], n_points),
        dense_output=False,
    )
    if not sol.success:
        raise RuntimeError(f"stress integration failed: {sol.message}")

    r_vals = np.array([r_of_t(float(ti)) for ti in sol.t], dtype=float)
    return StressTrajectory(t=sol.t, b=sol.y[0], r=r_vals)
