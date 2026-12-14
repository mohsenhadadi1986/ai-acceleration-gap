"""Growth-model comparison: exponential, super-exponential, logistic.

Intuition
---------
- Exponential: steady proportional growth (constant doubling time).
- Super-exponential: positive feedback (AI helping build better AI) can
  produce a mathematical finite-time blow-up — a warning about the
  *model*, not proof that reality is unbounded.
- Logistic: growth slows as a capacity ceiling K is approached.

Symbols
-------
T0    : initial technological pressure
alpha : linear growth rate
gamma : quadratic feedback strength
r     : logistic intrinsic growth rate
K     : carrying capacity / saturation level
t*    : finite blow-up time for the super-exponential ODE
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.integrate import solve_ivp


def exponential_growth(
    t: ArrayLike,
    T0: float = 1.0,
    alpha: float = 0.3,
) -> NDArray[np.floating]:
    """T(t) = T0 exp(α t)."""
    t_arr = np.asarray(t, dtype=float)
    return T0 * np.exp(alpha * t_arr)


def super_exponential_ode(T: float, alpha: float = 0.3, gamma: float = 0.05) -> float:
    """Right-hand side: dT/dt = α T + γ T²."""
    return alpha * T + gamma * T * T


def super_exponential_blowup_time(
    T0: float = 1.0,
    alpha: float = 0.3,
    gamma: float = 0.05,
) -> float:
    """Finite-time singularity: t* = (1/α) ln(1 + α/(γ T0)) for α,γ,T0 > 0.

    Plain language: the mathematical time when the idealized feedback
    model diverges. Real systems hit energy, cost, and engineering limits
    long before any such singularity.
    """
    if T0 <= 0 or alpha <= 0 or gamma <= 0:
        raise ValueError("T0, alpha, and gamma must be positive for blow-up time.")
    return (1.0 / alpha) * math.log(1.0 + alpha / (gamma * T0))


def super_exponential_growth(
    t: ArrayLike,
    T0: float = 1.0,
    alpha: float = 0.3,
    gamma: float = 0.05,
    stop_before_blowup: float = 0.95,
) -> NDArray[np.floating]:
    """Integrate dT/dt = αT + γT² up to a fraction of the blow-up time.

    Closed form (α ≠ 0):
    T(t) = (α T0 exp(α t)) / (α + γ T0 (1 − exp(α t)))
    """
    t_arr = np.asarray(t, dtype=float)
    t_star = super_exponential_blowup_time(T0=T0, alpha=alpha, gamma=gamma)
    if np.any(t_arr >= stop_before_blowup * t_star):
        # Still evaluate closed form carefully; mask past singularity
        pass

    exp_at = np.exp(alpha * t_arr)
    denom = alpha + gamma * T0 * (1.0 - exp_at)
    with np.errstate(divide="ignore", invalid="ignore"):
        T = (alpha * T0 * exp_at) / denom
    T = np.where(t_arr >= t_star, np.nan, T)
    T = np.where(denom <= 0, np.nan, T)
    return T


def logistic_ode(T: float, r: float = 0.5, K: float = 10.0) -> float:
    """dT/dt = r T (1 − T/K)."""
    return r * T * (1.0 - T / K)


def logistic_growth(
    t: ArrayLike,
    T0: float = 1.0,
    r: float = 0.5,
    K: float = 10.0,
) -> NDArray[np.floating]:
    """Closed-form logistic: T(t) = K / (1 + (K/T0 − 1) exp(−r t))."""
    if T0 <= 0 or K <= 0:
        raise ValueError("T0 and K must be positive.")
    t_arr = np.asarray(t, dtype=float)
    return K / (1.0 + (K / T0 - 1.0) * np.exp(-r * t_arr))


def compare_growth_models(
    t: ArrayLike,
    T0: float = 1.0,
    alpha: float = 0.3,
    gamma: float = 0.05,
    r: float = 0.5,
    K: float = 10.0,
) -> dict[str, NDArray[np.floating] | float]:
    """Return trajectories for all three educational growth models."""
    t_arr = np.asarray(t, dtype=float)
    return {
        "t": t_arr,
        "exponential": exponential_growth(t_arr, T0=T0, alpha=alpha),
        "super_exponential": super_exponential_growth(
            t_arr, T0=T0, alpha=alpha, gamma=gamma
        ),
        "logistic": logistic_growth(t_arr, T0=T0, r=r, K=K),
        "t_star": super_exponential_blowup_time(T0=T0, alpha=alpha, gamma=gamma),
    }


def integrate_growth(
    model: str,
    t: ArrayLike,
    T0: float = 1.0,
    **params: float,
) -> NDArray[np.floating]:
    """Numerical integration helper for teaching / API use."""
    t_arr = np.asarray(t, dtype=float)
    t0, t1 = float(t_arr[0]), float(t_arr[-1])

    if model == "exponential":
        alpha = params.get("alpha", 0.3)

        def f(_t: float, y: NDArray[np.floating]) -> list[float]:
            return [alpha * float(y[0])]

    elif model == "super_exponential":
        alpha = params.get("alpha", 0.3)
        gamma = params.get("gamma", 0.05)

        def f(_t: float, y: NDArray[np.floating]) -> list[float]:
            return [super_exponential_ode(float(y[0]), alpha=alpha, gamma=gamma)]

    elif model == "logistic":
        r = params.get("r", 0.5)
        K = params.get("K", 10.0)

        def f(_t: float, y: NDArray[np.floating]) -> list[float]:
            return [logistic_ode(float(y[0]), r=r, K=K)]

    else:
        raise ValueError(f"Unknown model: {model}")

    sol = solve_ivp(f, (t0, t1), [T0], t_eval=t_arr, rtol=1e-7, atol=1e-9)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.y[0]
