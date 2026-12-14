"""Capacity boosted by safe, effective AI use."""

from __future__ import annotations

from typing import Iterable

import numpy as np
from numpy.typing import NDArray


def capacity_with_ai(
    *,
    c0: float | Iterable[float] | NDArray[np.floating] = 1.0,
    a: float | Iterable[float] | NDArray[np.floating] = 0.5,
    q: float | Iterable[float] | NDArray[np.floating] = 0.7,
    eta: float = 1.0,
) -> float | NDArray[np.floating]:
    """Adaptation capacity with AI contribution.

    .. math::

        C = C_0 [1 + \\eta A Q]

    Parameters
    ----------
    c0 :
        Baseline adaptation capacity.
    a :
        Effective adoption share in ``[0, 1]``.
    q :
        Quality / safety of use in ``[0, 1]``.
    eta :
        Assumed nonnegative contribution factor of safe, effective AI use.
    """
    c0_arr = np.asarray(c0, dtype=float)
    a_arr = np.asarray(a, dtype=float)
    q_arr = np.asarray(q, dtype=float)
    result = c0_arr * (1.0 + eta * a_arr * q_arr)
    if result.ndim == 0:
        return float(result)
    return result


def ratio_with_ai(
    *,
    t: float | Iterable[float] | NDArray[np.floating],
    c0: float | Iterable[float] | NDArray[np.floating] = 1.0,
    a: float | Iterable[float] | NDArray[np.floating] = 0.5,
    q: float | Iterable[float] | NDArray[np.floating] = 0.7,
    eta: float = 1.0,
) -> float | NDArray[np.floating]:
    """Acceleration ratio with AI-augmented capacity.

    .. math::

        R = T / \\{ C_0 [1 + \\eta A Q] \\}
    """
    t_arr = np.asarray(t, dtype=float)
    c = capacity_with_ai(c0=c0, a=a, q=q, eta=eta)
    result = t_arr / np.asarray(c, dtype=float)
    if result.ndim == 0:
        return float(result)
    return result
