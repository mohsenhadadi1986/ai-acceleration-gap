"""AI adoption dynamics: dA/dt = λ(1 − A) − μA."""

from __future__ import annotations

from typing import Iterable

import numpy as np
from numpy.typing import NDArray


def adoption_equilibrium(*, lam: float = 0.4, mu: float = 0.15) -> float:
    """Equilibrium effective-adoption share ``A* = λ / (λ + μ)``.

    Parameters
    ----------
    lam :
        Rate of becoming an effective user (λ).
    mu :
        Rate at which effective use is lost or stopped (μ).
    """
    if lam < 0 or mu < 0:
        raise ValueError("lam and mu must be non-negative")
    denom = lam + mu
    if denom == 0:
        raise ValueError("lam + mu must be positive")
    return lam / denom


def adoption_trajectory(
    t: float | Iterable[float] | NDArray[np.floating],
    *,
    a0: float = 0.05,
    lam: float = 0.4,
    mu: float = 0.15,
) -> float | NDArray[np.floating]:
    """Closed-form solution of ``dA/dt = λ(1 − A) − μA``.

    With constant rates::

        A(t) = A* + (A0 − A*) * exp(-(λ + μ) t)

    where ``A* = λ / (λ + μ)``.
    """
    a_star = adoption_equilibrium(lam=lam, mu=mu)
    t_arr = np.asarray(t, dtype=float)
    result = a_star + (a0 - a_star) * np.exp(-(lam + mu) * t_arr)
    if np.ndim(t) == 0:
        return float(result)
    return result
