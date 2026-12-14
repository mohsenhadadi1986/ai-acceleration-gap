"""Shared FastAPI dependencies."""

from __future__ import annotations

from collections.abc import Generator

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.scenario import ScenarioService
from app.services.simulation import SimulationService


def get_simulation_service() -> SimulationService:
    return SimulationService()


def get_scenario_service(db: Session) -> ScenarioService:
    return ScenarioService(db)


# Re-export get_db for routers
__all__ = ["get_db", "get_scenario_service", "get_simulation_service"]
