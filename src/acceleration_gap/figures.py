"""Generate publication-quality figures into ``figures/``."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from . import erosion, services, smooth_tipping, team_flow

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "figures"

plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.grid": True,
        "grid.alpha": 0.35,
        "font.size": 11,
        "axes.titlesize": 13,
        "figure.dpi": 140,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
    }
)


def _save(fig: plt.Figure, name: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "svg", "pdf"):
        fig.savefig(FIG_DIR / f"{name}.{ext}")
    plt.close(fig)
    print(f"  wrote figures/{name}.{{png,svg,pdf}}")


def fig_team_backlog() -> None:
    result = services.run_team_bottleneck(G=1.4, V=1.0, W0=0.0, t_max=12)
    t = np.array(result["t"])
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(t, result["G"], label="G", color="#2a9d8f")
    ax.plot(t, result["V"], label="V", color="#e9c46a")
    ax.plot(t, result["W"], label="W backlog", color="#e76f51")
    ax.set_title(f"Team bottleneck (R_dev≈{result['R_dev']:.2f})")
    ax.set_xlabel("time")
    ax.legend()
    _save(fig, "01_team_backlog")


def fig_gv_condition() -> None:
    result = services.run_adoption_overload(g=0.8, eta=0.5, Q=0.6)
    A = np.array(result["A"])
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].plot(A, result["R_dev"], color="#c45c26", label="R_dev(A)")
    axes[0].set_xlabel("adoption A")
    axes[0].set_ylabel("G/V")
    axes[0].set_title("R_dev vs adoption (g=0.8 > ηQ=0.3)")
    axes[0].legend()
    g = np.array(result["map"]["g"])
    worsens = np.array(result["map"]["worsens"])
    axes[1].fill_between(g, 0, 1, where=worsens > 0.5, color="#e76f51", alpha=0.35, label="g>ηQ worsens")
    axes[1].fill_between(g, 0, 1, where=worsens < 0.5, color="#2a9d8f", alpha=0.35, label="g<ηQ eases")
    axes[1].axvline(result["eta_Q"], color="#333", ls="--", label=f"ηQ={result['eta_Q']:.2f}")
    axes[1].set_xlabel("generation boost g")
    axes[1].set_yticks([])
    axes[1].set_title("Headline map: where AI worsens overload")
    axes[1].legend(loc="upper right", fontsize=8)
    fig.suptitle(r"Headline: $d(G/V)/dA > 0 \Leftrightarrow g > \eta Q$")
    _save(fig, "02_gv_condition")


def fig_erosion_bc() -> None:
    R0, a, b, kappa = 0.85, 1.0, 0.35, 0.55
    B_c = erosion.critical_stress(R0=R0, a=a, b=b, kappa=kappa)
    t = np.linspace(0, 35, 300)
    B_lo = erosion.erosion_trajectory(t, B0=0.85 * B_c, R0=R0, a=a, b=b, kappa=kappa)
    B_hi = erosion.erosion_trajectory(t, B0=1.15 * B_c, R0=R0, a=a, b=b, kappa=kappa)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(t, B_lo, label=f"B0=0.85·B_c (recover)", color="#2a9d8f")
    ax.plot(t, B_hi, label=f"B0=1.15·B_c (runaway)", color="#9b2226")
    ax.axhline(B_c, color="#333", ls="--", label=f"B_c≈{B_c:.2f}")
    ax.set_xlabel("time")
    ax.set_ylabel("stress B")
    ax.set_title("Erosion tipping: recover below B_c, runaway above")
    ax.legend()
    _save(fig, "03_erosion_bc")


def fig_smooth_fold_ews() -> None:
    result = services.run_smooth_ews(R0=0.9, t_max=80)
    bif = result["bifurcation"]
    csd = result["critical_slowing"]
    ews = result["ews"]
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
    axes[0].plot(bif["R0"], bif["B_low"], color="#2a9d8f", label="low eq")
    axes[0].plot(bif["R0"], bif["B_high"], color="#9b2226", label="high eq")
    if bif["fold_R0"] == bif["fold_R0"]:
        axes[0].axvline(bif["fold_R0"], color="#888", ls="--")
    axes[0].set_title("Fold bifurcation (smooth)")
    axes[0].set_xlabel("R₀")
    axes[0].legend(fontsize=8)
    axes[1].plot(csd["R0"], csd["tau_recover"], color="#c45c26")
    axes[1].set_title("Critical slowing down")
    axes[1].set_xlabel("R₀")
    axes[1].set_ylabel("τ")
    axes[2].plot(ews["t"], ews["B"], color="#9b2226", alpha=0.7, label="B")
    axes[2].plot(ews["t"], ews["variance"], color="#264653", label="var")
    axes[2].plot(ews["t"], ews["acf1"], color="#6a4c93", label="acf1")
    axes[2].set_title("Stochastic EWS")
    axes[2].set_xlabel("time")
    axes[2].legend(fontsize=8)
    fig.suptitle("Smooth tipping justifies early-warning indicators")
    _save(fig, "04_smooth_fold_ews")


def fig_causal_loop() -> None:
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
    for (x0, y0), (x1, y1) in [
        ((2.8, 6.0), (7.2, 6.0)),
        ((8.0, 5.0), (8.0, 3.0)),
        ((7.2, 2.0), (2.8, 2.0)),
        ((2.0, 3.0), (2.0, 5.0)),
    ]:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", color="#0b6e4f", lw=1.4))
    _save(fig, "05_causal_loop")


def fig_gap_analogy() -> None:
    result = services.run_acceleration_gap(T0=1, C0=2, alpha=0.3, beta=0.1, t_max=10)
    t = np.array(result["t"])
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].plot(t, result["T"], label="T")
    axes[0].plot(t, result["C"], label="C")
    if result["t_c"] is not None:
        axes[0].axvline(result["t_c"], ls="--", color="#888")
    axes[0].legend()
    axes[0].set_title("Analogy: T vs C")
    axes[1].plot(t, result["R"], color="#c45c26")
    axes[1].axhline(1.0, ls=":", color="#333")
    axes[1].set_title("R=T/C (conceptual only)")
    fig.suptitle("Closing civilizational analogy — not the operational core")
    _save(fig, "06_gap_analogy")


def main() -> None:
    print(f"Generating figures into {FIG_DIR} ...")
    fig_team_backlog()
    fig_gv_condition()
    fig_erosion_bc()
    fig_smooth_fold_ews()
    fig_causal_loop()
    fig_gap_analogy()
    print("Done.")


if __name__ == "__main__":
    main()
