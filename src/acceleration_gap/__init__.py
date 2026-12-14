"""Educational models for the Civilizational Acceleration Gap Hypothesis.

All models are conceptual teaching tools, not empirical forecasts.
Every public function documents symbols in plain language.
"""

from .adoption import adoption_equilibrium, adoption_trajectory
from .capacity import capacity_with_ai, ratio_with_ai_capacity
from .crossing import crossing_time, exponential_capacity, exponential_tech, ratio
from .dev_bottleneck import accumulated_backlog, developer_ratio
from .entropy import binary_entropy, shannon_entropy
from .growth import (
    exponential_growth,
    logistic_growth,
    super_exponential_blowup_time,
    super_exponential_growth,
)
from .nonlinear_stress import (
    bifurcation_curve,
    critical_R,
    critical_slowing_down,
    nonlinear_stress_equilibrium,
    nonlinear_stress_trajectory,
)
from .parameters import MODEL_REGISTRY, defaults_for, registry_payload
from .services import run_model
from .stress import stress_equilibrium, stress_trajectory

__all__ = [
    "MODEL_REGISTRY",
    "adoption_equilibrium",
    "adoption_trajectory",
    "bifurcation_curve",
    "binary_entropy",
    "capacity_with_ai",
    "critical_R",
    "critical_slowing_down",
    "crossing_time",
    "defaults_for",
    "accumulated_backlog",
    "developer_ratio",
    "exponential_capacity",
    "exponential_growth",
    "exponential_tech",
    "logistic_growth",
    "nonlinear_stress_equilibrium",
    "nonlinear_stress_trajectory",
    "ratio",
    "ratio_with_ai_capacity",
    "registry_payload",
    "run_model",
    "shannon_entropy",
    "stress_equilibrium",
    "stress_trajectory",
    "super_exponential_blowup_time",
    "super_exponential_growth",
]

__version__ = "0.1.0"
