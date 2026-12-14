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

PAPER_SEED_SCENARIOS: list[dict[str, Any]] = [
    {
        "title": "Team bottleneck: G ahead of V",
        "model_id": "team_bottleneck",
        "parameters": {"G": 1.4, "V": 1.0, "W0": 0.0, "t_max": 12.0},
        "notes": "Backlog W grows when generation exceeds validation.",
    },
    {
        "title": "Headline: g > ηQ (AI worsens overload)",
        "model_id": "adoption_overload",
        "parameters": {
            "G0": 1.0,
            "V0": 1.0,
            "g": 0.8,
            "eta": 0.5,
            "Q": 0.6,
            "A": 0.5,
        },
        "notes": "ηQ=0.3; g=0.8 > 0.3 ⇒ d(R_dev)/dA > 0.",
    },
    {
        "title": "Safe side: g < ηQ",
        "model_id": "adoption_overload",
        "parameters": {
            "G0": 1.0,
            "V0": 1.0,
            "g": 0.2,
            "eta": 0.5,
            "Q": 0.6,
            "A": 0.5,
        },
        "notes": "Generation boost below quality-weighted verification boost.",
    },
    {
        "title": "Erosion: start below B_c (recover)",
        "model_id": "erosion_tipping",
        "parameters": {
            "R_dev0": 0.85,
            "B0": 1.0,
            "a": 1.0,
            "b": 0.35,
            "kappa": 0.55,
            "t_max": 30.0,
        },
        "notes": "R_dev0=G/V₀. Choose B0 just below analytic B_c and watch recovery.",
    },
    {
        "title": "Erosion: start above B_c (runaway)",
        "model_id": "erosion_tipping",
        "parameters": {
            "R_dev0": 0.85,
            "B0": 3.5,
            "a": 1.0,
            "b": 0.35,
            "kappa": 0.55,
            "t_max": 30.0,
        },
        "notes": "Same R_dev0 with B0 > B_c → runaway stress.",
    },
    {
        "title": "Smooth EWS near the fold",
        "model_id": "smooth_ews",
        "parameters": {
            "R_dev0": 0.92,
            "eps": 0.15,
            "sigma": 0.08,
            "a": 1.0,
            "b": 0.45,
            "kappa": 0.55,
            "t_max": 80.0,
        },
        "notes": "Control is R_dev0; watch variance and lag-1 autocorrelation.",
    },
    {
        "title": "Analogy only: t_c ≈ 3.47 yr",
        "model_id": "acceleration_gap_analogy",
        "parameters": {"T0": 1.0, "C0": 2.0, "alpha": 0.3, "beta": 0.1, "t_max": 10.0},
        "notes": "Illustrative civilizational analogy — not a forecast.",
    },
]


class ScenarioService:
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
        """Replace legacy seeds if present; insert current paper presets once."""
        if self.repo.count_seeds() > 0:
            items, _ = self.repo.list(limit=500)
            seed_rows = [r for r in items if r.is_seed]
            # Round 3 markers: R_dev0 on erosion + adoption_overload present
            modern = any(
                r.model_id == "erosion_tipping"
                and isinstance(r.parameters, dict)
                and "R_dev0" in r.parameters
                for r in seed_rows
            ) and any(r.model_id == "adoption_overload" for r in seed_rows)
            if modern:
                return 0
            for row in seed_rows:
                self.repo.delete(row)
        created = 0
        for item in PAPER_SEED_SCENARIOS:
            self.repo.create(ScenarioCreate(**item), is_seed=True)
            created += 1
        return created
