"""GitHub / CSV team-metrics endpoints for the 'Test it on your team' lesson."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from pydantic import BaseModel, Field

from app.services.github_metrics import (
    GitHubMetricsError,
    fetch_pr_metrics,
    metrics_from_csv_rows,
)

router = APIRouter(prefix="/github", tags=["github"])


class CsvMetricsBody(BaseModel):
    rows: list[dict[str, Any]] = Field(
        ...,
        examples=[[{"week": "2025-W01", "opened": 12, "merged": 9}]],
    )


@router.get(
    "/pr-metrics",
    summary="Weekly PR opened/merged counts for a public repository",
)
def pr_metrics(
    owner: str = Query(..., min_length=1, examples=["fastapi"]),
    repo: str = Query(..., min_length=1, examples=["fastapi"]),
    max_pages: int = Query(default=5, ge=1, le=20),
) -> dict[str, Any]:
    try:
        return fetch_pr_metrics(owner, repo, max_pages=max_pages)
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


@router.post(
    "/csv-file",
    summary="Upload a CSV file with week,opened,merged columns",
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
        normalized.append(
            {
                "week": lower["week"],
                "opened": float(lower["opened"]),
                "merged": float(lower["merged"]),
            }
        )
    return metrics_from_csv_rows(normalized)
