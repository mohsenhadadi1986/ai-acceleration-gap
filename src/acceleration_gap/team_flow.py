"""Software-team flow: generation G, validation V, backlog W, and AI coupling.

Core educational model (preferred over abstract R=T/C):

    dW/dt = G − V
    R_dev = G / V

With AI adoption A and quality Q:

    G = G₀ (1 + g A)
    V = V₀ (1 + η Q A)

Headline result
---------------
d(G/V)/dA > 0  ⟺  g > η Q

Plain language: AI worsens the overload ratio exactly when it boosts
generation more than it boosts *safe* verification.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def generation_rate(G0: float, A: ArrayLike, g: float) -> NDArray[np.floating]:
    """G = G₀ (1 + g A)."""
    if G0 <= 0:
        raise ValueError("G0 must be positive.")
    A_arr = np.asarray(A, dtype=float)
    return G0 * (1.0 + g * A_arr)


def validation_rate(
    V0: float,
    A: ArrayLike,
    eta: float,
    Q: float,
) -> NDArray[np.floating]:
    """V = V₀ (1 + η Q A)."""
    if V0 <= 0:
        raise ValueError("V0 must be positive.")
    if not 0.0 <= Q <= 1.0:
        raise ValueError("Q must be in [0, 1].")
    A_arr = np.asarray(A, dtype=float)
    return V0 * (1.0 + eta * Q * A_arr)


def developer_ratio_coupled(
    G0: float = 1.0,
    V0: float = 1.0,
    A: ArrayLike = 0.5,
    g: float = 0.8,
    eta: float = 0.4,
    Q: float = 0.7,
) -> NDArray[np.floating]:
    """R_dev(A) = G(A)/V(A)."""
    G = generation_rate(G0, A, g)
    V = validation_rate(V0, A, eta, Q)
    return G / V


def overload_worsens_with_adoption(g: float, eta: float, Q: float) -> bool:
    """True iff d(G/V)/dA > 0, i.e. g > η Q."""
    return g > eta * Q


def adoption_derivative_sign(g: float, eta: float, Q: float) -> float:
    """Return g − ηQ (positive ⇒ AI worsens R_dev as adoption rises)."""
    return g - eta * Q


def backlog_trajectory(
    t: ArrayLike,
    G: ArrayLike,
    V: ArrayLike,
    W0: float = 0.0,
) -> NDArray[np.floating]:
    """Integrate dW/dt = G − V (can be negative → backlog shrinks)."""
    t_arr = np.asarray(t, dtype=float)
    G_arr = np.asarray(G, dtype=float)
    V_arr = np.asarray(V, dtype=float)
    if G_arr.ndim == 0:
        G_arr = np.full_like(t_arr, float(G_arr))
    if V_arr.ndim == 0:
        V_arr = np.full_like(t_arr, float(V_arr))
    excess = G_arr - V_arr
    if t_arr.size <= 1:
        return np.full_like(t_arr, W0)
    dt = np.diff(t_arr)
    mid = 0.5 * (excess[:-1] + excess[1:])
    W = np.empty_like(t_arr)
    W[0] = W0
    W[1:] = W0 + np.cumsum(mid * dt)
    return W


def gv_map(
    g_values: ArrayLike,
    eta: float,
    Q: float,
) -> dict[str, NDArray[np.floating]]:
    """For a grid of g, mark where AI worsens overload (g > ηQ)."""
    g_arr = np.asarray(g_values, dtype=float)
    threshold = eta * Q
    return {
        "g": g_arr,
        "eta_Q": np.full_like(g_arr, threshold),
        "worsens": (g_arr > threshold).astype(float),
        "delta": g_arr - threshold,
    }
