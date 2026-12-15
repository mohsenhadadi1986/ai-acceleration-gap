"""Aggregate API v1 routers."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.endpoints import config, github, health, models, scenarios

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(config.router)
api_router.include_router(models.router)
api_router.include_router(scenarios.router)
api_router.include_router(github.router)

# Friendly alias matching the parameter registry's endpoint paths
# e.g. GET /api/v1/parameters → same as /api/v1/models
api_router.add_api_route(
    "/parameters",
    models.list_models,
    methods=["GET"],
    tags=["models"],
    summary="Alias: full parameter registry for the frontend",
)
