"""Stochastic stress with early-warning signals (variance, lag-1 AC).

Euler–Maruyama discretization of

    dB = f(B) dt + σ dW

where f is the smooth tipping drift controlled by R_dev0. Rolling variance
and lag-1 autocorrelation are computed on a trailing window — classic
indicators that often rise as a fold bifurcation is approached
(Scheffer et al. 2009).
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from .erosion import _resolve_R_dev0
from .smooth_tipping import smooth_rhs


def euler_maruyama(
    t: NDArray[np.floating],
    B0: float,
    *,
    R_dev0: float | None = None,
    R0: float | None = None,
    a: float = 1.0,
    b: float = 0.45,
    kappa: float = 0.55,
    eps: float = 0.15,
    sigma: float = 0.08,
    seed: int | None = 42,
) -> NDArray[np.floating]:
    """Simulate one noisy trajectory on time grid t."""
    r0 = _resolve_R_dev0(R_dev0, R0)
    rng = np.random.default_rng(seed)
    B = np.empty_like(t, dtype=float)
    B[0] = max(0.0, B0)
    for i in range(len(t) - 1):
        dt = float(t[i + 1] - t[i])
        drift = smooth_rhs(B[i], R_dev0=r0, a=a, b=b, kappa=kappa, eps=eps)
        noise = sigma * np.sqrt(max(dt, 0.0)) * rng.normal()
        B[i + 1] = max(0.0, B[i] + drift * dt + noise)
    return B


def rolling_variance(x: NDArray[np.floating], window: int) -> NDArray[np.floating]:
    """Trailing rolling variance; NaN until the window is full."""
    out = np.full_like(x, np.nan, dtype=float)
    if window < 2 or len(x) < window:
        return out
    csum = np.cumsum(np.insert(x, 0, 0.0))
    csum2 = np.cumsum(np.insert(x * x, 0, 0.0))
    for i in range(window - 1, len(x)):
        s = csum[i + 1] - csum[i + 1 - window]
        s2 = csum2[i + 1] - csum2[i + 1 - window]
        mean = s / window
        out[i] = s2 / window - mean * mean
    return out


def rolling_lag1_acf(x: NDArray[np.floating], window: int) -> NDArray[np.floating]:
    """Trailing lag-1 autocorrelation."""
    out = np.full_like(x, np.nan, dtype=float)
    if window < 3 or len(x) < window:
        return out
    for i in range(window - 1, len(x)):
        seg = x[i + 1 - window : i + 1]
        x0 = seg[:-1]
        x1 = seg[1:]
        x0c = x0 - x0.mean()
        x1c = x1 - x1.mean()
        denom = np.sqrt(np.sum(x0c**2) * np.sum(x1c**2))
        out[i] = float(np.sum(x0c * x1c) / denom) if denom > 1e-12 else np.nan
    return out


def early_warning_run(
    *,
    t_max: float = 80.0,
    n: int = 800,
    B0: float = 0.2,
    R_dev0_start: float | None = None,
    R_dev0_end: float | None = None,
    R0_start: float = 0.82,
    R0_end: float = 0.96,
    a: float = 1.0,
    b: float = 0.45,
    kappa: float = 0.55,
    eps: float = 0.15,
    sigma: float = 0.08,
    window: int = 80,
    seed: int | None = 7,
) -> dict[str, NDArray[np.floating] | float]:
    """Ramp R_dev0 slowly while recording B(t), variance, and lag-1 ACF."""
    start = float(R_dev0_start if R_dev0_start is not None else R0_start)
    end = float(R_dev0_end if R_dev0_end is not None else R0_end)
    t = np.linspace(0.0, t_max, n)
    R_path = np.linspace(start, end, n)
    rng = np.random.default_rng(seed)
    B = np.empty(n, dtype=float)
    B[0] = max(0.0, B0)
    for i in range(n - 1):
        dt = float(t[i + 1] - t[i])
        drift = smooth_rhs(
            B[i], R_dev0=float(R_path[i]), a=a, b=b, kappa=kappa, eps=eps
        )
        noise = sigma * np.sqrt(max(dt, 0.0)) * rng.normal()
        B[i + 1] = max(0.0, B[i] + drift * dt + noise)
    var = rolling_variance(B, window)
    acf = rolling_lag1_acf(B, window)
    return {
        "t": t,
        "B": B,
        "R_dev0": R_path,
        "R0": R_path,
        "variance": var,
        "acf1": acf,
        "window": float(window),
    }
