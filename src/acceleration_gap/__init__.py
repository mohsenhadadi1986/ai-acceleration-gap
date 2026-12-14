"""Educational models for the Civilizational Acceleration Gap Hypothesis."""

from .content import registry_payload
from .erosion import critical_stress, erosion_trajectory
from .parameters import defaults_for, get_model
from .services import run_model
from .smooth_tipping import fold_bifurcation_curve, softplus
from .team_flow import (
    adoption_derivative_sign,
    backlog_trajectory,
    overload_worsens_with_adoption,
)

__all__ = [
    "adoption_derivative_sign",
    "backlog_trajectory",
    "critical_stress",
    "defaults_for",
    "erosion_trajectory",
    "fold_bifurcation_curve",
    "get_model",
    "overload_worsens_with_adoption",
    "registry_payload",
    "run_model",
    "softplus",
]

__version__ = "0.2.0"
