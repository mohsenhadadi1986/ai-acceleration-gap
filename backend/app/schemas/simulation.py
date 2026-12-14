"""Pydantic request/response wrappers for simulation endpoints."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class SimulationRequest(BaseModel):
    """Optional parameter overrides for a model run."""

    parameters: dict[str, float] = Field(
        default_factory=dict,
        description="Overrides merged on top of registry defaults",
    )


class SimulationResponse(BaseModel):
    model_id: str
    result: dict[str, Any]
    disclaimer: str = (
        "Conceptual educational model — not an empirical forecast."
    )


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str
    environment: str


class ErrorResponse(BaseModel):
    detail: str
