"""API integration tests."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_list_models(client: TestClient) -> None:
    res = client.get("/api/v1/models")
    assert res.status_code == 200
    body = res.json()
    assert "models" in body
    assert len(body["models"]) >= 7


def test_simulate_acceleration_gap(client: TestClient) -> None:
    import math

    import pytest

    res = client.post(
        "/api/v1/models/acceleration_gap/simulate",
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
    data = res.json()["result"]
    assert data["t_c"] == pytest.approx(math.log(2) / 0.2)


def test_unknown_model(client: TestClient) -> None:
    res = client.get("/api/v1/models/not_a_model")
    assert res.status_code == 404


def test_scenario_crud(client: TestClient) -> None:
    # Seeds exist
    listed = client.get("/api/v1/scenarios")
    assert listed.status_code == 200
    assert listed.json()["total"] >= 1

    created = client.post(
        "/api/v1/scenarios",
        json={
            "title": "My test preset",
            "model_id": "adoption",
            "parameters": {"A0": 0.2, "lam": 0.5, "mu": 0.1, "t_max": 10},
            "notes": "integration test",
        },
    )
    assert created.status_code == 201
    scenario_id = created.json()["id"]

    got = client.get(f"/api/v1/scenarios/{scenario_id}")
    assert got.status_code == 200
    assert got.json()["title"] == "My test preset"

    patched = client.patch(
        f"/api/v1/scenarios/{scenario_id}",
        json={"title": "Renamed preset"},
    )
    assert patched.status_code == 200
    assert patched.json()["title"] == "Renamed preset"

    deleted = client.delete(f"/api/v1/scenarios/{scenario_id}")
    assert deleted.status_code == 204


def test_cannot_delete_seed(client: TestClient) -> None:
    items = client.get("/api/v1/scenarios").json()["items"]
    seed = next(s for s in items if s["is_seed"])
    res = client.delete(f"/api/v1/scenarios/{seed['id']}")
    assert res.status_code == 400
