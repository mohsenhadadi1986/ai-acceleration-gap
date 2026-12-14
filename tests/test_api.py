"""Smoke tests for the FastAPI surface."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.app import app

client = TestClient(app)


def test_health() -> None:
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_acceleration_paper_example() -> None:
    res = client.post(
        "/api/acceleration",
        json={"t0": 1, "c0": 2, "alpha": 0.3, "beta": 0.1, "t_max": 8, "n_points": 50},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["t_c"] == pytest.approx(3.4657, rel=1e-3)
    assert len(body["t"]) == 50


def test_entropy_endpoint() -> None:
    res = client.post("/api/entropy", json={"probabilities": [0.5, 0.5]})
    assert res.status_code == 200
    assert res.json()["H"] == pytest.approx(1.0)


def test_nonlinear_stress_endpoint() -> None:
    res = client.post(
        "/api/nonlinear-stress",
        json={
            "a": 1.0,
            "b0": 0.8,
            "bc": 1.5,
            "kappa": 0.35,
            "n_r": 40,
            "trajectory_r": 1.3,
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert "bifurcation" in body
    assert "slowing" in body
    assert len(body["trajectory"]["t"]) > 10
