"""GitHub / CSV team-metrics endpoints for the 'Test it on your team' lesson."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, File, HTTPException, Query, Request, UploadFile, status
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.core.rate_limit import github_fetch_limiter
from app.services.github_metrics import (
    GitHubMetricsError,
    fetch_pr_metrics,
    load_example_snapshot,
    metrics_from_csv_rows,
)

router = APIRouter(prefix="/github", tags=["github"])


class CsvMetricsBody(BaseModel):
    rows: list[dict[str, Any]] = Field(
        ...,
        examples=[
            [
                {
                    "week": "2025-W01",
                    "opened": 12,
                    "merged": 9,
                    "open_backlog": 20,
                    "median_merge_hours": 18.5,
                }
            ]
        ],
    )


def _client_key(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client:
        return request.client.host
    return "unknown"


@router.get(
    "/pr-metrics",
    summary="Weekly PR opened/merged counts for a public repository",
)
def pr_metrics(
    request: Request,
    owner: str = Query(..., min_length=1, examples=["fastapi"]),
    repo: str = Query(..., min_length=1, examples=["fastapi"]),
    max_pages: int = Query(default=5, ge=1, le=20),
) -> dict[str, Any]:
    settings = get_settings()
    if not settings.github_live_fetch_allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                "Live GitHub fetch is disabled on this deployment. "
                "Use the committed fastapi snapshot or upload a CSV."
            ),
        )
    # In production, prefer a configured token (anonymous GitHub limits are tiny).
    if settings.environment == "production" and not settings.github_token.strip():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Live GitHub fetch needs GITHUB_TOKEN in production. "
                "Use Load fastapi/fastapi snapshot or CSV upload instead."
            ),
        )
    github_fetch_limiter.limit = settings.github_rate_limit_per_minute
    if not github_fetch_limiter.allow(_client_key(request)):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many live GitHub fetches — try again in a minute, or use the CSV snapshot.",
        )
    try:
        return fetch_pr_metrics(owner, repo, max_pages=max_pages)
    except GitHubMetricsError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@router.get(
    "/example-snapshot",
    summary="Load committed fastapi/fastapi weekly CSV snapshot (offline)",
)
def example_snapshot() -> dict[str, Any]:
    try:
        return load_example_snapshot()
    except GitHubMetricsError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@router.post(
    "/csv-metrics",
    summary="Compute G/V/W from uploaded week,opened,merged rows",
)
def csv_metrics(body: CsvMetricsBody) -> dict[str, Any]:
    if not body.rows:
        raise HTTPException(status_code=400, detail="rows must not be empty")
    for row in body.rows:
        if not {"week", "opened", "merged"} <= set(row):
            raise HTTPException(
                status_code=400,
                detail="Each row needs week, opened, merged",
            )
    return metrics_from_csv_rows(body.rows)


def _optional_float(row: dict[str, str], key: str) -> float | None:
    raw = row.get(key)
    if raw is None or str(raw).strip() == "":
        return None
    return float(raw)


@router.post(
    "/csv-file",
    summary="Upload a CSV file with week,opened,merged (+ optional) columns",
)
async def csv_file(file: UploadFile = File(...)) -> dict[str, Any]:
    import csv
    import io

    raw = (await file.read()).decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(raw))
    rows = list(reader)
    if not rows:
        raise HTTPException(status_code=400, detail="CSV is empty")
    normalized = []
    for row in rows:
        lower = {k.strip().lower(): v for k, v in row.items() if k}
        if not {"week", "opened", "merged"} <= set(lower):
            raise HTTPException(
                status_code=400,
                detail="CSV must include week,opened,merged headers",
            )
        item: dict[str, Any] = {
            "week": lower["week"],
            "opened": float(lower["opened"]),
            "merged": float(lower["merged"]),
        }
        for opt in ("open_backlog", "median_merge_hours", "reopened", "adoption"):
            val = _optional_float(lower, opt)
            if val is not None:
                item[opt] = val
        normalized.append(item)
    return metrics_from_csv_rows(normalized)
