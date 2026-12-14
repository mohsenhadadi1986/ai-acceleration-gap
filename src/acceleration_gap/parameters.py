"""Parameter registry — thin facade over content/ YAML (SSOT)."""

from __future__ import annotations

from typing import Any

from .content import defaults_for, lesson_by_id, load_lessons, registry_payload

# Backward-compatible name used across the codebase
MODEL_REGISTRY: list[dict[str, Any]] = []  # populated lazily


def _ensure_registry() -> list[dict[str, Any]]:
    global MODEL_REGISTRY
    if not MODEL_REGISTRY:
        MODEL_REGISTRY = registry_payload()["models"]
    return MODEL_REGISTRY


def get_model(model_id: str) -> dict[str, Any]:
    for model in _ensure_registry():
        if model["id"] == model_id:
            return model
    # Legacy aliases from v0.1
    aliases = {
        "acceleration_gap": "acceleration_gap_analogy",
        "dev_bottleneck": "team_bottleneck",
        "nonlinear_stress": "erosion_tipping",
        "capacity_ai": "adoption_overload",
        "stress": "erosion_tipping",
        "growth": "acceleration_gap_analogy",
        "adoption": "adoption_overload",
    }
    if model_id in aliases:
        return get_model(aliases[model_id])
    raise KeyError(f"Unknown model id: {model_id}")


def refresh_registry() -> dict[str, Any]:
    """Clear caches after content edits (tests / notebooks)."""
    from . import content

    content.load_site_meta.cache_clear()
    content.load_lessons.cache_clear()
    global MODEL_REGISTRY
    MODEL_REGISTRY = []
    return registry_payload()


__all__ = [
    "MODEL_REGISTRY",
    "defaults_for",
    "get_model",
    "lesson_by_id",
    "load_lessons",
    "refresh_registry",
    "registry_payload",
]
