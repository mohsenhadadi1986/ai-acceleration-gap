"""Pydantic schemas for scenario CRUD."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ScenarioBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    model_id: str = Field(..., min_length=1, max_length=64, examples=["acceleration_gap"])
    parameters: dict[str, Any] = Field(
        ...,
        description="Parameter map matching the model's registry keys",
        examples=[{"T0": 1.0, "C0": 2.0, "alpha": 0.3, "beta": 0.1, "t_max": 10.0}],
    )
    notes: str | None = Field(default=None, max_length=4000)


class ScenarioCreate(ScenarioBase):
    """Payload to create a new saved scenario."""


class ScenarioUpdate(BaseModel):
    """Partial update for an existing scenario."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    model_id: str | None = Field(default=None, min_length=1, max_length=64)
    parameters: dict[str, Any] | None = None
    notes: str | None = Field(default=None, max_length=4000)

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("title must not be blank")
        return value


class ScenarioRead(ScenarioBase):
    """Scenario as returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    is_seed: bool
    created_at: datetime
    updated_at: datetime


class ScenarioList(BaseModel):
    items: list[ScenarioRead]
    total: int
