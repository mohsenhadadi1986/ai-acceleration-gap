"""Civilizational Acceleration Gap: T(t), C(t), R(t), and crossing time t_c.

Intuition
---------
Think of technological pressure T as how fast new capabilities arrive,
and adaptation capacity C as how fast people and institutions can keep up.
Their ratio R = T / C is the *acceleration gap*. When R crosses 1,
pressure matches capacity (inside this conceptual model).

Symbols
-------
T0, C0 : starting levels of pressure and capacity (dimensionless indices)
alpha  : continuous growth rate of technological pressure (1/time)
beta   : continuous growth rate of adaptation capacity (1/time)
t      : time
t_c    : time when T first equals C (requires T0 < C0 and alpha > beta)
"""

from __future__ import annotations

import math
from typing import Iterable

import numpy as np
from numpy.typing import ArrayLike, NDArray


def exponential_tech(
    t: ArrayLike,
    T0: float = 1.0,
    alpha: float = 0.3,
) -> NDArray[np.floating]:
    """Technological pressure: T(t) = T0 * exp(alpha * t).

    Parameters
    ----------
    t : array-like
        Time values.
    T0 : float
        Starting technological pressure (plain language: where we begin).
    alpha : float
        Growth rate of pressure (plain language: how fast tech accelerates).

    Returns
    -------
    ndarray
        T(t) at each time point.
    """
    t_arr = np.asarray(t, dtype=float)
    return T0 * np.exp(alpha * t_arr)


def exponential_capacity(
    t: ArrayLike,
    C0: float = 2.0,
    beta: float = 0.1,
) -> NDArray[np.floating]:
    """Adaptation capacity: C(t) = C0 * exp(beta * t).

    Parameters
    ----------
    t : array-like
        Time values.
    C0 : float
        Starting adaptation capacity.
    beta : float
        Growth rate of capacity (plain language: how fast society learns).

    Returns
    -------
    ndarray
        C(t) at each time point.
    """
    t_arr = np.asarray(t, dtype=float)
    return C0 * np.exp(beta * t_arr)


def ratio(
    t: ArrayLike,
    T0: float = 1.0,
    C0: float = 2.0,
    alpha: float = 0.3,
    beta: float = 0.1,
) -> NDArray[np.floating]:
    """Acceleration ratio R(t) = T(t) / C(t) = (T0/C0) * exp((alpha-beta)*t).

    R < 1 : capacity exceeds pressure (headroom)
    R = 1 : parity (model threshold, not an empirical law)
    R > 1 : overload relative to defined capacity
    """
    t_arr = np.asarray(t, dtype=float)
    return (T0 / C0) * np.exp((alpha - beta) * t_arr)


def crossing_time(
    T0: float = 1.0,
    C0: float = 2.0,
    alpha: float = 0.3,
    beta: float = 0.1,
) -> float:
    """Time when pressure first equals capacity: t_c = ln(C0/T0) / (alpha - beta).

    Worked example
    --------------
    T0=1, C0=2, alpha=0.3/yr, beta=0.1/yr → t_c = ln(2)/0.2 ≈ 3.47 years.

    Raises
    ------
    ValueError
        If parameters do not admit a future crossing (e.g. alpha <= beta
        when starting below capacity, or non-positive levels).
    """
    if T0 <= 0 or C0 <= 0:
        raise ValueError("T0 and C0 must be positive.")
    if alpha == beta:
        raise ValueError("alpha == beta: ratio is constant; no unique crossing.")
    # Solve (T0/C0) exp((alpha-beta) t) = 1
    # ⇒ (alpha-beta) t = ln(C0/T0)
    delta = alpha - beta
    log_ratio = math.log(C0 / T0)
    t_c = log_ratio / delta
    if t_c < 0:
        raise ValueError(
            "Crossing time is in the past for these parameters "
            f"(t_c={t_c:.4g}). Adjust T0, C0, alpha, or beta."
        )
    return t_c


def simulate_gap(
    t: Iterable[float] | ArrayLike,
    T0: float = 1.0,
    C0: float = 2.0,
    alpha: float = 0.3,
    beta: float = 0.1,
) -> dict[str, NDArray[np.floating] | float | None]:
    """Return T, C, R trajectories and crossing time (if defined)."""
    t_arr = np.asarray(list(t) if not hasattr(t, "__array__") else t, dtype=float)
    T = exponential_tech(t_arr, T0=T0, alpha=alpha)
    C = exponential_capacity(t_arr, C0=C0, beta=beta)
    R = T / C
    try:
        t_c: float | None = crossing_time(T0=T0, C0=C0, alpha=alpha, beta=beta)
    except ValueError:
        t_c = None
    return {"t": t_arr, "T": T, "C": C, "R": R, "t_c": t_c}
