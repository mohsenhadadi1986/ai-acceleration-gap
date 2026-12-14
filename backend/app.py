"""FastAPI backend exposing Civilizational Acceleration Gap models."""

from __future__ import annotations

from typing import Any

import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from acceleration_gap.acceleration import (
    acceleration_ratio,
    capacity_over_time,
    crossing_time,
    technology_over_time,
)
from acceleration_gap.adoption import adoption_equilibrium, adoption_trajectory
from acceleration_gap.capacity_ai import capacity_with_ai, ratio_with_ai
from acceleration_gap.dev_bottleneck import backlog_trajectory
from acceleration_gap.entropy import shannon_entropy
from acceleration_gap.growth import (
    exponential_growth,
    logistic_growth,
    super_exponential_blowup_time,
    super_exponential_growth,
)
from acceleration_gap.nonlinear_stress import (
    critical_slowing_down,
    integrate_nonlinear_stress,
    nonlinear_stress_bifurcation,
)
from acceleration_gap.stress import stress_equilibrium, stress_trajectory

app = FastAPI(
    title="Civilizational Acceleration Gap API",
    description=(
        "Conceptual models from Haddadi's article on AI acceleration and "
        "civilizational stability. Not forecasts."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AccelerationParams(BaseModel):
    t0: float = Field(1.0, gt=0, description="Initial technological pressure T0")
    c0: float = Field(2.0, gt=0, description="Initial adaptation capacity C0")
    alpha: float = Field(0.3, description="Growth rate of T")
    beta: float = Field(0.1, description="Growth rate of C")
    t_max: float = Field(8.0, gt=0)
    n_points: int = Field(200, ge=10, le=2000)


class AdoptionParams(BaseModel):
    a0: float = Field(0.05, ge=0, le=1)
    lam: float = Field(0.4, ge=0, alias="lambda")
    mu: float = Field(0.15, ge=0)
    t_max: float = Field(20.0, gt=0)
    n_points: int = Field(200, ge=10, le=2000)

    model_config = {"populate_by_name": True}


class CapacityAIParams(BaseModel):
    t_pressure: float = Field(1.2, gt=0, alias="T")
    c0: float = Field(1.0, gt=0)
    a: float = Field(0.5, ge=0, le=1)
    q: float = Field(0.7, ge=0, le=1)
    eta: float = Field(1.0, ge=0)

    model_config = {"populate_by_name": True}


class StressParams(BaseModel):
    r: float = Field(1.5, description="Acceleration ratio R")
    a: float = Field(1.0, gt=0)
    b_rate: float = Field(0.5, gt=0)
    b0: float = Field(0.0, ge=0)
    t_max: float = Field(25.0, gt=0)
    n_points: int = Field(300, ge=10, le=2000)


class GrowthParams(BaseModel):
    t0: float = Field(1.0, gt=0)
    alpha: float = Field(0.25, gt=0)
    gamma: float = Field(0.04, gt=0)
    r: float = Field(0.45, gt=0)
    k: float = Field(12.0, gt=0)
    t_max: float = Field(8.0, gt=0)
    n_points: int = Field(300, ge=10, le=2000)


class DevBottleneckParams(BaseModel):
    g_low: float = Field(1.1, gt=0)
    g_high: float = Field(1.8, gt=0)
    switch_time: float = Field(8.0, ge=0)
    v: float = Field(1.0, gt=0)
    backlog0: float = Field(0.0, ge=0)
    t_max: float = Field(20.0, gt=0)
    n_points: int = Field(301, ge=10, le=2000)


class NonlinearStressParams(BaseModel):
    a: float = Field(1.0, gt=0)
    b0: float = Field(0.8, gt=0)
    bc: float = Field(1.5, gt=0)
    kappa: float = Field(0.35, ge=0)
    r_min: float = Field(0.6, gt=0)
    r_max: float = Field(2.2, gt=0)
    n_r: int = Field(120, ge=20, le=500)
    trajectory_r: float = Field(1.3, gt=0)
    trajectory_b0: float = Field(0.2, ge=0)
    t_max: float = Field(40.0, gt=0)


class EntropyParams(BaseModel):
    probabilities: list[float]


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/meta")
def meta() -> dict[str, Any]:
    return {
        "title": "Civilizational Acceleration Gap",
        "hypothesis": "R(t) = T(t) / C(t)",
        "disclaimer": (
            "These models are conceptual illustrations from the accompanying paper. "
            "They are not established physical laws, have not been empirically calibrated "
            "for civilizational prediction, and must not be treated as forecasts."
        ),
        "author": "Mohsen Haddadi",
        "sections": [
            "acceleration",
            "adoption",
            "capacity_ai",
            "stress",
            "growth",
            "dev_bottleneck",
            "nonlinear_stress",
            "entropy",
        ],
    }


@app.post("/api/acceleration")
def api_acceleration(params: AccelerationParams) -> dict[str, Any]:
    t = np.linspace(0.0, params.t_max, params.n_points)
    try:
        tc = crossing_time(
            t0=params.t0, c0=params.c0, alpha=params.alpha, beta=params.beta
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "t": t.tolist(),
        "T": np.asarray(technology_over_time(t, t0=params.t0, alpha=params.alpha)).tolist(),
        "C": np.asarray(capacity_over_time(t, c0=params.c0, beta=params.beta)).tolist(),
        "R": np.asarray(
            acceleration_ratio(
                t, t0=params.t0, c0=params.c0, alpha=params.alpha, beta=params.beta
            )
        ).tolist(),
        "t_c": tc,
        "params": params.model_dump(),
    }


@app.post("/api/adoption")
def api_adoption(params: AdoptionParams) -> dict[str, Any]:
    t = np.linspace(0.0, params.t_max, params.n_points)
    a = adoption_trajectory(t, a0=params.a0, lam=params.lam, mu=params.mu)
    return {
        "t": t.tolist(),
        "A": np.asarray(a).tolist(),
        "A_star": adoption_equilibrium(lam=params.lam, mu=params.mu),
        "params": params.model_dump(by_alias=True),
    }


@app.post("/api/capacity-ai")
def api_capacity_ai(params: CapacityAIParams) -> dict[str, Any]:
    c = capacity_with_ai(c0=params.c0, a=params.a, q=params.q, eta=params.eta)
    r = ratio_with_ai(t=params.t_pressure, c0=params.c0, a=params.a, q=params.q, eta=params.eta)
    return {"C": c, "R": r, "params": params.model_dump(by_alias=True)}


@app.post("/api/stress")
def api_stress(params: StressParams) -> dict[str, Any]:
    traj = stress_trajectory(
        (0.0, params.t_max),
        b0=params.b0,
        r=params.r,
        a=params.a,
        b_rate=params.b_rate,
        n_points=params.n_points,
    )
    return {
        "t": traj.t.tolist(),
        "B": traj.b.tolist(),
        "B_star": stress_equilibrium(r=params.r, a=params.a, b_rate=params.b_rate),
        "params": params.model_dump(),
    }


@app.post("/api/growth")
def api_growth(params: GrowthParams) -> dict[str, Any]:
    t_star = super_exponential_blowup_time(
        t0=params.t0, alpha=params.alpha, gamma=params.gamma
    )
    t_max = min(params.t_max, t_star * 0.92)
    t = np.linspace(0.0, t_max, params.n_points)
    return {
        "t": t.tolist(),
        "exponential": np.asarray(
            exponential_growth(t, t0=params.t0, alpha=params.alpha)
        ).tolist(),
        "super_exponential": np.asarray(
            super_exponential_growth(
                t, t0=params.t0, alpha=params.alpha, gamma=params.gamma
            )
        ).tolist(),
        "logistic": np.asarray(
            logistic_growth(t, t0=params.t0, r=params.r, k=params.k)
        ).tolist(),
        "t_star": t_star,
        "params": params.model_dump(),
    }


@app.post("/api/dev-bottleneck")
def api_dev_bottleneck(params: DevBottleneckParams) -> dict[str, Any]:
    t = np.linspace(0.0, params.t_max, params.n_points)
    g = np.where(t < params.switch_time, params.g_low, params.g_high)
    result = backlog_trajectory(t, g=g, v=params.v, backlog0=params.backlog0)
    return {
        "t": result.t.tolist(),
        "G": result.g.tolist(),
        "V": result.v.tolist(),
        "backlog": result.backlog.tolist(),
        "R_dev": np.asarray(result.r_dev).tolist(),
        "params": params.model_dump(),
    }


@app.post("/api/nonlinear-stress")
def api_nonlinear_stress(params: NonlinearStressParams) -> dict[str, Any]:
    r_values = np.linspace(params.r_min, params.r_max, params.n_r)
    bif = nonlinear_stress_bifurcation(
        r_values,
        a=params.a,
        b0=params.b0,
        bc=params.bc,
        kappa=params.kappa,
    )
    slow = critical_slowing_down(
        r_values,
        a=params.a,
        b0=params.b0,
        bc=params.bc,
        kappa=params.kappa,
        branch="low",
    )
    traj = integrate_nonlinear_stress(
        (0.0, params.t_max),
        b0_state=params.trajectory_b0,
        r=params.trajectory_r,
        a=params.a,
        b0=params.b0,
        bc=params.bc,
        kappa=params.kappa,
    )
    return {
        "bifurcation": {
            "R": bif.r_values.tolist(),
            "B_stable_low": _nan_to_none(bif.b_stable_low),
            "B_stable_high": _nan_to_none(bif.b_stable_high),
            "B_unstable": _nan_to_none(bif.b_unstable),
            "r_fold_low": bif.r_fold_low,
            "r_fold_high": bif.r_fold_high,
        },
        "slowing": {
            "R": slow.r_values.tolist(),
            "recovery_time": _nan_to_none(slow.recovery_times),
            "r_fold": slow.r_fold,
        },
        "trajectory": {"t": traj.t.tolist(), "B": traj.b.tolist()},
        "params": params.model_dump(),
    }


@app.post("/api/entropy")
def api_entropy(params: EntropyParams) -> dict[str, Any]:
    try:
        h = shannon_entropy(params.probabilities)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"H": h, "bits": h, "probabilities": params.probabilities}


def _nan_to_none(arr: np.ndarray) -> list[float | None]:
    return [None if (isinstance(x, float) and np.isnan(x)) else float(x) for x in arr]


def create_app() -> FastAPI:
    return app


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=True)
