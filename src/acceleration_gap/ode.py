"""Shared ODE / time-series utilities used by models, API, and figures."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.integrate import solve_ivp


def time_grid(
    t_max: float,
    n: int = 200,
    t_min: float = 0.0,
) -> NDArray[np.floating]:
    """Evenly spaced time vector from t_min to t_max inclusive."""
    if n < 2:
        raise ValueError("n must be at least 2.")
    if t_max < t_min:
        raise ValueError("t_max must be >= t_min.")
    return np.linspace(t_min, t_max, n)


def integrate_scalar_ode(
    rhs: Callable[[float, float], float],
    t: ArrayLike,
    y0: float,
    *,
    rtol: float = 1e-7,
    atol: float = 1e-9,
    **solve_kwargs: Any,
) -> NDArray[np.floating]:
    """Integrate dy/dt = rhs(t, y) and return y(t) on the given grid."""
    t_arr = np.asarray(t, dtype=float)
    if t_arr.size == 0:
        return np.array([], dtype=float)
    t0, t1 = float(t_arr[0]), float(t_arr[-1])

    def f(tt: float, y: NDArray[np.floating]) -> list[float]:
        return [rhs(tt, float(y[0]))]

    sol = solve_ivp(
        f,
        (t0, t1),
        [y0],
        t_eval=t_arr,
        rtol=rtol,
        atol=atol,
        **solve_kwargs,
    )
    if not sol.success:
        raise RuntimeError(f"ODE integration failed: {sol.message}")
    return sol.y[0]


def _json_num(value: float) -> float | None:
    if np.isnan(value) or np.isinf(value):
        return None
    # Round for readable charts / JSON without changing educational meaning
    return float(round(float(value), 6))


def series_dict(
    t: ArrayLike,
    **series: ArrayLike,
) -> dict[str, list[float | None]]:
    """Convert numpy time series to JSON-friendly lists for the API."""
    out: dict[str, list[float | None]] = {
        "t": [_json_num(float(x)) for x in np.asarray(t, dtype=float)]
    }
    for key, values in series.items():
        arr = np.asarray(values, dtype=float)
        out[key] = [_json_num(float(v)) for v in arr]
    return out
