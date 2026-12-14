"""Shannon information entropy helper.

Intuition
---------
H measures uncertainty in a probability distribution — e.g. a reviewer's
belief about whether an AI-generated answer is correct. It is *not* a
measure of truthfulness, document count, or social chaos.

H = − Σ pᵢ log₂(pᵢ)
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def shannon_entropy(p: ArrayLike, base: float = 2.0) -> float:
    """Compute H = −Σ p log_b p, ignoring zero-probability outcomes.

    Parameters
    ----------
    p : array-like
        Probabilities (need not be normalized; they will be renormalized).
    base : float
        Logarithm base (2 → bits, e → nats).

    Returns
    -------
    float
        Entropy in the chosen units.
    """
    arr = np.asarray(p, dtype=float).ravel()
    if arr.size == 0:
        raise ValueError("Probability vector is empty.")
    if np.any(arr < 0):
        raise ValueError("Probabilities must be non-negative.")
    total = float(arr.sum())
    if total <= 0:
        raise ValueError("Probabilities must sum to a positive value.")
    probs = arr / total
    mask = probs > 0
    logs = np.log(probs[mask]) / np.log(base)
    return float(-np.sum(probs[mask] * logs))


def binary_entropy(p: float, base: float = 2.0) -> float:
    """Entropy of a Bernoulli(p) — handy for 'correct vs incorrect' examples."""
    if not 0.0 <= p <= 1.0:
        raise ValueError("p must be in [0, 1].")
    return shannon_entropy([p, 1.0 - p], base=base)


def entropy_trajectory_from_confidence(
    confidence: ArrayLike,
) -> NDArray[np.floating]:
    """Map a confidence that AI output is correct → binary entropy in bits.

    Educational demo: as confidence → 0.5, uncertainty peaks at 1 bit.
    """
    c = np.asarray(confidence, dtype=float)
    out = np.empty_like(c)
    for i, val in enumerate(c.ravel()):
        out.ravel()[i] = binary_entropy(float(np.clip(val, 0.0, 1.0)))
    return out.reshape(c.shape)
