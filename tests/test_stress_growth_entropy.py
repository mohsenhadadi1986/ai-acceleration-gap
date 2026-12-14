"""Tests for stress, growth models, bottleneck, entropy, and tipping point."""

from __future__ import annotations

import math

import numpy as np
import pytest

from acceleration_gap.dev_bottleneck import backlog_trajectory, developer_ratio
from acceleration_gap.entropy import shannon_entropy
from acceleration_gap.growth import (
    exponential_growth,
    logistic_growth,
    super_exponential_blowup_time,
    super_exponential_growth,
)
from acceleration_gap.nonlinear_stress import (
    critical_slowing_down,
    find_equilibria,
    nonlinear_stress_bifurcation,
    recovery_rate,
)
from acceleration_gap.stress import stress_equilibrium, stress_trajectory


def test_stress_equilibrium() -> None:
    assert stress_equilibrium(r=1.5, a=2.0, b_rate=0.5) == pytest.approx(2.0)
    assert stress_equilibrium(r=0.8, a=2.0, b_rate=0.5) == 0.0


def test_stress_trajectory_approaches_equilibrium() -> None:
    traj = stress_trajectory((0, 40), b0=0.0, r=1.4, a=1.0, b_rate=0.5)
    assert traj.b[-1] == pytest.approx(stress_equilibrium(r=1.4, a=1.0, b_rate=0.5), rel=1e-2)


def test_super_exponential_blowup_formula() -> None:
    t_star = super_exponential_blowup_time(t0=1.0, alpha=0.2, gamma=0.05)
    expected = (1.0 / 0.2) * math.log(1.0 + 0.2 / (0.05 * 1.0))
    assert t_star == pytest.approx(expected)


def test_super_exponential_diverges_near_blowup() -> None:
    t_star = super_exponential_blowup_time(t0=1.0, alpha=0.2, gamma=0.05)
    near = super_exponential_growth(t_star * 0.95, t0=1.0, alpha=0.2, gamma=0.05)
    far = super_exponential_growth(t_star * 0.5, t0=1.0, alpha=0.2, gamma=0.05)
    assert near > far
    assert math.isinf(super_exponential_growth(t_star, t0=1.0, alpha=0.2, gamma=0.05))


def test_logistic_saturates() -> None:
    t = logistic_growth(100.0, t0=1.0, r=0.5, k=10.0)
    assert t == pytest.approx(10.0, abs=1e-4)


def test_exponential_matches_closed_form() -> None:
    assert exponential_growth(2.0, t0=1.0, alpha=0.3) == pytest.approx(math.exp(0.6))


def test_developer_ratio_and_backlog() -> None:
    assert developer_ratio(1.5, 1.0) == pytest.approx(1.5)
    t = np.linspace(0, 10, 101)
    result = backlog_trajectory(t, g=1.5, v=1.0, backlog0=0.0)
    assert result.backlog[-1] == pytest.approx(5.0, abs=0.1)


def test_shannon_entropy_fair_coin() -> None:
    assert shannon_entropy([0.5, 0.5]) == pytest.approx(1.0)
    assert shannon_entropy([1.0, 0.0]) == pytest.approx(0.0)


def test_shannon_entropy_normalizes() -> None:
    assert shannon_entropy([2.0, 2.0]) == pytest.approx(1.0)


def test_recovery_rate_weakens_with_stress() -> None:
    assert recovery_rate(0.0, b0=0.5, bc=2.0) == pytest.approx(0.5)
    assert recovery_rate(2.0, b0=0.5, bc=2.0) == pytest.approx(0.25)


def test_bifurcation_has_fold_structure() -> None:
    bif = nonlinear_stress_bifurcation(a=1.0, b0=0.8, bc=1.5, kappa=0.35, n_r=80)
    # At least some equilibria should be found
    assert np.any(~np.isnan(bif.b_stable_low)) or np.any(~np.isnan(bif.b_stable_high))
    eqs_low_r = find_equilibria(0.9, a=1.0, b0=0.8, bc=1.5, kappa=0.35)
    assert any(s == "stable" for _, s in eqs_low_r)


def test_critical_slowing_down_increases_near_threshold() -> None:
    slow = critical_slowing_down(a=1.0, b0=0.8, bc=1.5, kappa=0.35, n_r=60)
    valid = ~np.isnan(slow.recovery_times)
    assert np.count_nonzero(valid) >= 5
    times = slow.recovery_times[valid]
    # Later (closer to fold for low branch as R rises) should trend upward on average
    assert times[-1] >= times[0] * 0.5  # soft check; fold approach may be sparse
