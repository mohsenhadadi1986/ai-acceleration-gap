"""Linear accumulated stress: dB/dt = a max(0, R−1) − b B.

Intuition
---------
When the acceleration ratio R stays above 1, unresolved problems pile up
(backlogs, skill gaps, security debt). Recovery at rate b pulls stress down.
With fixed overload, stress approaches a finite plateau — overload alone
does not imply infinite collapse in this linear model.

Symbols
-------
B(t) : accumulated unresolved stress
R    : acceleration ratio T/C
a    : stress accumulation strength under overload
b    : linear recovery rate
B*   : equilibrium stress = a(R−1)/b when R > 1, else 0
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def stress_equilibrium(R: float, a: float = 1.0, b: float = 0.5) -> float:
    """Stationary stress B* for fixed R.

    B* = a * max(0, R − 1) / b
    """
    if b <= 0:
        raise ValueError("Recovery rate b must be positive.")
    if a < 0:
        raise ValueError("Accumulation strength a must be non-negative.")
    return a * max(0.0, R - 1.0) / b


def stress_trajectory(
    t: ArrayLike,
    R: float = 1.5,
    B0: float = 0.0,
    a: float = 1.0,
    b: float = 0.5,
) -> NDArray[np.floating]:
    """Closed-form B(t) for constant R.

    dB/dt + b B = a max(0, R−1)
    B(t) = B* + (B0 − B*) exp(−b t)
    """
    t_arr = np.asarray(t, dtype=float)
    B_star = stress_equilibrium(R=R, a=a, b=b)
    return B_star + (B0 - B_star) * np.exp(-b * t_arr)
