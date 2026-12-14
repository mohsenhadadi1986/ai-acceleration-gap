"""FastAPI application entrypoint."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.db.session import SessionLocal
from app.services.scenario import ScenarioService

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Startup: seed paper example scenarios. Shutdown: nothing special."""
    setup_logging()
    settings = get_settings()
    logger.info(
        "Starting %s v%s (%s)",
        settings.app_name,
        settings.app_version,
        settings.environment,
    )
    db = SessionLocal()
    try:
        created = ScenarioService(db).seed_paper_examples()
        if created:
            logger.info("Seeded %d paper example scenarios", created)
        else:
            logger.info("Paper seed scenarios already present")
    except Exception:
        logger.exception("Failed to seed scenarios (DB may not be migrated yet)")
    finally:
        db.close()
    yield
    logger.info("Shutting down API")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Educational API for the Civilizational Acceleration Gap Hypothesis. "
            "Models are conceptual teaching tools, not empirical forecasts. "
            "Simulation math lives in the shared `acceleration_gap` package."
        ),
        lifespan=lifespan,
        root_path=settings.root_path or "",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        _request: Request, exc: Exception
    ) -> JSONResponse:
        logger.exception("Unhandled error: %s", exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

    app.include_router(api_router, prefix=settings.api_v1_prefix)

    # Short aliases used by the frontend when nginx strips / proxies /api
    app.include_router(api_router, prefix="/api")

    @app.get("/", tags=["health"], include_in_schema=False)
    def root() -> dict[str, str]:
        return {
            "message": settings.app_name,
            "docs": "/docs",
            "health": f"{settings.api_v1_prefix}/health",
        }

    return app


app = create_app()
