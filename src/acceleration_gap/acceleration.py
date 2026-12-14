"""Civilizational Acceleration Gap: T(t), C(t), R(t), and crossing time t_c."""

from __future__ import annotations

import math
from typing import Iterable

import numpy as np
from numpy.typing import NDArray


def technology_over_time(
    t: float | Iterable[float] | NDArray[np.floating],
    *,
    t0: float = 1.0,
    alpha: float = 0.3,
) -> float | NDArray[np.floating]:
    """Technological pressure index ``T(t) = T0 * exp(alpha * t)``.

    Parameters
    ----------
    t :
        Time (years) or array of times.
    t0 :
        Initial technological pressure ``T0``.
    alpha :
        Continuous growth rate of technological pressure.
    """
    t_arr = np.asarray(t, dtype=float)
    result = t0 * np.exp(alpha * t_arr)
    if np.ndim(t) == 0:
        return float(result)
    return result


def capacity_over_time(
    t: float | Iterable[float] | NDArray[np.floating],
    *,
    c0: float = 2.0,
    beta: float = 0.1,
) -> float | NDArray[np.floating]:
    """Adaptation capacity index ``C(t) = C0 * exp(beta * t)``.

    Parameters
    ----------
    t :
        Time (years) or array of times.
    c0 :
        Initial adaptation capacity ``C0``.
    beta :
        Continuous growth rate of adaptation capacity.
    """
    t_arr = np.asarray(t, dtype=float)
    result = c0 * np.exp(beta * t_arr)
    if np.ndim(t) == 0:
        return float(result)
    return result


def acceleration_ratio(
    t: float | Iterable[float] | NDArray[np.floating],
    *,
    t0: float = 1.0,
    c0: float = 2.0,
    alpha: float = 0.3,
    beta: float = 0.1,
) -> float | NDArray[np.floating]:
    """Civilizational Acceleration Ratio ``R(t) = T(t) / C(t)``.

    Equivalent closed form::

        R(t) = (T0 / C0) * exp((alpha - beta) * t)

    ``R < 1``: capacity exceeds pressure; ``R = 1``: parity; ``R > 1``: overload
    relative to the model's defined capacity. ``R = 1`` is an operational
    threshold for the model, not an empirically demonstrated physical critical
    point for civilization.
    """
    t_arr = np.asarray(t, dtype=float)
    result = (t0 / c0) * np.exp((alpha - beta) * t_arr)
    if np.ndim(t) == 0:
        return float(result)
    return result


def crossing_time(
    *,
    t0: float = 1.0,
    c0: float = 2.0,
    alpha: float = 0.3,
    beta: float = 0.1,
) -> float:
    """Time ``t_c`` at which ``T(t_c) = C(t_c)`` under unequal exponential growth.

    .. math::

        t_c = \\ln(C_0 / T_0) / (\\alpha - \\beta)

    Requires ``alpha != beta``. When ``T0 < C0`` and ``alpha > beta``, ``t_c`` is
    positive and marks first equality of pressure and capacity.

    Raises
    ------
    ValueError
        If ``alpha == beta`` (no unique finite crossing from unequal rates) or
        if arguments yield a non-positive ``C0/T0``.
    """
    if math.isclose(alpha, beta):
        raise ValueError("alpha and beta must differ for a unique finite crossing time")
    if t0 <= 0 or c0 <= 0:
        raise ValueError("t0 and c0 must be positive")
    return math.log(c0 / t0) / (alpha - beta)
