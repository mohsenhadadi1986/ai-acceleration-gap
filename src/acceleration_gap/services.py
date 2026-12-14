"""Run each educational model once — reused by API, figures, and notebooks."""

from __future__ import annotations

from typing import Any

import numpy as np

from . import adoption, capacity, crossing, dev_bottleneck, entropy, growth, nonlinear_stress, stress
from .ode import series_dict, time_grid
from .parameters import defaults_for


def run_acceleration_gap(**params: float) -> dict[str, Any]:
    d = defaults_for("acceleration_gap")
    d.update(params)
    t = time_grid(d["t_max"])
    sim = crossing.simulate_gap(
        t, T0=d["T0"], C0=d["C0"], alpha=d["alpha"], beta=d["beta"]
    )
    payload = series_dict(sim["t"], T=sim["T"], C=sim["C"], R=sim["R"])
    payload["t_c"] = sim["t_c"]
    payload["meta"] = {
        "T0": d["T0"],
        "C0": d["C0"],
        "alpha": d["alpha"],
        "beta": d["beta"],
    }
    return payload


def run_adoption(**params: float) -> dict[str, Any]:
    d = defaults_for("adoption")
    d.update(params)
    t = time_grid(d["t_max"])
    A = adoption.adoption_trajectory(t, A0=d["A0"], lam=d["lam"], mu=d["mu"])
    a_star = adoption.adoption_equilibrium(lam=d["lam"], mu=d["mu"])
    payload = series_dict(t, A=A)
    payload["A_star"] = a_star
    return payload


def run_capacity_ai(**params: float) -> dict[str, Any]:
    d = defaults_for("capacity_ai")
    d.update(params)
    # Sweep A for an educational curve at fixed Q, eta, T, C0
    A_grid = np.linspace(0.0, 1.0, 101)
    C = capacity.capacity_with_ai(d["C0"], A_grid, Q=d["Q"], eta=d["eta"])
    R = capacity.ratio_with_ai_capacity(d["T"], d["C0"], A_grid, Q=d["Q"], eta=d["eta"])
    C_point = float(capacity.capacity_with_ai(d["C0"], d["A"], Q=d["Q"], eta=d["eta"]))
    R_point = float(d["T"] / C_point)
    return {
        "A": A_grid.tolist(),
        "C": C.tolist(),
        "R": R.tolist(),
        "point": {"A": d["A"], "Q": d["Q"], "C": C_point, "R": R_point, "T": d["T"]},
    }


def run_dev_bottleneck(**params: float) -> dict[str, Any]:
    d = defaults_for("dev_bottleneck")
    d.update(params)
    t = time_grid(d["t_max"])
    G = np.full_like(t, d["G"])
    V = np.full_like(t, d["V"])
    U = dev_bottleneck.accumulated_backlog(t, G, V, U0=d["U0"])
    R_dev = float(dev_bottleneck.developer_ratio(d["G"], d["V"]))
    payload = series_dict(t, G=G, V=V, U=U)
    payload["R_dev"] = R_dev
    return payload


def run_stress(**params: float) -> dict[str, Any]:
    d = defaults_for("stress")
    d.update(params)
    t = time_grid(d["t_max"])
    B = stress.stress_trajectory(t, R=d["R"], B0=d["B0"], a=d["a"], b=d["b"])
    B_star = stress.stress_equilibrium(R=d["R"], a=d["a"], b=d["b"])
    payload = series_dict(t, B=B)
    payload["B_star"] = B_star
    return payload


def run_nonlinear_stress(**params: float) -> dict[str, Any]:
    d = defaults_for("nonlinear_stress")
    d.update(params)
    t = time_grid(d["t_max"])
    B = nonlinear_stress.nonlinear_stress_trajectory(
        t, R=d["R"], B0=d["B0"], a=d["a"], b0=d["b0"], Bc=d["Bc"]
    )
    eqs = nonlinear_stress.nonlinear_stress_equilibrium(
        R=d["R"], a=d["a"], b0=d["b0"], Bc=d["Bc"]
    )
    R_crit = nonlinear_stress.critical_R(a=d["a"], b0=d["b0"], Bc=d["Bc"])

    R_grid = np.linspace(0.9, min(R_crit * 0.98, 2.4), 80)
    bif = nonlinear_stress.bifurcation_curve(R_grid, a=d["a"], b0=d["b0"], Bc=d["Bc"])
    csd = nonlinear_stress.critical_slowing_down(
        R_grid, a=d["a"], b0=d["b0"], Bc=d["Bc"]
    )

    # Optional bistability scan with capacity feedback
    bi = nonlinear_stress.bistable_capacity_feedback_equilibria(
        T=d["R"] * 1.0,  # interpret as pressure index for demo
        C0=1.0,
        a=d["a"],
        b0=d["b0"],
        Bc=d["Bc"],
        kappa=0.5,
    )

    payload = series_dict(t, B=B)
    payload["equilibria"] = eqs
    payload["R_crit"] = R_crit
    payload["bifurcation"] = {
        "R": bif["R"].tolist(),
        "B_star": [
            None if np.isnan(v) else float(v) for v in bif["B_star"].tolist()
        ],
    }
    payload["critical_slowing"] = {
        "R": csd["R"].tolist(),
        "tau_recover": [
            None if np.isnan(v) else float(v) for v in csd["tau_recover"].tolist()
        ],
        "b_eff": [
            None if np.isnan(v) else float(v) for v in csd["b_eff"].tolist()
        ],
    }
    payload["bistability_demo"] = {
        "B": bi["B"].tolist(),
        "f": bi["f"].tolist(),
        "equilibria": bi["equilibria"],
    }
    return payload


def run_growth(**params: float) -> dict[str, Any]:
    d = defaults_for("growth")
    d.update(params)
    t_star = growth.super_exponential_blowup_time(
        T0=d["T0"], alpha=d["alpha"], gamma=d["gamma"]
    )
    # Keep horizon before blow-up for a clean chart
    t_max = min(d["t_max"], 0.9 * t_star)
    t = time_grid(t_max)
    cmp = growth.compare_growth_models(
        t,
        T0=d["T0"],
        alpha=d["alpha"],
        gamma=d["gamma"],
        r=d["r"],
        K=d["K"],
    )
    payload = series_dict(
        t,
        exponential=cmp["exponential"],
        super_exponential=cmp["super_exponential"],
        logistic=cmp["logistic"],
    )
    payload["t_star"] = t_star
    return payload


def run_entropy(**params: float) -> dict[str, Any]:
    d = defaults_for("entropy")
    d.update(params)
    p = float(np.clip(d["p"], 0.0, 1.0))
    H = entropy.binary_entropy(p)
    p_grid = np.linspace(0.0, 1.0, 201)
    H_grid = entropy.entropy_trajectory_from_confidence(p_grid)
    return {
        "p": p,
        "H": H,
        "curve": {"p": p_grid.tolist(), "H": H_grid.tolist()},
    }


RUNNERS = {
    "acceleration_gap": run_acceleration_gap,
    "adoption": run_adoption,
    "capacity_ai": run_capacity_ai,
    "dev_bottleneck": run_dev_bottleneck,
    "stress": run_stress,
    "nonlinear_stress": run_nonlinear_stress,
    "growth": run_growth,
    "entropy": run_entropy,
}


def run_model(model_id: str, **params: float) -> dict[str, Any]:
    if model_id not in RUNNERS:
        raise KeyError(f"No runner for model: {model_id}")
    return RUNNERS[model_id](**params)
