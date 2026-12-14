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
                "R0": 0.85,
                "B0": 1.0,
                "a": 1.0,
                "b": 0.35,
                "kappa": 0.55,
                "t_max": 20,
            }
        },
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


def test_scenario_seeds(client: TestClient) -> None:
    listed = client.get("/api/v1/scenarios")
    assert listed.status_code == 200
    assert listed.json()["total"] >= 1
