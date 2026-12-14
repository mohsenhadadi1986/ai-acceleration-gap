"""Business logic for running educational simulations.

Delegates all math to the shared ``acceleration_gap`` package so the API,
figure scripts, and notebooks stay DRY.
"""

from __future__ import annotations

from typing import Any

from acceleration_gap.parameters import MODEL_REGISTRY, get_model, registry_payload
from acceleration_gap.services import run_model


class SimulationService:
    """Thin orchestration over the shared simulation package."""

    def list_models(self) -> dict[str, Any]:
        return registry_payload()

    def get_model_meta(self, model_id: str) -> dict[str, Any]:
        return dict(get_model(model_id))

    def known_model_ids(self) -> set[str]:
        return {m["id"] for m in MODEL_REGISTRY}

    def run(self, model_id: str, parameters: dict[str, float] | None = None) -> dict[str, Any]:
        """Merge overrides onto registry defaults and run the model."""
        # Validate model exists (KeyError → 404 at the router layer)
        get_model(model_id)
        cleaned: dict[str, float] = {}
        for key, value in (parameters or {}).items():
            cleaned[key] = float(value)
        return run_model(model_id, **cleaned)
