"""Developer automation bottleneck: R_dev = G / V.

Intuition
---------
AI can generate changes faster than teams can review, test, and ship them.
When generation G exceeds validation V, an unvalidated backlog grows —
a team-level analogy for institutional oversight lagging technology.

Symbols
-------
G(t) : generated work rate (compatible units per time)
V(t) : validated work rate (same units)
R_dev : generation-to-validation ratio
U(t) : accumulated unvalidated backlog
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def developer_ratio(G: ArrayLike, V: ArrayLike) -> NDArray[np.floating]:
    """R_dev = G / V."""
    G_arr = np.asarray(G, dtype=float)
    V_arr = np.asarray(V, dtype=float)
    if np.any(V_arr <= 0):
        raise ValueError("Validation rate V must be positive.")
    return G_arr / V_arr


def accumulated_backlog(
    t: ArrayLike,
    G: ArrayLike,
    V: ArrayLike,
    U0: float = 0.0,
) -> NDArray[np.floating]:
    """Accumulate unvalidated work: dU/dt = max(0, G − V), discretized.

    For constant G and V with G > V, U(t) = U0 + (G − V) t.
    When arrays vary, uses cumulative trapezoidal integration of excess.
    """
    t_arr = np.asarray(t, dtype=float)
    G_arr = np.asarray(G, dtype=float)
    V_arr = np.asarray(V, dtype=float)

    if G_arr.ndim == 0:
        G_arr = np.full_like(t_arr, float(G_arr))
    if V_arr.ndim == 0:
        V_arr = np.full_like(t_arr, float(V_arr))

    excess = np.maximum(0.0, G_arr - V_arr)
    if t_arr.size == 0:
        return np.array([], dtype=float)
    if t_arr.size == 1:
        return np.array([U0], dtype=float)

    # Cumulative integral of excess generation
    dt = np.diff(t_arr)
    # Midpoint excess for each interval
    mid = 0.5 * (excess[:-1] + excess[1:])
    increments = mid * dt
    U = np.empty_like(t_arr)
    U[0] = U0
    U[1:] = U0 + np.cumsum(increments)
    return U
