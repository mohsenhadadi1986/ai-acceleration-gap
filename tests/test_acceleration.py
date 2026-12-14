"""Tests for T(t), C(t), R(t), and crossing time."""

from __future__ import annotations

import math

import numpy as np
import pytest

from acceleration_gap.acceleration import (
    acceleration_ratio,
    capacity_over_time,
    crossing_time,
    technology_over_time,
)


def test_crossing_time_paper_example() -> None:
    tc = crossing_time(t0=1.0, c0=2.0, alpha=0.3, beta=0.1)
    assert tc == pytest.approx(math.log(2) / 0.2, rel=1e-12)
    assert tc == pytest.approx(3.4657359027997265, rel=1e-9)


def test_equality_at_crossing() -> None:
    params = dict(t0=1.0, c0=2.0, alpha=0.3, beta=0.1)
    tc = crossing_time(**params)
    t_val = technology_over_time(tc, t0=params["t0"], alpha=params["alpha"])
    c_val = capacity_over_time(tc, c0=params["c0"], beta=params["beta"])
    assert t_val == pytest.approx(c_val, rel=1e-10)
    assert acceleration_ratio(tc, **params) == pytest.approx(1.0, rel=1e-10)


def test_ratio_closed_form() -> None:
    t = np.linspace(0, 5, 11)
    r = acceleration_ratio(t, t0=1.0, c0=2.0, alpha=0.3, beta=0.1)
    expected = (1.0 / 2.0) * np.exp((0.3 - 0.1) * t)
    np.testing.assert_allclose(r, expected)


def test_crossing_requires_unequal_rates() -> None:
    with pytest.raises(ValueError):
        crossing_time(t0=1.0, c0=2.0, alpha=0.2, beta=0.2)
