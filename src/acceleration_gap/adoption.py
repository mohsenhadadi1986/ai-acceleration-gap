"""AI adoption dynamics: dA/dt = λ(1−A) − μA.

Intuition
---------
Access to AI tools is not the same as *effective* use. People start using
tools usefully at rate λ, and stop or lose effective use at rate μ
(training gaps, security incidents, distrust, policy bans).

Symbols
-------
A(t) : share of professionals using AI effectively on appropriate tasks (0–1)
λ    : lambda — rate of becoming an effective user (1/time)
μ    : mu — rate of losing effective use (1/time)
A*   : long-run equilibrium = λ / (λ + μ)
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def adoption_equilibrium(lam: float = 0.4, mu: float = 0.15) -> float:
    """Equilibrium effective adoption A* = λ / (λ + μ).

    Plain language: the long-run share of effective users when join and
    leave rates are constant.
    """
    if lam < 0 or mu < 0:
        raise ValueError("lam and mu must be non-negative.")
    if lam + mu == 0:
        raise ValueError("lam + mu must be positive.")
    return lam / (lam + mu)


def adoption_trajectory(
    t: ArrayLike,
    A0: float = 0.1,
    lam: float = 0.4,
    mu: float = 0.15,
) -> NDArray[np.floating]:
    """Closed-form solution of dA/dt = λ(1−A) − μA.

    A(t) = A* + (A0 − A*) exp(−(λ+μ)t)

    Parameters
    ----------
    t : array-like
        Time values.
    A0 : float
        Initial effective adoption share (0–1).
    lam : float
        Adoption rate λ.
    mu : float
        Discontinuation rate μ.
    """
    if not 0.0 <= A0 <= 1.0:
        raise ValueError("A0 must be between 0 and 1.")
    t_arr = np.asarray(t, dtype=float)
    a_star = adoption_equilibrium(lam=lam, mu=mu)
    return a_star + (A0 - a_star) * np.exp(-(lam + mu) * t_arr)
