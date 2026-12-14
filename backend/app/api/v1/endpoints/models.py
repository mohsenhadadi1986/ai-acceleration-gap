"""Educational model metadata and simulation endpoints.

Math lives in ``acceleration_gap``; this module only exposes HTTP.
Also mounts legacy aliases under ``/api/models/...`` via the main app
for simpler frontend paths when desired.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_simulation_service
from app.schemas.simulation import SimulationRequest, SimulationResponse
from app.services.simulation import SimulationService

router = APIRouter(prefix="/models", tags=["models"])


@router.get(
    "",
    summary="List educational models (parameter registry)",
    response_description="Registry consumed by the frontend ParameterPanel",
)
def list_models(
    service: SimulationService = Depends(get_simulation_service),
) -> dict[str, Any]:
    return service.list_models()


@router.get(
    "/{model_id}",
    summary="Get one model's metadata and parameter specs",
)
def get_model(
    model_id: str,
    service: SimulationService = Depends(get_simulation_service),
) -> dict[str, Any]:
    try:
        return service.get_model_meta(model_id)
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown model: {model_id}",
        ) from exc


@router.post(
    "/{model_id}/simulate",
    response_model=SimulationResponse,
    summary="Run a model with optional parameter overrides",
)
def simulate(
    model_id: str,
    body: SimulationRequest | None = None,
    service: SimulationService = Depends(get_simulation_service),
) -> SimulationResponse:
    params = body.parameters if body else {}
    try:
        result = service.run(model_id, params)
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown model: {model_id}",
        ) from exc
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    return SimulationResponse(model_id=model_id, result=result)


# Convenience GET with query-style defaults (useful for quick exploration)
@router.get(
    "/{model_id}/simulate",
    response_model=SimulationResponse,
    summary="Run a model with registry defaults",
)
def simulate_defaults(
    model_id: str,
    service: SimulationService = Depends(get_simulation_service),
) -> SimulationResponse:
    try:
        result = service.run(model_id, {})
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown model: {model_id}",
        ) from exc
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    return SimulationResponse(model_id=model_id, result=result)
