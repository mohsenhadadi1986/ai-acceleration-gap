"""CRUD persistence for Scenario rows."""

from __future__ import annotations

import uuid

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.scenario import Scenario
from app.schemas.scenario import ScenarioCreate, ScenarioUpdate


class ScenarioRepository:
    """Data-access layer — no business rules beyond persistence."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, data: ScenarioCreate, *, is_seed: bool = False) -> Scenario:
        row = Scenario(
            title=data.title.strip(),
            model_id=data.model_id,
            parameters=data.parameters,
            notes=data.notes,
            is_seed=is_seed,
        )
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def get(self, scenario_id: uuid.UUID) -> Scenario | None:
        return self.db.get(Scenario, scenario_id)

    def list(
        self,
        *,
        model_id: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[list[Scenario], int]:
        stmt: Select[tuple[Scenario]] = select(Scenario).order_by(Scenario.created_at.desc())
        count_stmt = select(func.count()).select_from(Scenario)
        if model_id:
            stmt = stmt.where(Scenario.model_id == model_id)
            count_stmt = count_stmt.where(Scenario.model_id == model_id)
        total = int(self.db.scalar(count_stmt) or 0)
        rows = list(self.db.scalars(stmt.offset(skip).limit(limit)).all())
        return rows, total

    def update(self, row: Scenario, data: ScenarioUpdate) -> Scenario:
        payload = data.model_dump(exclude_unset=True)
        if "title" in payload and payload["title"] is not None:
            payload["title"] = payload["title"].strip()
        for key, value in payload.items():
            setattr(row, key, value)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def delete(self, row: Scenario) -> None:
        self.db.delete(row)
        self.db.commit()

    def count_seeds(self) -> int:
        stmt = select(func.count()).select_from(Scenario).where(Scenario.is_seed.is_(True))
        return int(self.db.scalar(stmt) or 0)
