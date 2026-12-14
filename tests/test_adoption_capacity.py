"""Tests for adoption and AI-augmented capacity."""

from __future__ import annotations

import numpy as np
import pytest

from acceleration_gap.adoption import adoption_equilibrium, adoption_trajectory
from acceleration_gap.capacity_ai import capacity_with_ai, ratio_with_ai


def test_adoption_equilibrium() -> None:
    assert adoption_equilibrium(lam=0.4, mu=0.1) == pytest.approx(0.8)


def test_adoption_approaches_equilibrium() -> None:
    a_star = adoption_equilibrium(lam=0.3, mu=0.2)
    a_inf = adoption_trajectory(50.0, a0=0.0, lam=0.3, mu=0.2)
    assert a_inf == pytest.approx(a_star, abs=1e-6)


def test_capacity_with_ai() -> None:
    c = capacity_with_ai(c0=2.0, a=0.5, q=0.8, eta=1.0)
    assert c == pytest.approx(2.0 * (1.0 + 0.4))


def test_ratio_with_ai_array() -> None:
    t = np.array([1.0, 2.0])
    r = ratio_with_ai(t=t, c0=1.0, a=0.5, q=1.0, eta=1.0)
    np.testing.assert_allclose(r, t / 1.5)
