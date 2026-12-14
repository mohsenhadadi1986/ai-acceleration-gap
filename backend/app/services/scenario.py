"""Business rules for scenario presets."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from acceleration_gap.parameters import get_model

from app.models.scenario import Scenario
from app.repositories.scenario import ScenarioRepository
from app.schemas.scenario import ScenarioCreate, ScenarioUpdate
from app.services.simulation import SimulationService

# Paper worked-example presets (seeded once on startup)
PAPER_SEED_SCENARIOS: list[dict[str, Any]] = [
    {
        "title": "Paper example: crossing time ≈ 3.47 yr",
        "model_id": "acceleration_gap",
        "parameters": {"T0": 1.0, "C0": 2.0, "alpha": 0.3, "beta": 0.1, "t_max": 10.0},
        "notes": (
            "Hypothetical illustration from the article: "
            "t_c = ln(2)/0.2 ≈ 3.47 years. Not a forecast."
        ),
    },
    {
        "title": "Adoption with moderate distrust",
        "model_id": "adoption",
        "parameters": {"A0": 0.1, "lam": 0.4, "mu": 0.15, "t_max": 15.0},
        "notes": "A* = λ/(λ+μ) ≈ 0.73 — access ≠ universal effective use.",
    },
    {
        "title": "Safe AI boosts capacity",
        "model_id": "capacity_ai",
        "parameters": {"T": 1.5, "C0": 1.0, "A": 0.5, "Q": 0.7, "eta": 0.5},
        "notes": "C = C0[1 + η A Q]; quality Q matters as much as adoption A.",
    },
    {
        "title": "Dev bottleneck: generation ahead of validation",
        "model_id": "dev_bottleneck",
        "parameters": {"G": 1.4, "V": 1.0, "U0": 0.0, "t_max": 12.0},
        "notes": "Unvalidated backlog grows when G > V.",
    },
    {
        "title": "Linear stress under mild overload",
        "model_id": "stress",
        "parameters": {"R": 1.5, "B0": 0.0, "a": 1.0, "b": 0.5, "t_max": 15.0},
        "notes": "B* = a(R−1)/b = 1.0 — finite plateau, not collapse.",
    },
    {
        "title": "Nonlinear tipping: approach R_crit",
        "model_id": "nonlinear_stress",
        "parameters": {
            "R": 1.6,
            "B0": 0.1,
            "a": 1.0,
            "b0": 0.8,
            "Bc": 1.0,
            "t_max": 20.0,
        },
        "notes": (
            "Recovery weakens with stress; R_crit = 1 + b0·Bc/a = 1.8. "
            "Near the threshold, recovery slows (Scheffer et al. 2009)."
        ),
    },
    {
        "title": "Growth comparison defaults",
        "model_id": "growth",
        "parameters": {
            "T0": 1.0,
            "alpha": 0.3,
            "gamma": 0.05,
            "r": 0.5,
            "K": 10.0,
            "t_max": 8.0,
        },
        "notes": "Compare exponential, super-exponential (finite t*), and logistic.",
    },
    {
        "title": "Reviewer uncertainty at p=0.7",
        "model_id": "entropy",
        "parameters": {"p": 0.7},
        "notes": "Binary Shannon entropy for 'is this AI output correct?'",
    },
]


class ScenarioService:
    """Validate model ids and orchestrate scenario CRUD."""

    def __init__(self, db: Session) -> None:
        self.repo = ScenarioRepository(db)
        self.sim = SimulationService()

    def _ensure_known_model(self, model_id: str) -> None:
        try:
            get_model(model_id)
        except KeyError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unknown model_id: {model_id}",
            ) from exc

    def create(self, data: ScenarioCreate) -> Scenario:
        self._ensure_known_model(data.model_id)
        return self.repo.create(data)

    def get(self, scenario_id: uuid.UUID) -> Scenario:
        row = self.repo.get(scenario_id)
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Scenario {scenario_id} not found",
            )
        return row

    def list(
        self,
        *,
        model_id: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[list[Scenario], int]:
        if model_id:
            self._ensure_known_model(model_id)
        return self.repo.list(model_id=model_id, skip=skip, limit=limit)

    def update(self, scenario_id: uuid.UUID, data: ScenarioUpdate) -> Scenario:
        row = self.get(scenario_id)
        if data.model_id is not None:
            self._ensure_known_model(data.model_id)
        return self.repo.update(row, data)

    def delete(self, scenario_id: uuid.UUID) -> None:
        row = self.get(scenario_id)
        if row.is_seed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Seed scenarios from the paper cannot be deleted.",
            )
        self.repo.delete(row)

    def seed_paper_examples(self) -> int:
        """Insert paper presets if no seed rows exist. Returns number inserted."""
        if self.repo.count_seeds() > 0:
            return 0
        created = 0
        for item in PAPER_SEED_SCENARIOS:
            self.repo.create(ScenarioCreate(**item), is_seed=True)
            created += 1
        return created
