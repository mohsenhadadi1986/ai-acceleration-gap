"""Load educational lesson content from content/ (SSOT for app + paper)."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONTENT_DIR = ROOT / "content"
LESSONS_DIR = CONTENT_DIR / "lessons"
META_PATH = CONTENT_DIR / "meta" / "site.yaml"

# Headline symbols shown on the home page before any lesson (must be explained there).
HEADLINE_SYMBOLS: list[dict[str, str]] = [
    {
        "symbol": "G",
        "name": "Generation rate",
        "plain": "How much new work is produced per unit time (e.g. PRs opened per week).",
    },
    {
        "symbol": "V",
        "name": "Validation rate",
        "plain": "How much work is reviewed and accepted per unit time (e.g. PRs merged per week).",
    },
    {
        "symbol": "A",
        "name": "Effective adoption",
        "plain": "Share of appropriate work where AI is used effectively (0–1).",
    },
    {
        "symbol": "g",
        "name": "Generation boost",
        "plain": "How strongly adoption multiplies generation — the “AI speeds writing” factor.",
    },
    {
        "symbol": "η",
        "name": "Validation boost",
        "plain": "How strongly adoption multiplies validation capacity — the “AI speeds review” factor.",
    },
    {
        "symbol": "Q",
        "name": "Quality / safety",
        "plain": "How reliable AI-assisted work is (0 = untrustworthy, 1 = consistently solid).",
    },
]


def _normalize_symbol(raw: str | None) -> str:
    """Canonical key for first-appearance tracking across lessons."""
    if not raw:
        return ""
    return (
        str(raw)
        .strip()
        .replace("\\mathrm{dev}", "dev")
        .replace("_\\mathrm{dev}", "_dev")
        .replace("{", "")
        .replace("}", "")
        .replace("\\", "")
    )


def _annotate_first_appearance(lessons: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Mark symbols/parameters the audience has not seen in an earlier lesson.

    Home-page headline symbols are explained separately and do not consume
    first-appearance slots — the first curriculum lesson still gives the
    full operational definitions (e.g. G and V on team_bottleneck).
    """
    seen: set[str] = set()
    annotated: list[dict[str, Any]] = []
    for lesson in lessons:
        lesson = dict(lesson)
        introduced_here: set[str] = set()
        symbols_out: list[dict[str, Any]] = []
        for entry in lesson.get("symbols") or []:
            key = _normalize_symbol(entry.get("symbol"))
            item = dict(entry)
            is_first = bool(key) and key not in seen
            item["first_appearance"] = is_first
            if key and is_first:
                introduced_here.add(key)
                seen.add(key)
            elif key:
                seen.add(key)
            symbols_out.append(item)
        lesson["symbols"] = symbols_out

        params_out: list[dict[str, Any]] = []
        for param in lesson.get("parameters") or []:
            item = dict(param)
            key = _normalize_symbol(param.get("symbol") or param.get("key"))
            if not key:
                item["first_appearance"] = False
            elif key not in seen:
                item["first_appearance"] = True
                introduced_here.add(key)
                seen.add(key)
            else:
                # Same lesson as the symbols[] intro still counts as first view.
                item["first_appearance"] = key in introduced_here
            params_out.append(item)
        lesson["parameters"] = params_out
        annotated.append(lesson)
    return annotated


@lru_cache
def load_site_meta() -> dict[str, Any]:
    with META_PATH.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


@lru_cache
def load_lessons() -> list[dict[str, Any]]:
    meta = load_site_meta()
    order: list[str] = list(meta.get("lesson_order", []))
    by_id: dict[str, dict[str, Any]] = {}
    for path in LESSONS_DIR.glob("*.yaml"):
        with path.open(encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        by_id[data["id"]] = data
    lessons: list[dict[str, Any]] = []
    for lesson_id in order:
        if lesson_id not in by_id:
            raise KeyError(f"Lesson '{lesson_id}' listed in site.yaml but missing YAML")
        lessons.append(by_id[lesson_id])
    # Append any files not listed
    for lesson_id, data in by_id.items():
        if lesson_id not in order:
            lessons.append(data)
    return _annotate_first_appearance(lessons)


def lesson_by_id(lesson_id: str) -> dict[str, Any]:
    for lesson in load_lessons():
        if lesson["id"] == lesson_id:
            return lesson
    raise KeyError(lesson_id)


def registry_payload() -> dict[str, Any]:
    """API/frontend registry built from content YAML."""
    meta = load_site_meta()
    models = []
    for lesson in load_lessons():
        models.append(
            {
                "id": lesson["id"],
                "title": lesson["title"],
                "section": lesson["section"],
                "intuition": lesson["intuition"].strip(),
                "equation": lesson["equation"],
                "notice": lesson.get("notice", []),
                "symbols": lesson.get("symbols") or [],
                "parameters": lesson.get("parameters") or [],
                "endpoint": lesson.get("endpoint", f"/api/v1/models/{lesson['id']}/simulate"),
                "chart": lesson.get("chart", lesson["id"]),
                "special": lesson.get("special"),
                "what_this_adds": lesson.get("what_this_adds", "").strip(),
            }
        )
    return {
        "version": "0.2.0",
        "title": meta.get("title"),
        "subtitle": meta.get("subtitle"),
        "disclaimer": meta.get("disclaimer", "").strip(),
        "verified_data": meta.get("verified_data", {}),
        "headline_symbols": [
            {**s, "first_appearance": True} for s in HEADLINE_SYMBOLS
        ],
        "models": models,
    }


def latex_intuition_blocks() -> str:
    """Emit LaTeX tcolorbox blocks from lesson YAML (for paper SSOT)."""
    chunks: list[str] = []
    for lesson in load_lessons():
        title = lesson["title"].replace("&", "\\&")
        body = lesson["intuition"].strip().replace("&", "\\&")
        chunks.append(
            "\\begin{tcolorbox}[intuition,title={"
            + title
            + "}]\n"
            + body
            + "\n\\end{tcolorbox}\n"
        )
    return "\n".join(chunks)


def defaults_for(model_id: str) -> dict[str, float]:
    lesson = lesson_by_id(model_id)
    return {
        p["key"]: float(p["default"])
        for p in (lesson.get("parameters") or [])
        if "default" in p
    }
