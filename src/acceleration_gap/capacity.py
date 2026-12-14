"""Capacity boosted by safe, effective AI use.

Intuition
---------
Buying tools is not enough. Real capacity rises only when people use AI
*effectively* (A) and *safely/reliably* (Q). The parameter η (eta) scales
how much that combination helps.

C = C0 * [1 + η * A * Q]
R = T / C

Symbols
-------
C0 : baseline adaptation capacity without AI assistance
A  : effective adoption share (0–1)
Q  : quality/safety of use (0–1)
η  : eta — strength of the AI contribution (dimensionless)
T  : technological pressure
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def capacity_with_ai(
    C0: ArrayLike,
    A: ArrayLike,
    Q: ArrayLike = 0.7,
    eta: float = 0.5,
) -> NDArray[np.floating]:
    """C = C0 [1 + η A Q].

    Assumes AI's contribution is non-negative. Harmful deployments that
    *reduce* capacity below baseline need a richer model.
    """
    if eta < 0:
        raise ValueError("eta should be non-negative in this simplified model.")
    C0_arr = np.asarray(C0, dtype=float)
    A_arr = np.asarray(A, dtype=float)
    Q_arr = np.asarray(Q, dtype=float)
    return C0_arr * (1.0 + eta * A_arr * Q_arr)


def ratio_with_ai_capacity(
    T: ArrayLike,
    C0: ArrayLike,
    A: ArrayLike,
    Q: ArrayLike = 0.7,
    eta: float = 0.5,
) -> NDArray[np.floating]:
    """R = T / {C0 [1 + η A Q]}."""
    C = capacity_with_ai(C0=C0, A=A, Q=Q, eta=eta)
    T_arr = np.asarray(T, dtype=float)
    if np.any(C <= 0):
        raise ValueError("Capacity must stay positive.")
    return T_arr / C
