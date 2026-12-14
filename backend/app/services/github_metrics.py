"""Fetch public GitHub PR opened/merged counts as G/V proxies."""

from __future__ import annotations

import logging
import os
import time
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

import httpx

logger = logging.getLogger(__name__)

_CACHE: dict[str, tuple[float, dict[str, Any]]] = {}
_CACHE_TTL_SEC = 300.0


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


def fetch_pr_metrics(
    owner: str,
    repo: str,
    *,
    max_pages: int = 5,
    per_page: int = 100,
) -> dict[str, Any]:
    """Return weekly opened/merged PR counts and derived G, V, W, R_dev."""
    key = f"{owner}/{repo}"
    now = time.time()
    cached = _CACHE.get(key)
    if cached and now - cached[0] < _CACHE_TTL_SEC:
        return cached[1]

    opened: dict[str, int] = defaultdict(int)
    merged: dict[str, int] = defaultdict(int)
    url = f"https://api.github.com/repos/{owner}/{repo}/pulls"
    params = {"state": "all", "per_page": per_page, "sort": "updated", "direction": "desc"}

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
                    merged[_week_key(merged_at)] += 1
            if len(batch) < per_page:
                break
            # Gentle pacing
            time.sleep(0.05)

    weeks = sorted(set(opened) | set(merged))
    G = [float(opened[w]) for w in weeks]
    V = [float(merged[w]) for w in weeks]
    W = []
    backlog = 0.0
    for g, v in zip(G, V):
        backlog += g - v
        W.append(backlog)
    R_dev = [(g / v) if v > 0 else None for g, v in zip(G, V)]

    result = {
        "owner": owner,
        "repo": repo,
        "weeks": weeks,
        "G": G,
        "V": V,
        "W": W,
        "R_dev": R_dev,
        "disclaimer": (
            "Opened≈G and merged≈V are coarse proxies for generation/validation. "
            "Not a full DORA instrumentation."
        ),
        "cached": False,
    }
    _CACHE[key] = (now, {**result, "cached": True})
    return result


def metrics_from_csv_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Build series from CSV-like rows with week, opened, merged."""
    weeks, G, V = [], [], []
    for row in rows:
        weeks.append(str(row["week"]))
        G.append(float(row["opened"]))
        V.append(float(row["merged"]))
    W = []
    backlog = 0.0
    for g, v in zip(G, V):
        backlog += g - v
        W.append(backlog)
    R_dev = [(g / v) if v > 0 else None for g, v in zip(G, V)]
    return {
        "weeks": weeks,
        "G": G,
        "V": V,
        "W": W,
        "R_dev": R_dev,
        "source": "csv",
        "disclaimer": "User-supplied weekly opened/merged counts.",
    }
