"""Public runtime configuration for the educational frontend."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter(tags=["config"])


@router.get(
    "/config",
    summary="Public client configuration (read-only flags, feature gates)",
)
def public_config() -> dict[str, Any]:
    settings = get_settings()
    writes = settings.scenario_writes_allowed
    return {
        "environment": settings.environment,
        "read_only": not writes,
        "allow_scenario_writes": writes,
        "allow_github_live_fetch": settings.github_live_fetch_allowed,
        "github_token_configured": bool(settings.github_token.strip()),
        "root_path": settings.root_path or "",
        "paper_pdf_path": "paper/When_AI_Generates_Faster_Than_We_Can_Verify.pdf",
    }
