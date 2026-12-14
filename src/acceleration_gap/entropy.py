"""Shannon information entropy helper."""

from __future__ import annotations

from typing import Iterable

import numpy as np
from numpy.typing import NDArray


def shannon_entropy(
    probabilities: Iterable[float] | NDArray[np.floating],
    *,
    base: float = 2.0,
) -> float:
    """Shannon entropy ``H = −Σ p_i log_b(p_i)``.

    Zero-probability outcomes contribute nothing. Probabilities are normalized
    if they do not already sum to one (within a small tolerance).

    Parameters
    ----------
    probabilities :
        Nonnegative probability masses (or unnormalized weights).
    base :
        Logarithm base (``2`` → bits, ``e`` → nats, ``10`` → hartleys).

    Notes
    -----
    This measures uncertainty in a discrete distribution, not truthfulness or
    document volume. Reviewer uncertainty about AI output correctness is one
    illustrative application.
    """
    p = np.asarray(list(probabilities), dtype=float)
    if p.ndim != 1 or p.size == 0:
        raise ValueError("probabilities must be a non-empty 1-D sequence")
    if np.any(p < 0):
        raise ValueError("probabilities must be non-negative")
    total = float(np.sum(p))
    if total <= 0:
        raise ValueError("probabilities must sum to a positive value")
    p = p / total
    mask = p > 0
    return float(-np.sum(p[mask] * np.log(p[mask]) / np.log(base)))
