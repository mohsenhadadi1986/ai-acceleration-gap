"""Unit tests for educational acceleration-gap models (v0.2)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from acceleration_gap import (
    adoption_derivative_sign,
    backlog_trajectory,
    critical_stress,
    overload_worsens_with_adoption,
    registry_payload,
    run_model,
)
from acceleration_gap.crossing import crossing_time
from acceleration_gap.erosion import classify_outcome, erosion_trajectory
from acceleration_gap.smooth_tipping import fold_bifurcation_curve, softplus
from acceleration_gap.team_flow import developer_ratio_coupled


def test_crossing_time_worked_example() -> None:
    t_c = crossing_time(T0=1.0, C0=2.0, alpha=0.3, beta=0.1)
    assert t_c == pytest.approx(math.log(2) / 0.2, rel=1e-9)


def test_backlog_grows_when_g_exceeds_v() -> None:
    t = np.linspace(0, 10, 11)
    W = backlog_trajectory(t, G=1.5, V=1.0, W0=0.0)
    assert W[-1] == pytest.approx(5.0, rel=1e-5)


def test_headline_g_gt_eta_q() -> None:
    assert adoption_derivative_sign(0.8, 0.5, 0.6) == pytest.approx(0.5)
    assert overload_worsens_with_adoption(0.8, 0.5, 0.6) is True
    assert overload_worsens_with_adoption(0.2, 0.5, 0.6) is False
    # Numerical derivative of R_dev(A)
    A = np.array([0.2, 0.21])
    R = developer_ratio_coupled(1.0, 1.0, A, g=0.8, eta=0.5, Q=0.6)
    assert R[1] > R[0]
    R2 = developer_ratio_coupled(1.0, 1.0, A, g=0.2, eta=0.5, Q=0.6)
    assert R2[1] < R2[0]


def test_critical_stress_formula() -> None:
    R0, a, b, kappa = 0.85, 1.0, 0.35, 0.55
    B_c = critical_stress(R0=R0, a=a, b=b, kappa=kappa)
    expected = a * (1 - R0) / (a * kappa * R0 - b)
    assert B_c == pytest.approx(expected)


def test_erosion_recover_below_and_runaway_above() -> None:
    R0, a, b, kappa = 0.85, 1.0, 0.35, 0.55
    B_c = critical_stress(R0=R0, a=a, b=b, kappa=kappa)
    below = classify_outcome(B0=B_c * 0.85, R0=R0, a=a, b=b, kappa=kappa, t_max=50)
    above = classify_outcome(B0=B_c * 1.15, R0=R0, a=a, b=b, kappa=kappa, t_max=50)
    assert below["outcome"] == "recover"
    assert above["outcome"] == "runaway"
    t = np.linspace(0, 40, 200)
    B_lo = erosion_trajectory(t, B0=B_c * 0.8, R0=R0, a=a, b=b, kappa=kappa)
    B_hi = erosion_trajectory(t, B0=B_c * 1.2, R0=R0, a=a, b=b, kappa=kappa)
    assert B_lo[-1] < B_c
    assert B_hi[-1] > B_c


def test_softplus_approaches_relu() -> None:
    x = np.array([-2.0, -0.5, 0.0, 0.5, 2.0])
    sp = softplus(x, eps=0.01)
    assert sp[0] == pytest.approx(0.0, abs=1e-3)
    assert sp[-1] == pytest.approx(2.0, abs=1e-2)


def test_fold_bifurcation_returns_curve() -> None:
    R0 = np.linspace(0.7, 0.98, 30)
    bif = fold_bifurcation_curve(R0)
    assert "R0" in bif and "fold_R0" in bif


def test_registry_from_content() -> None:
    payload = registry_payload()
    ids = [m["id"] for m in payload["models"]]
    assert ids[0] == "team_bottleneck"
    assert "adoption_overload" in ids
    assert "erosion_tipping" in ids
    assert "smooth_ews" in ids
    assert "test_your_team" in ids


def test_symbols_explained_on_first_appearance() -> None:
    payload = registry_payload()
    assert payload["headline_symbols"]
    assert all(s.get("plain") for s in payload["headline_symbols"])

    team = next(m for m in payload["models"] if m["id"] == "team_bottleneck")
    assert team["symbols"]
    assert all(s.get("first_appearance") for s in team["symbols"])
    assert all(s.get("plain") for s in team["symbols"])

    adoption = next(m for m in payload["models"] if m["id"] == "adoption_overload")
    by_sym = {s["symbol"]: s for s in adoption["symbols"]}
    assert by_sym["g"]["first_appearance"] is True
    assert by_sym["G"]["first_appearance"] is False  # introduced in team_bottleneck
    assert by_sym["g"]["plain"]

    # Parameters first seen in a later lesson stay readable via description.
    g_param = next(p for p in adoption["parameters"] if p["key"] == "g")
    assert g_param["first_appearance"] is True
    assert g_param["description"]


def test_runners_smoke() -> None:
    for model_id in (
        "team_bottleneck",
        "adoption_overload",
        "erosion_tipping",
        "smooth_ews",
        "acceleration_gap_analogy",
        "entropy_myths",
    ):
        result = run_model(model_id)
        assert isinstance(result, dict)
        assert len(result) > 0
