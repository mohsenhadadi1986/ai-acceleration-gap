"""API integration tests."""

from __future__ import annotations

import math

import pytest
from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_list_models_ordered(client: TestClient) -> None:
    res = client.get("/api/v1/models")
    assert res.status_code == 200
    body = res.json()
    ids = [m["id"] for m in body["models"]]
    assert ids[0] == "team_bottleneck"
    assert "adoption_overload" in ids
    assert "erosion_tipping" in ids
    assert body.get("headline_symbols")
    erosion = next(m for m in body["models"] if m["id"] == "erosion_tipping")
    assert any(p["key"] == "R_dev0" for p in erosion["parameters"])


def test_simulate_headline(client: TestClient) -> None:
    res = client.post(
        "/api/v1/models/adoption_overload/simulate",
        json={"parameters": {"g": 0.8, "eta": 0.5, "Q": 0.6, "A": 0.5}},
    )
    assert res.status_code == 200
    data = res.json()["result"]
    assert data["worsens"] is True
    assert data["delta"] == pytest.approx(0.5)


def test_simulate_erosion(client: TestClient) -> None:
    res = client.post(
        "/api/v1/models/erosion_tipping/simulate",
        json={
            "parameters": {
                "R_dev0": 0.85,
                "B0": 1.0,
                "a": 1.0,
                "b": 0.35,
                "kappa": 0.55,
                "t_max": 20,
            }
        },
    )
    assert res.status_code == 200
    body = res.json()["result"]
    assert "B_c" in body
    assert body["R_dev0"] == pytest.approx(0.85)


def test_simulate_erosion_legacy_R0_alias(client: TestClient) -> None:
    res = client.post(
        "/api/v1/models/erosion_tipping/simulate",
        json={"parameters": {"R0": 0.85, "B0": 1.0, "t_max": 15}},
    )
    assert res.status_code == 200
    assert "B_c" in res.json()["result"]


def test_analogy_crossing(client: TestClient) -> None:
    res = client.post(
        "/api/v1/models/acceleration_gap_analogy/simulate",
        json={
            "parameters": {
                "T0": 1.0,
                "C0": 2.0,
                "alpha": 0.3,
                "beta": 0.1,
                "t_max": 10.0,
            }
        },
    )
    assert res.status_code == 200
    assert res.json()["result"]["t_c"] == pytest.approx(math.log(2) / 0.2)


def test_csv_metrics(client: TestClient) -> None:
    res = client.post(
        "/api/v1/github/csv-metrics",
        json={
            "rows": [
                {"week": "2025-W01", "opened": 10, "merged": 7},
                {"week": "2025-W02", "opened": 12, "merged": 9},
            ]
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["W"][-1] == pytest.approx(6.0)
    assert "measurement_caveats" in body
    assert "g_etaQ_estimate" in body


def test_csv_metrics_optional_columns(client: TestClient) -> None:
    res = client.post(
        "/api/v1/github/csv-metrics",
        json={
            "rows": [
                {
                    "week": "2025-W01",
                    "opened": 10,
                    "merged": 7,
                    "open_backlog": 15,
                    "median_merge_hours": 12.0,
                    "reopened": 1,
                    "adoption": 0.2,
                },
                {
                    "week": "2025-W02",
                    "opened": 14,
                    "merged": 8,
                    "open_backlog": 21,
                    "median_merge_hours": 20.0,
                    "reopened": 2,
                    "adoption": 0.6,
                },
            ]
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["W"] == [15.0, 21.0]
    assert body["median_merge_hours"][0] == pytest.approx(12.0)
    assert body["g_etaQ_estimate"]["g_hat"]


def test_example_snapshot(client: TestClient) -> None:
    res = client.get("/api/v1/github/example-snapshot")
    assert res.status_code == 200
    body = res.json()
    assert len(body["weeks"]) >= 20
    assert body["weeks"][0] == "2026-W26"
    assert body["source"] == "committed_snapshot"
    assert "g_etaQ_estimate" in body


def test_scenario_seeds(client: TestClient) -> None:
    listed = client.get("/api/v1/scenarios")
    assert listed.status_code == 200
    assert listed.json()["total"] >= 1
    erosion = [
        s
        for s in listed.json()["items"]
        if s["model_id"] == "erosion_tipping" and s.get("is_seed")
    ]
    assert erosion
    assert "R_dev0" in erosion[0]["parameters"]


def test_public_config(client: TestClient) -> None:
    res = client.get("/api/v1/config")
    assert res.status_code == 200
    body = res.json()
    assert "allow_scenario_writes" in body
    assert "read_only" in body
    assert body["allow_scenario_writes"] is True  # test env defaults writable
    assert body["read_only"] is False
    assert "paper_pdf_path" in body


def test_scenario_writes_blocked_when_read_only(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    from app.core import config as config_mod

    monkeypatch.setenv("ALLOW_SCENARIO_WRITES", "false")
    config_mod.get_settings.cache_clear()
    try:
        assert client.get("/api/v1/config").json()["allow_scenario_writes"] is False
        res = client.post(
            "/api/v1/scenarios",
            json={
                "title": "should fail",
                "model_id": "team_bottleneck",
                "parameters": {"G": 1.0, "V": 1.0},
            },
        )
        assert res.status_code == 403
    finally:
        monkeypatch.delenv("ALLOW_SCENARIO_WRITES", raising=False)
        config_mod.get_settings.cache_clear()


def test_github_live_fetch_disabled(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    from app.core import config as config_mod

    monkeypatch.setenv("ALLOW_GITHUB_LIVE_FETCH", "false")
    config_mod.get_settings.cache_clear()
    try:
        res = client.get("/api/v1/github/pr-metrics?owner=fastapi&repo=fastapi")
        assert res.status_code == 403
        # Snapshot still works
        snap = client.get("/api/v1/github/example-snapshot")
        assert snap.status_code == 200
    finally:
        monkeypatch.delenv("ALLOW_GITHUB_LIVE_FETCH", raising=False)
        config_mod.get_settings.cache_clear()
