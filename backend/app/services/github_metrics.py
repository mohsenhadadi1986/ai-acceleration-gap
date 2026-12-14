"""Fetch public GitHub PR opened/merged counts as G/V proxies."""

from __future__ import annotations

import logging
import os
import statistics
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

from acceleration_gap.adoption_estimate import estimate_from_weekly_series

logger = logging.getLogger(__name__)

_CACHE: dict[str, tuple[float, dict[str, Any]]] = {}
_CACHE_TTL_SEC = 300.0
ROOT = Path(__file__).resolve().parents[3]
SNAPSHOT_DIR = ROOT / "data" / "examples"


class GitHubMetricsError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


def _headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "acceleration-gap-educational-app",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _week_key(dt: datetime) -> str:
    iso = dt.astimezone(timezone.utc).isocalendar()
    return f"{iso.year}-W{iso.week:02d}"


def _derive_series(
    weeks: list[str],
    opened: dict[str, int],
    merged: dict[str, int],
    *,
    open_backlog: dict[str, float] | None = None,
    merge_hours: dict[str, list[float]] | None = None,
    reopened: dict[str, float] | None = None,
    adoption: dict[str, float] | None = None,
    source: str = "github",
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    G = [float(opened.get(w, 0)) for w in weeks]
    V = [float(merged.get(w, 0)) for w in weeks]

    if open_backlog is not None:
        W = [float(open_backlog.get(w, 0.0)) for w in weeks]
        backlog_def = (
            "W is open PRs awaiting review/merge at week end (preferred backlog)."
        )
    else:
        W = []
        backlog = 0.0
        for g, v in zip(G, V):
            backlog += g - v
            W.append(backlog)
        backlog_def = (
            "W approximated as cumulative (opened − merged). Prefer an explicit "
            "open_backlog column when available — cumulative gap drifts if history "
            "is truncated."
        )

    R_dev = [(g / v) if v > 0 else None for g, v in zip(G, V)]

    median_merge_hours: list[float | None] = []
    if merge_hours is not None:
        for w in weeks:
            vals = merge_hours.get(w) or []
            median_merge_hours.append(
                float(statistics.median(vals)) if vals else None
            )
    else:
        median_merge_hours = [None] * len(weeks)

    reopen_series = (
        [float(reopened.get(w, 0.0)) for w in weeks] if reopened else None
    )
    adoption_series = (
        [float(adoption.get(w)) for w in weeks]
        if adoption and all(w in adoption for w in weeks)
        else None
    )

    estimate = None
    try:
        est_kwargs: dict[str, Any] = {}
        if adoption_series is not None:
            mid = len(weeks) // 2
            est_kwargs["A_before"] = sum(adoption_series[:mid]) / max(mid, 1)
            est_kwargs["A_after"] = sum(adoption_series[mid:]) / max(len(weeks) - mid, 1)
        else:
            est_kwargs["A_before"] = 0.2
            est_kwargs["A_after"] = 0.7
        if reopen_series is not None:
            est_kwargs["reopened"] = reopen_series
        estimate = estimate_from_weekly_series(G, V, **est_kwargs)
    except ValueError as exc:
        estimate = {"error": str(exc)}

    result: dict[str, Any] = {
        "weeks": weeks,
        "G": G,
        "V": V,
        "W": W,
        "R_dev": R_dev,
        "median_merge_hours": median_merge_hours,
        "source": source,
        "backlog_definition": backlog_def,
        "measurement_caveats": [
            "PRs merged/week is throughput, not review capacity: long-run merges "
            "cannot exceed opens, so V ≤ G on average even when reviewers are idle.",
            "Prefer W = count of open PRs awaiting review; cumulative (G−V) is a proxy.",
            "Median hours from open→merge is a capacity-strain proxy (latency), not a "
            "direct measure of reviewer headcount.",
            "No causal claims about AI — confounders (staffing, release cadence) remain.",
        ],
        "g_etaQ_estimate": estimate,
        "disclaimer": (
            "Opened≈G and merged≈V are coarse proxies for generation/validation. "
            "Merged throughput ≠ unused review capacity. Not a full DORA instrumentation."
        ),
    }
    if reopen_series is not None:
        result["reopened"] = reopen_series
    if adoption_series is not None:
        result["adoption"] = adoption_series
    if extra:
        result.update(extra)
    return result


def fetch_pr_metrics(
    owner: str,
    repo: str,
    *,
    max_pages: int = 8,
    per_page: int = 100,
) -> dict[str, Any]:
    """Return weekly opened/merged PR counts and derived G, V, W, R_dev, latency."""
    key = f"{owner}/{repo}"
    now = time.time()
    cached = _CACHE.get(key)
    if cached and now - cached[0] < _CACHE_TTL_SEC:
        return cached[1]

    opened: dict[str, int] = defaultdict(int)
    merged: dict[str, int] = defaultdict(int)
    merge_hours: dict[str, list[float]] = defaultdict(list)
    still_open_by_create_week: dict[str, int] = defaultdict(int)
    url = f"https://api.github.com/repos/{owner}/{repo}/pulls"
    params: dict[str, Any] = {
        "state": "all",
        "per_page": per_page,
        "sort": "updated",
        "direction": "desc",
    }

    with httpx.Client(timeout=30.0, headers=_headers()) as client:
        for page in range(1, max_pages + 1):
            params["page"] = page
            resp = client.get(url, params=params)
            if resp.status_code == 403 and "rate limit" in resp.text.lower():
                raise GitHubMetricsError(
                    "GitHub API rate limit hit. Set GITHUB_TOKEN for higher limits.",
                    status_code=429,
                )
            if resp.status_code == 404:
                raise GitHubMetricsError(f"Repository {key} not found or private.", 404)
            if resp.status_code >= 400:
                raise GitHubMetricsError(
                    f"GitHub API error {resp.status_code}: {resp.text[:200]}",
                    status_code=resp.status_code,
                )
            batch = resp.json()
            if not batch:
                break
            for pr in batch:
                created = datetime.fromisoformat(pr["created_at"].replace("Z", "+00:00"))
                opened[_week_key(created)] += 1
                if pr.get("merged_at"):
                    merged_at = datetime.fromisoformat(
                        pr["merged_at"].replace("Z", "+00:00")
                    )
                    mw = _week_key(merged_at)
                    merged[mw] += 1
                    merge_hours[mw].append(
                        (merged_at - created).total_seconds() / 3600.0
                    )
                elif pr.get("state") == "open":
                    still_open_by_create_week[_week_key(created)] += 1
            if len(batch) < per_page:
                break
            time.sleep(0.05)

    weeks = sorted(set(opened) | set(merged))
    # Prefer open-PR counts when we saw open items; else cumulative proxy.
    open_backlog = None
    if still_open_by_create_week:
        # Running open estimate: cumulative opened − merged (same as W proxy) —
        # true point-in-time open counts need a full history snapshot.
        open_backlog = None

    result = _derive_series(
        weeks,
        opened,
        merged,
        merge_hours=merge_hours,
        source="github",
        extra={
            "owner": owner,
            "repo": repo,
            "cached": False,
            "latency_note": (
                "median_merge_hours ≈ time from PR open to merge (capacity-strain proxy). "
                "Time-to-first-review needs review events and is not fetched by default."
            ),
        },
    )
    _CACHE[key] = (now, {**result, "cached": True})
    return result


def metrics_from_csv_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Build series from CSV-like rows with week, opened, merged (+ optional cols)."""
    weeks: list[str] = []
    opened: dict[str, int] = {}
    merged: dict[str, int] = {}
    open_backlog: dict[str, float] = {}
    merge_hours: dict[str, list[float]] = {}
    reopened: dict[str, float] = {}
    adoption: dict[str, float] = {}
    has_open = False
    has_latency = False
    has_reopen = False
    has_adoption = False

    for row in rows:
        w = str(row["week"])
        weeks.append(w)
        opened[w] = int(float(row["opened"]))
        merged[w] = int(float(row["merged"]))
        if row.get("open_backlog") not in (None, ""):
            open_backlog[w] = float(row["open_backlog"])
            has_open = True
        if row.get("median_merge_hours") not in (None, ""):
            merge_hours[w] = [float(row["median_merge_hours"])]
            has_latency = True
        if row.get("reopened") not in (None, ""):
            reopened[w] = float(row["reopened"])
            has_reopen = True
        if row.get("adoption") not in (None, ""):
            adoption[w] = float(row["adoption"])
            has_adoption = True

    return _derive_series(
        weeks,
        opened,
        merged,
        open_backlog=open_backlog if has_open else None,
        merge_hours=merge_hours if has_latency else None,
        reopened=reopened if has_reopen else None,
        adoption=adoption if has_adoption else None,
        source="csv",
        extra={
            "optional_columns_used": {
                "open_backlog": has_open,
                "median_merge_hours": has_latency,
                "reopened": has_reopen,
                "adoption": has_adoption,
            },
        },
    )


def load_example_snapshot(name: str = "fastapi_fastapi_weekly.csv") -> dict[str, Any]:
    """Load a committed offline CSV snapshot for reproducible demos."""
    import csv

    path = SNAPSHOT_DIR / name
    if not path.exists():
        raise GitHubMetricsError(f"Snapshot not found: {path}", 404)
    with path.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    result = metrics_from_csv_rows(rows)
    meta_path = SNAPSHOT_DIR / "README.md"
    result["snapshot"] = {
        "file": str(path.relative_to(ROOT)),
        "readme": str(meta_path.relative_to(ROOT)) if meta_path.exists() else None,
    }
    result["source"] = "committed_snapshot"
    return result
