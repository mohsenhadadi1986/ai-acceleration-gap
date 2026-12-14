"""Unit tests for educational acceleration-gap models (v0.3)."""

from __future__ import annotations

import math
from pathlib import Path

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
from acceleration_gap.adoption_estimate import estimate_from_weekly_series, estimate_g_etaQ
from acceleration_gap.crossing import crossing_time
from acceleration_gap.erosion import classify_outcome, erosion_trajectory, eroded_validation
from acceleration_gap.smooth_tipping import fold_bifurcation_curve, softplus
from acceleration_gap.team_flow import developer_ratio_coupled

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data" / "examples" / "fastapi_fastapi_weekly.csv"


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
    A = np.array([0.2, 0.21])
    R = developer_ratio_coupled(1.0, 1.0, A, g=0.8, eta=0.5, Q=0.6)
    assert R[1] > R[0]
    R2 = developer_ratio_coupled(1.0, 1.0, A, g=0.2, eta=0.5, Q=0.6)
    assert R2[1] < R2[0]


def test_critical_stress_formula_on_R_dev0() -> None:
    R_dev0, a, b, kappa = 0.85, 1.0, 0.35, 0.55
    B_c = critical_stress(R_dev0=R_dev0, a=a, b=b, kappa=kappa)
    expected = a * (1 - R_dev0) / (a * kappa * R_dev0 - b)
    assert B_c == pytest.approx(expected)
    # Legacy R0 alias still works
    assert critical_stress(R0=R_dev0, a=a, b=b, kappa=kappa) == pytest.approx(B_c)


def test_erosion_recover_below_and_runaway_above() -> None:
    R_dev0, a, b, kappa = 0.85, 1.0, 0.35, 0.55
    B_c = critical_stress(R_dev0=R_dev0, a=a, b=b, kappa=kappa)
    below = classify_outcome(
        B0=B_c * 0.85, R_dev0=R_dev0, a=a, b=b, kappa=kappa, t_max=50
    )
    above = classify_outcome(
        B0=B_c * 1.15, R_dev0=R_dev0, a=a, b=b, kappa=kappa, t_max=50
    )
    assert below["outcome"] == "recover"
    assert above["outcome"] == "runaway"
    t = np.linspace(0, 40, 200)
    B_lo = erosion_trajectory(
        t, B0=B_c * 0.8, R_dev0=R_dev0, a=a, b=b, kappa=kappa
    )
    B_hi = erosion_trajectory(
        t, B0=B_c * 1.2, R_dev0=R_dev0, a=a, b=b, kappa=kappa
    )
    assert B_lo[-1] < B_c
    assert B_hi[-1] > B_c


def test_eroded_validation_raises_R_dev() -> None:
    V0, G, kappa, B = 1.0, 0.85, 0.55, 2.0
    V = float(eroded_validation(V0, B, kappa))
    R_dev0 = G / V0
    R_dev = G / V
    assert R_dev == pytest.approx(R_dev0 * (1 + kappa * B))


def test_softplus_approaches_relu() -> None:
    x = np.array([-2.0, -0.5, 0.0, 0.5, 2.0])
    sp = softplus(x, eps=0.01)
    assert sp[0] == pytest.approx(0.0, abs=1e-3)
    assert sp[-1] == pytest.approx(2.0, abs=1e-2)


def test_fold_bifurcation_returns_curve() -> None:
    R_dev0 = np.linspace(0.7, 0.98, 30)
    bif = fold_bifurcation_curve(R_dev0)
    assert "R_dev0" in bif and "fold_R_dev0" in bif


def test_registry_from_content() -> None:
    payload = registry_payload()
    ids = [m["id"] for m in payload["models"]]
    assert ids[0] == "team_bottleneck"
    assert "adoption_overload" in ids
    assert "erosion_tipping" in ids
    assert "smooth_ews" in ids
    assert "test_your_team" in ids
    erosion = next(m for m in payload["models"] if m["id"] == "erosion_tipping")
    keys = {p["key"] for p in erosion["parameters"]}
    assert "R_dev0" in keys
    assert "R0" not in keys


def test_symbols_explained_on_first_appearance() -> None:
    payload = registry_payload()
    assert payload["headline_symbols"]
    assert all(s.get("plain") for s in payload["headline_symbols"])

    team = next(m for m in payload["models"] if m["id"] == "team_bottleneck")
    assert team["symbols"]
    assert all(s.get("first_appearance") for s in team["symbols"])

    adoption = next(m for m in payload["models"] if m["id"] == "adoption_overload")
    by_sym = {s["symbol"]: s for s in adoption["symbols"]}
    assert by_sym["g"]["first_appearance"] is True
    assert by_sym["G"]["first_appearance"] is False
    assert by_sym["g"]["plain"]


def test_site_title_matches_team_focus() -> None:
    payload = registry_payload()
    assert "Verify" in (payload.get("title") or "")
    assert "civilizational" in (payload.get("subtitle") or "").lower()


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
    erosion = run_model("erosion_tipping", R_dev0=0.85, B0=1.0)
    assert "R_dev0" in erosion
    # Legacy client key still accepted
    legacy = run_model("erosion_tipping", R0=0.85, B0=1.0)
    assert legacy["B_c"] == pytest.approx(erosion["B_c"])


def test_estimate_g_etaQ_worked_example() -> None:
    out = estimate_g_etaQ(
        G_before=10,
        G_after=16,
        V_before=9,
        V_after=11,
        A_before=0.2,
        A_after=0.7,
        V_quality_before=9,
        V_quality_after=11,
    )
    assert out["g_hat"] == pytest.approx(1.2)
    assert out["etaQ_hat"] == pytest.approx((11 / 9 - 1) / 0.5)
    assert out["worsens"] is True
    assert out["caveats"]


def test_estimate_from_weekly_series() -> None:
    G = [10, 11, 12, 15, 16, 17]
    V = [9, 9, 10, 11, 11, 12]
    out = estimate_from_weekly_series(G, V, A_before=0.2, A_after=0.7)
    assert out["g_hat"] > 0
    assert "etaQ_hat" in out


def test_fastapi_snapshot_exists_and_parses() -> None:
    assert SNAPSHOT.exists()
    import csv

    from acceleration_gap.adoption_estimate import estimate_from_weekly_series as est

    rows = list(csv.DictReader(SNAPSHOT.open(encoding="utf-8")))
    assert len(rows) >= 20
    assert rows[0]["week"] == "2026-W26"
    G = [float(r["opened"]) for r in rows]
    V = [float(r["merged"]) for r in rows]
    out = est(G, V, A_before=0.2, A_after=0.7)
    assert "g_hat" in out
