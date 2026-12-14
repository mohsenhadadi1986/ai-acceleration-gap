"""Conceptual models for the Civilizational Acceleration Gap Hypothesis.

These models are illustrative and are **not** calibrated forecasts of civilizational
outcomes. See the accompanying paper and methodological note.
"""

from .acceleration import (
    acceleration_ratio,
    crossing_time,
    capacity_over_time,
    technology_over_time,
)
from .adoption import adoption_equilibrium, adoption_trajectory
from .capacity_ai import capacity_with_ai, ratio_with_ai
from .dev_bottleneck import backlog_trajectory, developer_ratio
from .entropy import shannon_entropy
from .growth import (
    exponential_growth,
    logistic_growth,
    logistic_ode,
    super_exponential_blowup_time,
    super_exponential_growth,
    super_exponential_ode,
)
from .nonlinear_stress import (
    critical_slowing_down,
    nonlinear_stress_bifurcation,
    nonlinear_stress_ode,
    recovery_rate,
)
from .stress import stress_equilibrium, stress_ode, stress_trajectory

__all__ = [
    "acceleration_ratio",
    "crossing_time",
    "technology_over_time",
    "capacity_over_time",
    "adoption_equilibrium",
    "adoption_trajectory",
    "capacity_with_ai",
    "ratio_with_ai",
    "developer_ratio",
    "backlog_trajectory",
    "stress_ode",
    "stress_equilibrium",
    "stress_trajectory",
    "exponential_growth",
    "super_exponential_ode",
    "super_exponential_growth",
    "super_exponential_blowup_time",
    "logistic_ode",
    "logistic_growth",
    "recovery_rate",
    "nonlinear_stress_ode",
    "nonlinear_stress_bifurcation",
    "critical_slowing_down",
    "shannon_entropy",
]

__version__ = "0.1.0"
