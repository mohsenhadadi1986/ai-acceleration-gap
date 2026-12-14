"""Unit tests for educational acceleration-gap models."""

from __future__ import annotations

import math

import numpy as np
import pytest

from acceleration_gap import (
    adoption_equilibrium,
    adoption_trajectory,
    accumulated_backlog,
    binary_entropy,
    capacity_with_ai,
    critical_R,
    crossing_time,
    developer_ratio,
    exponential_growth,
    logistic_growth,
    nonlinear_stress_equilibrium,
    nonlinear_stress_trajectory,
    ratio,
    run_model,
    shannon_entropy,
    stress_equilibrium,
    stress_trajectory,
    super_exponential_blowup_time,
)
from acceleration_gap.parameters import MODEL_REGISTRY, defaults_for, registry_payload


def test_crossing_time_worked_example() -> None:
    """Paper example: T0=1, C0=2, alpha=0.3, beta=0.1 → t_c ≈ 3.47 yr."""
    t_c = crossing_time(T0=1.0, C0=2.0, alpha=0.3, beta=0.1)
    assert t_c == pytest.approx(math.log(2) / 0.2, rel=1e-9)
    assert t_c == pytest.approx(3.4657359, rel=1e-5)


def test_ratio_at_crossing_is_one() -> None:
    t_c = crossing_time(T0=1.0, C0=2.0, alpha=0.3, beta=0.1)
    assert ratio(t_c, T0=1.0, C0=2.0, alpha=0.3, beta=0.1) == pytest.approx(1.0)


def test_adoption_equilibrium() -> None:
    assert adoption_equilibrium(0.4, 0.15) == pytest.approx(0.4 / 0.55)
    t = np.linspace(0, 40, 50)
    A = adoption_trajectory(t, A0=0.1, lam=0.4, mu=0.15)
    assert A[-1] == pytest.approx(adoption_equilibrium(0.4, 0.15), rel=1e-3)


def test_capacity_with_ai() -> None:
    C = capacity_with_ai(1.0, 0.5, Q=0.8, eta=0.5)
    assert float(C) == pytest.approx(1.0 * (1 + 0.5 * 0.5 * 0.8))


def test_dev_bottleneck_backlog() -> None:
    t = np.linspace(0, 10, 11)
    U = accumulated_backlog(t, G=1.5, V=1.0, U0=0.0)
    assert U[-1] == pytest.approx(5.0, rel=1e-6)
    assert developer_ratio(1.5, 1.0) == pytest.approx(1.5)


def test_stress_equilibrium_and_trajectory() -> None:
    assert stress_equilibrium(1.5, a=1.0, b=0.5) == pytest.approx(1.0)
    assert stress_equilibrium(0.8, a=1.0, b=0.5) == pytest.approx(0.0)
    t = np.linspace(0, 30, 40)
    B = stress_trajectory(t, R=1.5, B0=0.0, a=1.0, b=0.5)
    assert B[-1] == pytest.approx(1.0, rel=1e-3)


def test_super_exponential_blowup() -> None:
    t_star = super_exponential_blowup_time(T0=1.0, alpha=0.3, gamma=0.05)
    expected = (1 / 0.3) * math.log(1 + 0.3 / 0.05)
    assert t_star == pytest.approx(expected)


def test_logistic_approaches_K() -> None:
    t = np.linspace(0, 40, 50)
    T = logistic_growth(t, T0=1.0, r=0.5, K=10.0)
    assert T[-1] == pytest.approx(10.0, rel=1e-3)


def test_exponential_growth() -> None:
    assert float(exponential_growth(0.0, T0=2.0, alpha=0.3)) == pytest.approx(2.0)


def test_shannon_entropy() -> None:
    assert shannon_entropy([0.5, 0.5]) == pytest.approx(1.0)
    assert binary_entropy(0.5) == pytest.approx(1.0)
    assert binary_entropy(1.0) == pytest.approx(0.0)


def test_nonlinear_stress_critical_R() -> None:
    Rc = critical_R(a=1.0, b0=0.8, Bc=1.0)
    assert Rc == pytest.approx(1.8)
    # Below critical: finite equilibrium
    eqs = nonlinear_stress_equilibrium(R=1.4, a=1.0, b0=0.8, Bc=1.0)
    assert len(eqs) == 1 and eqs[0] > 0
    # Above critical: no finite equilibrium
    assert nonlinear_stress_equilibrium(R=2.0, a=1.0, b0=0.8, Bc=1.0) == []


def test_nonlinear_trajectory_runs() -> None:
    t = np.linspace(0, 10, 50)
    B = nonlinear_stress_trajectory(t, R=1.3, B0=0.1)
    assert B.shape == t.shape
    assert np.all(np.isfinite(B))


def test_registry_and_runners() -> None:
    payload = registry_payload()
    assert len(payload["models"]) == len(MODEL_REGISTRY)
    for model in MODEL_REGISTRY:
        defaults = defaults_for(model["id"])
        result = run_model(model["id"], **defaults)
        assert isinstance(result, dict)
        assert len(result) > 0


def test_crossing_rejects_no_future_crossing() -> None:
    with pytest.raises(ValueError):
        crossing_time(T0=1.0, C0=2.0, alpha=0.1, beta=0.3)
