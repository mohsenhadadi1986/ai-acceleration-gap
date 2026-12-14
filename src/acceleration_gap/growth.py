"""Growth-model comparison: exponential, super-exponential, and logistic."""

from __future__ import annotations

import math
from typing import Iterable

import numpy as np
from numpy.typing import NDArray


def exponential_growth(
    t: float | Iterable[float] | NDArray[np.floating],
    *,
    t0: float = 1.0,
    alpha: float = 0.3,
) -> float | NDArray[np.floating]:
    """``T(t) = T0 * exp(alpha * t)``."""
    t_arr = np.asarray(t, dtype=float)
    result = t0 * np.exp(alpha * t_arr)
    if np.ndim(t) == 0:
        return float(result)
    return result


def super_exponential_ode(
    t_val: float,
    *,
    alpha: float = 0.2,
    gamma: float = 0.05,
) -> float:
    """``dT/dt = alpha T + gamma T^2`` (positive feedback schematic)."""
    return alpha * t_val + gamma * t_val**2


def super_exponential_blowup_time(
    *,
    t0: float = 1.0,
    alpha: float = 0.2,
    gamma: float = 0.05,
) -> float:
    """Finite-time blow-up for the Riccati/super-exponential ODE.

    .. math::

        t^* = (1 / \\alpha) \\ln(1 + \\alpha / (\\gamma T_0))

    Valid for ``alpha > 0``, ``gamma > 0``, ``T0 > 0``. This is a mathematical
    property of the unbounded model, not evidence that real computing capacity
    is unbounded.
    """
    if alpha <= 0 or gamma <= 0 or t0 <= 0:
        raise ValueError("alpha, gamma, and t0 must be positive")
    return (1.0 / alpha) * math.log(1.0 + alpha / (gamma * t0))


def super_exponential_growth(
    t: float | Iterable[float] | NDArray[np.floating],
    *,
    t0: float = 1.0,
    alpha: float = 0.2,
    gamma: float = 0.05,
) -> float | NDArray[np.floating]:
    """Closed-form solution of ``dT/dt = alpha T + gamma T^2``.

    .. math::

        T(t) = \\frac{\\alpha T_0 e^{\\alpha t}}
                    {\\alpha + \\gamma T_0 (1 - e^{\\alpha t})}

    Diverges as ``t → t*``. Values at or beyond ``t*`` are returned as ``inf``.
    """
    t_star = super_exponential_blowup_time(t0=t0, alpha=alpha, gamma=gamma)
    t_arr = np.asarray(t, dtype=float)
    exp_at = np.exp(alpha * t_arr)
    denom = alpha + gamma * t0 * (1.0 - exp_at)
    with np.errstate(divide="ignore", invalid="ignore"):
        result = (alpha * t0 * exp_at) / denom
    result = np.where(t_arr >= t_star - 1e-12, np.inf, result)
    result = np.where(denom <= 0, np.inf, result)
    if np.ndim(t) == 0:
        return float(result)
    return result


def logistic_ode(t_val: float, *, r: float = 0.5, k: float = 10.0) -> float:
    """``dT/dt = r T (1 − T/K)``."""
    return r * t_val * (1.0 - t_val / k)


def logistic_growth(
    t: float | Iterable[float] | NDArray[np.floating],
    *,
    t0: float = 1.0,
    r: float = 0.5,
    k: float = 10.0,
) -> float | NDArray[np.floating]:
    """Closed-form logistic growth.

    .. math::

        T(t) = \\frac{K T_0 e^{r t}}{K + T_0 (e^{r t} - 1)}
    """
    if k <= 0:
        raise ValueError("carrying capacity K must be positive")
    t_arr = np.asarray(t, dtype=float)
    exp_rt = np.exp(r * t_arr)
    result = (k * t0 * exp_rt) / (k + t0 * (exp_rt - 1.0))
    if np.ndim(t) == 0:
        return float(result)
    return result
