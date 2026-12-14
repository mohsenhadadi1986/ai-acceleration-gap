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
    return lessons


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
