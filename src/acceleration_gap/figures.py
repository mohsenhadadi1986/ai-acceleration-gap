"""Generate publication-quality figures into ``figures/``."""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from . import erosion, services, smooth_tipping, team_flow

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "figures"
SNAPSHOT = ROOT / "data" / "examples" / "fastapi_fastapi_weekly.csv"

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
    R_dev0, a, b, kappa = 0.85, 1.0, 0.35, 0.55
    B_c = erosion.critical_stress(R_dev0=R_dev0, a=a, b=b, kappa=kappa)
    t = np.linspace(0, 35, 300)
    B_lo = erosion.erosion_trajectory(
        t, B0=0.85 * B_c, R_dev0=R_dev0, a=a, b=b, kappa=kappa
    )
    B_hi = erosion.erosion_trajectory(
        t, B0=1.15 * B_c, R_dev0=R_dev0, a=a, b=b, kappa=kappa
    )
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(t, B_lo, label="B0=0.85·B_c (recover)", color="#2a9d8f")
    ax.plot(t, B_hi, label="B0=1.15·B_c (runaway)", color="#9b2226")
    ax.axhline(B_c, color="#333", ls="--", label=f"B_c≈{B_c:.2f}")
    ax.set_xlabel("time")
    ax.set_ylabel("stress B")
    ax.set_title(rf"Erosion tipping at $R_{{\mathrm{{dev0}}}}$={R_dev0}: recover below $B_c$, runaway above")
    ax.legend()
    _save(fig, "03_erosion_bc")


def fig_smooth_fold_ews() -> None:
    result = services.run_smooth_ews(R_dev0=0.9, t_max=80)
    bif = result["bifurcation"]
    csd = result["critical_slowing"]
    ews = result["ews"]
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
    axes[0].plot(bif["R_dev0"], bif["B_low"], color="#2a9d8f", label="low eq")
    axes[0].plot(bif["R_dev0"], bif["B_high"], color="#9b2226", label="high eq")
    fold = bif["fold_R_dev0"]
    if fold == fold:
        axes[0].axvline(fold, color="#888", ls="--")
    axes[0].set_title("Fold bifurcation (smooth)")
    axes[0].set_xlabel(r"$R_{\mathrm{dev0}}$")
    axes[0].legend(fontsize=8)
    axes[1].plot(csd["R_dev0"], csd["tau_recover"], color="#c45c26")
    axes[1].set_title("Critical slowing down")
    axes[1].set_xlabel(r"$R_{\mathrm{dev0}}$")
    axes[1].set_ylabel("τ")
    axes[2].plot(ews["t"], ews["B"], color="#9b2226", alpha=0.7, label="B")
    axes[2].plot(ews["t"], ews["variance"], color="#264653", label="var")
    axes[2].plot(ews["t"], ews["acf1"], color="#6a4c93", label="acf1")
    axes[2].set_title("Stochastic EWS")
    axes[2].set_xlabel(r"time ($R_{\mathrm{dev0}}$ ramping)")
    axes[2].legend(fontsize=8)
    fig.suptitle(r"Smooth tipping controlled by $R_{\mathrm{dev0}}$ (not civilizational $R_0$)")
    _save(fig, "04_smooth_fold_ews")


def fig_causal_loop() -> None:
    """Four forces mapped onto model parameters."""
    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.5)
    ax.axis("off")
    ax.set_title("Four forces → model parameters")
    nodes = {
        "AI capability\n→ generation boost g": (2.0, 6.4),
        "Compute / tooling\n→ baseline G₀": (8.0, 6.4),
        "Learning & review\npractice → η, Q": (2.0, 2.2),
        "Competition / urgency\n→ adoption A": (8.0, 2.2),
    }
    for label, (x, y) in nodes.items():
        ax.add_patch(
            plt.Circle(
                (x, y), 1.15, fill=True, facecolor="#eef4f1", edgecolor="#1b4965", lw=1.5
            )
        )
        ax.text(x, y, label, ha="center", va="center", fontsize=9)
    for (x0, y0), (x1, y1) in [
        ((2.9, 6.4), (7.1, 6.4)),
        ((8.0, 5.25), (8.0, 3.35)),
        ((7.1, 2.2), (2.9, 2.2)),
        ((2.0, 3.35), (2.0, 5.25)),
    ]:
        ax.annotate(
            "",
            xy=(x1, y1),
            xytext=(x0, y0),
            arrowprops=dict(arrowstyle="->", color="#0b6e4f", lw=1.4),
        )
    ax.text(
        5.0,
        4.3,
        r"$G=G_0(1+gA),\quad V=V_0(1+\eta Q A)$"
        "\n"
        r"$\Rightarrow\ d(G/V)/dA>0 \Leftrightarrow g>\eta Q$",
        ha="center",
        va="center",
        fontsize=10,
        bbox=dict(boxstyle="round,pad=0.45", facecolor="white", edgecolor="#c45c26"),
    )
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


def fig_fastapi_example() -> None:
    """Real public-repo snapshot: R_dev and backlog (no causal AI claim)."""
    if not SNAPSHOT.exists():
        print(f"  skip 07_fastapi_example (missing {SNAPSHOT})")
        return
    weeks, G, V, W, R, lat = [], [], [], [], [], []
    with SNAPSHOT.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            weeks.append(row["week"])
            g = float(row["opened"])
            v = float(row["merged"])
            G.append(g)
            V.append(v)
            W.append(float(row["open_backlog"]) if row.get("open_backlog") else np.nan)
            R.append(g / v if v > 0 else np.nan)
            lat.append(
                float(row["median_merge_hours"])
                if row.get("median_merge_hours")
                else np.nan
            )
    x = np.arange(len(weeks))
    fig, axes = plt.subplots(2, 1, figsize=(8.5, 6.2), sharex=True)
    axes[0].plot(x, G, label="opened ≈ G", color="#2a9d8f")
    axes[0].plot(x, V, label="merged ≈ V", color="#e9c46a")
    axes[0].plot(x, W, label="open_backlog ≈ W", color="#e76f51")
    axes[0].set_ylabel("PRs / week")
    axes[0].legend(fontsize=8)
    axes[0].set_title("fastapi/fastapi weekly PR flow (committed snapshot)")
    axes[1].plot(x, R, color="#c45c26", label=r"$R_{\mathrm{dev}}=G/V$")
    axes[1].axhline(1.0, color="#333", ls=":", label="balance")
    axes[1].set_ylabel(r"$R_{\mathrm{dev}}$")
    axes[1].set_xlabel("week index (ISO 2026-W26 … W51)")
    axes[1].legend(fontsize=8)
    fig.suptitle(
        "Descriptive telemetry only — no causal claim about AI adoption",
        fontsize=11,
    )
    _save(fig, "07_fastapi_example")


def main() -> None:
    print(f"Generating figures into {FIG_DIR} ...")
    fig_team_backlog()
    fig_gv_condition()
    fig_erosion_bc()
    fig_smooth_fold_ews()
    fig_causal_loop()
    fig_gap_analogy()
    fig_fastapi_example()
    print("Done.")


if __name__ == "__main__":
    main()
