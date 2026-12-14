"""Generate publication-quality figures into ``figures/``.

All trajectories come from the shared ``services`` / model modules — no
duplicated math.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from . import nonlinear_stress, services

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "figures"

# Scientific, print-friendly style
plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.grid": True,
        "grid.alpha": 0.35,
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.labelsize": 11,
        "legend.fontsize": 9,
        "figure.dpi": 140,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
    }
)

COLORS = {
    "T": "#0b6e4f",
    "C": "#1b4965",
    "R": "#c45c26",
    "B": "#9b2226",
    "G": "#2a9d8f",
    "V": "#e9c46a",
    "U": "#e76f51",
    "A": "#3d5a80",
}


def _save(fig: plt.Figure, name: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "svg", "pdf"):
        fig.savefig(FIG_DIR / f"{name}.{ext}")
    plt.close(fig)
    print(f"  wrote figures/{name}.{{png,svg,pdf}}")


def fig_causal_loop() -> None:
    """Schematic of four interacting forces (not a simulation plot)."""
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("Four interacting forces (causal sketch)")

    nodes = {
        "AI capability": (2.0, 6.0),
        "Compute\ninfrastructure": (8.0, 6.0),
        "Human learning\npressure": (2.0, 2.0),
        "Competition": (8.0, 2.0),
    }
    for label, (x, y) in nodes.items():
        ax.add_patch(
            plt.Circle((x, y), 1.05, fill=True, facecolor="#eef4f1", edgecolor="#1b4965", lw=1.5)
        )
        ax.text(x, y, label, ha="center", va="center", fontsize=10)

    arrows = [
        ((2.8, 6.0), (7.2, 6.0)),
        ((8.0, 5.0), (8.0, 3.0)),
        ((7.2, 2.0), (2.8, 2.0)),
        ((2.0, 3.0), (2.0, 5.0)),
        ((2.8, 5.3), (7.2, 2.7)),
        ((7.2, 5.3), (2.8, 2.7)),
    ]
    for (x0, y0), (x1, y1) in arrows:
        ax.annotate(
            "",
            xy=(x1, y1),
            xytext=(x0, y0),
            arrowprops=dict(arrowstyle="->", color="#0b6e4f", lw=1.4),
        )
    ax.text(
        5,
        0.6,
        "Feedback loops — not independent trends",
        ha="center",
        style="italic",
        color="#5c6b7a",
    )
    _save(fig, "01_causal_loop")


def fig_gap_crossing() -> None:
    result = services.run_acceleration_gap(T0=1, C0=2, alpha=0.3, beta=0.1, t_max=10)
    t = np.array(result["t"])
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))

    axes[0].plot(t, result["T"], color=COLORS["T"], label="T(t)")
    axes[0].plot(t, result["C"], color=COLORS["C"], label="C(t)")
    if result["t_c"] is not None:
        axes[0].axvline(result["t_c"], color="#888", ls="--", label=f"t_c≈{result['t_c']:.2f}")
    axes[0].set_xlabel("time (years)")
    axes[0].set_ylabel("index")
    axes[0].set_title("Technological pressure vs capacity")
    axes[0].legend()

    axes[1].plot(t, result["R"], color=COLORS["R"], label="R(t)=T/C")
    axes[1].axhline(1.0, color="#333", ls=":", label="R=1 threshold")
    if result["t_c"] is not None:
        axes[1].axvline(result["t_c"], color="#888", ls="--")
    axes[1].set_xlabel("time (years)")
    axes[1].set_ylabel("R(t)")
    axes[1].set_title("Acceleration gap ratio")
    axes[1].legend()
    fig.suptitle("Paper example: T0=1, C0=2, α=0.3, β=0.1 (illustrative)")
    _save(fig, "02_gap_crossing")


def fig_growth_comparison() -> None:
    result = services.run_growth(T0=1, alpha=0.3, gamma=0.05, r=0.5, K=10, t_max=8)
    t = np.array(result["t"])
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(t, result["exponential"], label="Exponential", color="#264653")
    ax.plot(t, result["super_exponential"], label="Super-exponential", color="#e76f51")
    ax.plot(t, result["logistic"], label="Logistic", color="#2a9d8f")
    ax.axvline(result["t_star"], color="#999", ls="--", label=f"t*≈{result['t_star']:.2f}")
    ax.set_xlabel("time")
    ax.set_ylabel("T(t)")
    ax.set_title("Growth model comparison")
    ax.set_ylim(0, 25)
    ax.legend()
    _save(fig, "03_growth_comparison")


def fig_stress_overload() -> None:
    result = services.run_stress(R=1.5, B0=0.0, a=1.0, b=0.5, t_max=15)
    t = np.array(result["t"])
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(t, result["B"], color=COLORS["B"], label="B(t)")
    ax.axhline(result["B_star"], color="#333", ls=":", label=f"B*={result['B_star']:.2f}")
    ax.set_xlabel("time")
    ax.set_ylabel("accumulated stress B")
    ax.set_title("Linear stress under fixed overload R=1.5")
    ax.legend()
    _save(fig, "04_stress_overload")


def fig_dev_backlog() -> None:
    result = services.run_dev_bottleneck(G=1.4, V=1.0, U0=0.0, t_max=12)
    t = np.array(result["t"])
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(t, result["G"], color=COLORS["G"], label="G generated")
    ax.plot(t, result["V"], color=COLORS["V"], label="V validated")
    ax.plot(t, result["U"], color=COLORS["U"], label="U backlog")
    ax.set_xlabel("time")
    ax.set_ylabel("work units")
    ax.set_title(f"Developer bottleneck (R_dev≈{result['R_dev']:.2f})")
    ax.legend()
    _save(fig, "05_dev_backlog")


def fig_bifurcation_csd() -> None:
    a, b0, Bc = 1.0, 0.8, 1.0
    R_crit = nonlinear_stress.critical_R(a=a, b0=b0, Bc=Bc)
    R_grid = np.linspace(1.0, R_crit * 0.98, 120)
    bif = nonlinear_stress.bifurcation_curve(R_grid, a=a, b0=b0, Bc=Bc)
    csd = nonlinear_stress.critical_slowing_down(R_grid, a=a, b0=b0, Bc=Bc)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].plot(bif["R"], bif["B_star"], color=COLORS["B"])
    axes[0].axvline(R_crit, color="#888", ls="--", label=f"R_crit≈{R_crit:.2f}")
    axes[0].set_xlabel("R (overload)")
    axes[0].set_ylabel("equilibrium B*")
    axes[0].set_title("Bifurcation: stress vs overload")
    axes[0].legend()

    axes[1].plot(csd["R"], csd["tau_recover"], color=COLORS["R"])
    axes[1].axvline(R_crit, color="#888", ls="--")
    axes[1].set_xlabel("R (overload)")
    axes[1].set_ylabel("recovery time τ")
    axes[1].set_title("Critical slowing down")
    fig.suptitle("Nonlinear recovery b(B)=b0/(1+B/Bc) — conceptual tipping demo")
    _save(fig, "06_bifurcation_csd")


def fig_adoption() -> None:
    result = services.run_adoption(A0=0.1, lam=0.4, mu=0.15, t_max=15)
    t = np.array(result["t"])
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(t, result["A"], color=COLORS["A"], label="A(t)")
    ax.axhline(result["A_star"], color="#333", ls=":", label=f"A*≈{result['A_star']:.2f}")
    ax.set_xlabel("time")
    ax.set_ylabel("effective adoption")
    ax.set_title("Adoption dynamics")
    ax.set_ylim(0, 1)
    ax.legend()
    _save(fig, "07_adoption")


def main() -> None:
    print(f"Generating figures into {FIG_DIR} ...")
    fig_causal_loop()
    fig_gap_crossing()
    fig_growth_comparison()
    fig_stress_overload()
    fig_dev_backlog()
    fig_bifurcation_csd()
    fig_adoption()
    print("Done.")


if __name__ == "__main__":
    main()
