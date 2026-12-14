"""Run each educational model — reused by API, figures, and notebooks."""

from __future__ import annotations

from typing import Any

import numpy as np

from . import (
    crossing,
    entropy,
    erosion,
    smooth_tipping,
    stochastic_ews,
    team_flow,
)
from .content import defaults_for
from .ode import series_dict, time_grid


def run_team_bottleneck(**params: float) -> dict[str, Any]:
    d = defaults_for("team_bottleneck")
    d.update(params)
    t = time_grid(d["t_max"])
    G = np.full_like(t, d["G"])
    V = np.full_like(t, d["V"])
    W = team_flow.backlog_trajectory(t, G, V, W0=d["W0"])
    payload = series_dict(t, G=G, V=V, W=W)
    payload["R_dev"] = float(d["G"] / d["V"])
    return payload


def run_adoption_overload(**params: float) -> dict[str, Any]:
    d = defaults_for("adoption_overload")
    d.update(params)
    A_grid = np.linspace(0.0, 1.0, 101)
    G = team_flow.generation_rate(d["G0"], A_grid, d["g"])
    V = team_flow.validation_rate(d["V0"], A_grid, d["eta"], d["Q"])
    R = G / V
    delta = team_flow.adoption_derivative_sign(d["g"], d["eta"], d["Q"])
    g_grid = np.linspace(0.0, 2.0, 81)
    gmap = team_flow.gv_map(g_grid, d["eta"], d["Q"])
    A_point = d["A"]
    R_point = float(
        team_flow.developer_ratio_coupled(
            d["G0"], d["V0"], A_point, d["g"], d["eta"], d["Q"]
        )
    )
    return {
        "A": A_grid.tolist(),
        "G": G.tolist(),
        "V": V.tolist(),
        "R_dev": R.tolist(),
        "delta": delta,
        "eta_Q": d["eta"] * d["Q"],
        "worsens": bool(delta > 0),
        "point": {"A": A_point, "R_dev": R_point, "g": d["g"], "eta": d["eta"], "Q": d["Q"]},
        "map": {
            "g": gmap["g"].tolist(),
            "eta_Q": float(d["eta"] * d["Q"]),
            "worsens": gmap["worsens"].tolist(),
            "delta": gmap["delta"].tolist(),
        },
    }


def _R_dev0_from(params: dict[str, float]) -> float:
    """Prefer R_dev0; accept legacy R0 from older clients/seeds."""
    if "R_dev0" in params:
        return float(params["R_dev0"])
    if "R0" in params:
        return float(params["R0"])
    raise KeyError("R_dev0 (or legacy R0) required")


def run_erosion_tipping(**params: float) -> dict[str, Any]:
    d = defaults_for("erosion_tipping")
    d.update(params)
    r0 = _R_dev0_from(d)
    B_c = erosion.critical_stress(R_dev0=r0, a=d["a"], b=d["b"], kappa=d["kappa"])
    t = time_grid(d["t_max"])
    B = erosion.erosion_trajectory(
        t, B0=d["B0"], R_dev0=r0, a=d["a"], b=d["b"], kappa=d["kappa"]
    )
    outcome = erosion.classify_outcome(
        B0=d["B0"], R_dev0=r0, a=d["a"], b=d["b"], kappa=d["kappa"], t_max=d["t_max"]
    )
    # Phase line f(B)
    B_grid = np.linspace(0.0, max(B_c * 1.8, d["B0"] * 1.5, 2.0), 200)
    fB = np.array(
        [
            erosion.erosion_rhs(float(bi), R_dev0=r0, a=d["a"], b=d["b"], kappa=d["kappa"])
            for bi in B_grid
        ]
    )
    payload = series_dict(t, B=B)
    payload["B_c"] = B_c
    payload["R_dev0"] = r0
    payload["B_th"] = erosion.overload_onset_stress(R_dev0=r0, kappa=d["kappa"])
    payload["outcome"] = outcome
    payload["phase"] = {"B": B_grid.tolist(), "f": fB.tolist()}
    return payload


def run_smooth_ews(**params: float) -> dict[str, Any]:
    d = defaults_for("smooth_ews")
    d.update(params)
    r0 = _R_dev0_from(d)
    R_grid = np.linspace(0.75, 0.98, 50)
    bif = smooth_tipping.fold_bifurcation_curve(
        R_grid, a=d["a"], b=d["b"], kappa=d["kappa"], eps=d["eps"]
    )
    csd = smooth_tipping.recovery_time_vs_control(
        R_grid, a=d["a"], b=d["b"], kappa=d["kappa"], eps=d["eps"]
    )
    ews = stochastic_ews.early_warning_run(
        t_max=d["t_max"],
        R_dev0_start=0.8,
        R_dev0_end=min(0.98, float(r0) + 0.08),
        a=d["a"],
        b=d["b"],
        kappa=d["kappa"],
        eps=d["eps"],
        sigma=d["sigma"],
    )
    t_det = time_grid(min(40.0, d["t_max"]))
    B_det = smooth_tipping.smooth_trajectory(
        t_det,
        B0=0.3,
        R_dev0=r0,
        a=d["a"],
        b=d["b"],
        kappa=d["kappa"],
        eps=d["eps"],
    )
    return {
        **series_dict(t_det, B=B_det),
        "R_dev0": r0,
        "bifurcation": {
            "R_dev0": bif["R_dev0"].tolist(),
            "R0": bif["R_dev0"].tolist(),
            "B_low": [None if np.isnan(v) else float(v) for v in bif["B_low"]],
            "B_high": [None if np.isnan(v) else float(v) for v in bif["B_high"]],
            "fold_R_dev0": bif["fold_R_dev0"],
            "fold_R0": bif["fold_R_dev0"],
        },
        "critical_slowing": {
            "R_dev0": csd["R_dev0"].tolist(),
            "R0": csd["R_dev0"].tolist(),
            "tau_recover": [
                None if np.isnan(v) else float(v) for v in csd["tau_recover"]
            ],
        },
        "ews": {
            "t": ews["t"].tolist(),
            "B": ews["B"].tolist(),
            "R_dev0": ews["R_dev0"].tolist(),
            "R0": ews["R_dev0"].tolist(),
            "variance": [
                None if np.isnan(v) else float(v) for v in ews["variance"]
            ],
            "acf1": [None if np.isnan(v) else float(v) for v in ews["acf1"]],
        },
    }


def run_acceleration_gap(**params: float) -> dict[str, Any]:
    # Content id is acceleration_gap_analogy; keep runner name for aliases
    try:
        d = defaults_for("acceleration_gap_analogy")
    except KeyError:
        d = defaults_for("acceleration_gap")
    d.update(params)
    t = time_grid(d["t_max"])
    sim = crossing.simulate_gap(
        t, T0=d["T0"], C0=d["C0"], alpha=d["alpha"], beta=d["beta"]
    )
    payload = series_dict(sim["t"], T=sim["T"], C=sim["C"], R=sim["R"])
    payload["t_c"] = sim["t_c"]
    return payload


def run_entropy(**params: float) -> dict[str, Any]:
    try:
        d = defaults_for("entropy_myths")
    except KeyError:
        d = {"p": 0.7}
    d.update(params)
    p = float(np.clip(d["p"], 0.0, 1.0))
    H = entropy.binary_entropy(p)
    p_grid = np.linspace(0.0, 1.0, 201)
    H_grid = entropy.entropy_trajectory_from_confidence(p_grid)
    return {
        "p": p,
        "H": H,
        "curve": {"p": p_grid.tolist(), "H": H_grid.tolist()},
        "myths": [
            {
                "myth": "Entropy always rises, so society must disorder.",
                "fact": "Civilization is an open system and can export entropy.",
            },
            {
                "myth": "More AI text means higher Shannon entropy.",
                "fact": "H measures uncertainty in a distribution, not document count.",
            },
            {
                "myth": "Landauer's principle explains data-centre TWh.",
                "fact": "It is a theoretical lower bound on bit erasure, far below real loads.",
            },
        ],
    }


RUNNERS = {
    "team_bottleneck": run_team_bottleneck,
    "adoption_overload": run_adoption_overload,
    "erosion_tipping": run_erosion_tipping,
    "smooth_ews": run_smooth_ews,
    "acceleration_gap_analogy": run_acceleration_gap,
    "acceleration_gap": run_acceleration_gap,
    "entropy_myths": run_entropy,
    "entropy": run_entropy,
    # legacy aliases
    "dev_bottleneck": run_team_bottleneck,
    "nonlinear_stress": run_erosion_tipping,
}


def run_model(model_id: str, **params: float) -> dict[str, Any]:
    if model_id == "test_your_team":
        return {
            "message": "Use /api/v1/github/pr-metrics or CSV upload — not a pure ODE model.",
            "hint": "Provide owner/repo or week,opened,merged CSV.",
        }
    if model_id not in RUNNERS:
        raise KeyError(f"No runner for model: {model_id}")
    return RUNNERS[model_id](**params)
