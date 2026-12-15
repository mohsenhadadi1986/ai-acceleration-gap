"""CRUD endpoints for saved educational scenarios."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.config import get_settings
from app.schemas.scenario import ScenarioCreate, ScenarioList, ScenarioRead, ScenarioUpdate
from app.services.scenario import ScenarioService

router = APIRouter(prefix="/scenarios", tags=["scenarios"])


def _service(db: Session = Depends(get_db)) -> ScenarioService:
    return ScenarioService(db)


def _require_writes() -> None:
    if not get_settings().scenario_writes_allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                "This deployment is read-only: paper presets can be loaded, "
                "but saving or deleting scenarios is disabled."
            ),
        )


@router.post(
    "",
    response_model=ScenarioRead,
    status_code=status.HTTP_201_CREATED,
    summary="Save a new scenario preset",
)
def create_scenario(
    body: ScenarioCreate,
    service: ScenarioService = Depends(_service),
) -> ScenarioRead:
    _require_writes()
    return service.create(body)


@router.get(
    "",
    response_model=ScenarioList,
    summary="List scenarios (optionally filter by model_id)",
)
def list_scenarios(
    model_id: str | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: ScenarioService = Depends(_service),
) -> ScenarioList:
    items, total = service.list(model_id=model_id, skip=skip, limit=limit)
    return ScenarioList(items=items, total=total)


@router.get(
    "/{scenario_id}",
    response_model=ScenarioRead,
    summary="Get one scenario by id",
)
def get_scenario(
    scenario_id: uuid.UUID,
    service: ScenarioService = Depends(_service),
) -> ScenarioRead:
    return service.get(scenario_id)


@router.patch(
    "/{scenario_id}",
    response_model=ScenarioRead,
    summary="Update a scenario",
)
def update_scenario(
    scenario_id: uuid.UUID,
    body: ScenarioUpdate,
    service: ScenarioService = Depends(_service),
) -> ScenarioRead:
    _require_writes()
    return service.update(scenario_id, body)


@router.delete(
    "/{scenario_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a non-seed scenario",
)
def delete_scenario(
    scenario_id: uuid.UUID,
    service: ScenarioService = Depends(_service),
) -> None:
    _require_writes()
    service.delete(scenario_id)
