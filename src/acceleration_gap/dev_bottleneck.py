"""Developer automation bottleneck: R_dev = G / V and unvalidated backlog."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
from numpy.typing import NDArray


def developer_ratio(
    g: float | Iterable[float] | NDArray[np.floating],
    v: float | Iterable[float] | NDArray[np.floating],
) -> float | NDArray[np.floating]:
    """Developer throughput ratio ``R_dev = G / V``.

    When ``R_dev > 1`` for an extended period, unvalidated work accumulates.
    """
    g_arr = np.asarray(g, dtype=float)
    v_arr = np.asarray(v, dtype=float)
    if np.any(v_arr <= 0):
        raise ValueError("validation rate V must be positive")
    result = g_arr / v_arr
    if result.ndim == 0:
        return float(result)
    return result


@dataclass(frozen=True)
class BacklogResult:
    """Time series for generated work, validated work, and accumulated backlog."""

    t: NDArray[np.floating]
    g: NDArray[np.floating]
    v: NDArray[np.floating]
    backlog: NDArray[np.floating]
    r_dev: NDArray[np.floating]


def backlog_trajectory(
    t: Iterable[float] | NDArray[np.floating],
    *,
    g: float | Iterable[float] | NDArray[np.floating] = 1.5,
    v: float | Iterable[float] | NDArray[np.floating] = 1.0,
    backlog0: float = 0.0,
) -> BacklogResult:
    """Accumulate unvalidated backlog ``dU/dt = G − V`` (clipped at zero).

    Parameters
    ----------
    t :
        Time grid (must be sorted ascending).
    g :
        Generated work rate (compatible units per time).
    v :
        Validated work rate.
    backlog0 :
        Initial unvalidated backlog.
    """
    t_arr = np.asarray(t, dtype=float)
    if t_arr.ndim != 1 or t_arr.size < 2:
        raise ValueError("t must be a 1-D array with at least two points")
    if np.any(np.diff(t_arr) <= 0):
        raise ValueError("t must be strictly increasing")

    g_arr = np.broadcast_to(np.asarray(g, dtype=float), t_arr.shape).copy()
    v_arr = np.broadcast_to(np.asarray(v, dtype=float), t_arr.shape).copy()
    backlog = np.empty_like(t_arr)
    backlog[0] = backlog0
    for i in range(1, len(t_arr)):
        dt = t_arr[i] - t_arr[i - 1]
        backlog[i] = max(0.0, backlog[i - 1] + (g_arr[i - 1] - v_arr[i - 1]) * dt)

    r_dev = developer_ratio(g_arr, v_arr)
    return BacklogResult(t=t_arr, g=g_arr, v=v_arr, backlog=backlog, r_dev=np.asarray(r_dev))
