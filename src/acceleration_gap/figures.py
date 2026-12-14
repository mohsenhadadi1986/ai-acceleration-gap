"""Publication-quality figure generation for the acceleration-gap paper."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from .acceleration import (
    acceleration_ratio,
    capacity_over_time,
    crossing_time,
    technology_over_time,
)
from .adoption import adoption_trajectory
from .dev_bottleneck import backlog_trajectory
from .growth import (
    exponential_growth,
    logistic_growth,
    super_exponential_blowup_time,
    super_exponential_growth,
)
from .nonlinear_stress import critical_slowing_down, nonlinear_stress_bifurcation
from .stress import stress_trajectory

# Visual style: scientific, not generic purple/cream AI look
STYLE = {
    "figure.facecolor": "#f7f5f0",
    "axes.facecolor": "#fbfaf6",
    "axes.edgecolor": "#2c3a47",
    "axes.labelcolor": "#1c2830",
    "axes.titlecolor": "#1c2830",
    "xtick.color": "#1c2830",
    "ytick.color": "#1c2830",
    "text.color": "#1c2830",
    "grid.color": "#c5cbcf",
    "grid.linestyle": "--",
    "grid.alpha": 0.55,
    "font.family": "DejaVu Sans",
    "axes.titlesize": 13,
    "axes.labelsize": 11,
    "legend.fontsize": 9,
}

COLORS = {
    "tech": "#0b6e4f",
    "cap": "#1b4f72",
    "ratio": "#b3541e",
    "stress": "#8b1e3f",
    "adopt": "#2e6b8a",
    "gen": "#0b6e4f",
    "val": "#1b4f72",
    "backlog": "#b3541e",
    "exp": "#1b4f72",
    "super": "#8b1e3f",
    "logistic": "#0b6e4f",
    "fold": "#5c4a1f",
}


def _apply_style() -> None:
    plt.rcParams.update(STYLE)


def _save(fig: plt.Figure, out_dir: Path, name: str) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for ext in ("png", "svg", "pdf"):
        path = out_dir / f"{name}.{ext}"
        fig.savefig(path, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
        paths.append(path)
    plt.close(fig)
    return paths


def fig_causal_loop(out_dir: Path) -> list[Path]:
    """Four interacting forces as a causal-loop diagram."""
    _apply_style()
    fig, ax = plt.subplots(figsize=(8.2, 6.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("Four Interacting Forces (Causal Loop)", pad=12)

    nodes = {
        "AI capability": (5.0, 8.2),
        "Compute infrastructure": (8.4, 5.0),
        "Human learning pressure": (5.0, 1.8),
        "Competition": (1.6, 5.0),
    }
    box_kw = dict(boxstyle="round,pad=0.45", facecolor="#e8efe9", edgecolor="#2c3a47", linewidth=1.4)

    for label, (x, y) in nodes.items():
        ax.text(x, y, label, ha="center", va="center", fontsize=11, fontweight="medium", bbox=box_kw)

    arcs = [
        ((5.9, 7.6), (7.7, 5.7), "+"),
        ((7.7, 4.3), (5.9, 2.4), "+"),
        ((4.1, 2.4), (2.3, 4.3), "+"),
        ((2.3, 5.7), (4.1, 7.6), "+"),
        ((6.2, 8.0), (7.5, 5.8), ""),
    ]
    for (x1, y1), (x2, y2), sign in [
        ((5.7, 7.7), (7.8, 5.6), "+"),
        ((7.8, 4.4), (5.7, 2.3), "+"),
        ((4.3, 2.3), (2.2, 4.4), "+"),
        ((2.2, 5.6), (4.3, 7.7), "+"),
    ]:
        arrow = FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            connectionstyle="arc3,rad=0.35",
            arrowstyle="-|>",
            mutation_scale=14,
            color="#2c3a47",
            lw=1.5,
        )
        ax.add_patch(arrow)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my, sign, fontsize=12, fontweight="bold", color=COLORS["ratio"])

    center = FancyBboxPatch(
        (3.35, 4.35),
        3.3,
        1.3,
        boxstyle="round,pad=0.2",
        facecolor="#f3e8d8",
        edgecolor="#5c4a1f",
        linewidth=1.2,
    )
    ax.add_patch(center)
    ax.text(5.0, 5.0, "Feedback loops\nraise R(t) pressure", ha="center", va="center", fontsize=10)

    ax.text(
        5.0,
        0.45,
        "Conceptual schematic — not a calibrated systems diagram",
        ha="center",
        fontsize=8,
        style="italic",
        color="#4a5560",
    )
    return _save(fig, out_dir, "01_causal_loop")


def fig_tc_crossing(out_dir: Path) -> list[Path]:
    _apply_style()
    t0, c0, alpha, beta = 1.0, 2.0, 0.3, 0.1
    tc = crossing_time(t0=t0, c0=c0, alpha=alpha, beta=beta)
    t = np.linspace(0, 8, 400)
    T = technology_over_time(t, t0=t0, alpha=alpha)
    C = capacity_over_time(t, c0=c0, beta=beta)
    R = acceleration_ratio(t, t0=t0, c0=c0, alpha=alpha, beta=beta)

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), constrained_layout=True)
    ax0, ax1 = axes

    ax0.plot(t, T, color=COLORS["tech"], lw=2.2, label=r"$T(t)=T_0 e^{\alpha t}$")
    ax0.plot(t, C, color=COLORS["cap"], lw=2.2, label=r"$C(t)=C_0 e^{\beta t}$")
    ax0.axvline(tc, color=COLORS["fold"], ls=":", lw=1.5)
    ax0.scatter([tc], [technology_over_time(tc, t0=t0, alpha=alpha)], color=COLORS["ratio"], zorder=5)
    ax0.annotate(
        rf"$t_c \approx {tc:.2f}$ yr",
        xy=(tc, technology_over_time(tc, t0=t0, alpha=alpha)),
        xytext=(tc + 0.8, technology_over_time(tc, t0=t0, alpha=alpha) * 0.55),
        arrowprops=dict(arrowstyle="->", color=COLORS["fold"]),
        fontsize=10,
    )
    ax0.set_xlabel("Time (years)")
    ax0.set_ylabel("Index (dimensionless)")
    ax0.set_title("Technological pressure vs adaptation capacity")
    ax0.grid(True)
    ax0.legend(frameon=False)

    ax1.plot(t, R, color=COLORS["ratio"], lw=2.2, label=r"$R(t)=T(t)/C(t)$")
    ax1.axhline(1.0, color="#2c3a47", ls="--", lw=1.2, label="Operational threshold $R=1$")
    ax1.axvline(tc, color=COLORS["fold"], ls=":", lw=1.5)
    ax1.set_xlabel("Time (years)")
    ax1.set_ylabel(r"$R(t)$")
    ax1.set_title("Civilizational Acceleration Ratio")
    ax1.grid(True)
    ax1.legend(frameon=False)

    fig.suptitle(
        r"Hypothetical example: $T_0=1$, $C_0=2$, $\alpha=0.3$, $\beta=0.1$ (not a forecast)",
        fontsize=10,
        y=1.02,
    )
    return _save(fig, out_dir, "02_tc_crossing_and_ratio")


def fig_growth_comparison(out_dir: Path) -> list[Path]:
    _apply_style()
    t = np.linspace(0, 8, 500)
    t0, alpha, gamma, r, k = 1.0, 0.25, 0.04, 0.45, 12.0
    t_star = super_exponential_blowup_time(t0=t0, alpha=alpha, gamma=gamma)
    t_super = t[t < t_star * 0.92]

    fig, ax = plt.subplots(figsize=(8.0, 4.8), constrained_layout=True)
    ax.plot(t, exponential_growth(t, t0=t0, alpha=alpha), color=COLORS["exp"], lw=2.2, label="Exponential")
    ax.plot(
        t_super,
        super_exponential_growth(t_super, t0=t0, alpha=alpha, gamma=gamma),
        color=COLORS["super"],
        lw=2.2,
        label=rf"Super-exponential (blow-up $t^*\approx{t_star:.2f}$)",
    )
    ax.plot(t, logistic_growth(t, t0=t0, r=r, k=k), color=COLORS["logistic"], lw=2.2, label="Logistic")
    ax.axvline(t_star, color=COLORS["super"], ls=":", alpha=0.7)
    ax.set_ylim(0, 20)
    ax.set_xlabel("Time")
    ax.set_ylabel(r"$T(t)$")
    ax.set_title("Growth model comparison (conceptual)")
    ax.grid(True)
    ax.legend(frameon=False)
    return _save(fig, out_dir, "03_growth_comparison")


def fig_stress_overload(out_dir: Path) -> list[Path]:
    _apply_style()
    traj = stress_trajectory((0, 25), b0=0.0, r=1.6, a=1.0, b_rate=0.4)
    fig, ax = plt.subplots(figsize=(8.0, 4.6), constrained_layout=True)
    ax.plot(traj.t, traj.b, color=COLORS["stress"], lw=2.3, label=r"$B(t)$ under $R=1.6$")
    b_star = 1.0 * (1.6 - 1.0) / 0.4
    ax.axhline(b_star, color=COLORS["fold"], ls="--", lw=1.3, label=rf"$B^\star=a(R-1)/b\approx{b_star:.2f}$")
    ax.set_xlabel("Time")
    ax.set_ylabel("Accumulated stress $B$")
    ax.set_title("Linear stress response to sustained overload")
    ax.grid(True)
    ax.legend(frameon=False)
    return _save(fig, out_dir, "04_stress_overload")


def fig_dev_backlog(out_dir: Path) -> list[Path]:
    _apply_style()
    t = np.linspace(0, 20, 301)
    g = np.where(t < 8, 1.1, 1.8)
    v = np.full_like(t, 1.0)
    result = backlog_trajectory(t, g=g, v=v, backlog0=0.0)

    fig, axes = plt.subplots(2, 1, figsize=(8.0, 6.0), sharex=True, constrained_layout=True)
    ax0, ax1 = axes
    ax0.plot(result.t, result.g, color=COLORS["gen"], lw=2.1, label="Generated $G$")
    ax0.plot(result.t, result.v, color=COLORS["val"], lw=2.1, label="Validated $V$")
    ax0.set_ylabel("Work rate")
    ax0.set_title("Developer pipeline: generation vs validation")
    ax0.grid(True)
    ax0.legend(frameon=False)

    ax1.plot(result.t, result.backlog, color=COLORS["backlog"], lw=2.3, label="Unvalidated backlog")
    ax1.set_xlabel("Time")
    ax1.set_ylabel("Backlog")
    ax1.set_title(r"Accumulation when $R_{\mathrm{dev}}=G/V > 1$")
    ax1.grid(True)
    ax1.legend(frameon=False)
    return _save(fig, out_dir, "05_dev_backlog")


def fig_bifurcation_slowing(out_dir: Path) -> list[Path]:
    _apply_style()
    params = dict(a=1.0, b0=0.8, bc=1.5, kappa=0.35)
    bif = nonlinear_stress_bifurcation(**params, n_r=180)
    slow = critical_slowing_down(**params, n_r=120, branch="low")

    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.4), constrained_layout=True)
    ax0, ax1 = axes

    ax0.plot(bif.r_values, bif.b_stable_low, color=COLORS["tech"], lw=2.2, label="Stable (low stress)")
    ax0.plot(bif.r_values, bif.b_stable_high, color=COLORS["stress"], lw=2.2, label="Stable (high stress)")
    ax0.plot(
        bif.r_values,
        bif.b_unstable,
        color=COLORS["fold"],
        lw=1.8,
        ls="--",
        label="Unstable",
    )
    if bif.r_fold_low is not None:
        ax0.axvline(bif.r_fold_low, color="#888", ls=":", lw=1.0)
    if bif.r_fold_high is not None:
        ax0.axvline(bif.r_fold_high, color="#888", ls=":", lw=1.0, label="Fold region")
    ax0.set_xlabel(r"Baseline ratio $R$")
    ax0.set_ylabel(r"Equilibrium stress $B^\star$")
    ax0.set_title("Bifurcation diagram (nonlinear recovery)")
    ax0.set_ylim(-0.2, 25)
    ax0.grid(True)
    ax0.legend(frameon=False, loc="upper left")

    ax1.plot(
        slow.r_values,
        slow.recovery_times,
        color=COLORS["ratio"],
        lw=2.3,
        label=r"Recovery time $\tau$",
    )
    if slow.r_fold is not None:
        ax1.axvline(slow.r_fold, color="#888", ls=":", lw=1.2, label="Approaching fold")
    ax1.set_xlabel(r"Baseline ratio $R$")
    ax1.set_ylabel(r"Recovery time $\tau=-1/\lambda$")
    ax1.set_title("Critical slowing down (Scheffer et al. 2009)")
    ax1.grid(True)
    ax1.legend(frameon=False)
    return _save(fig, out_dir, "06_bifurcation_and_slowing")


def fig_adoption(out_dir: Path) -> list[Path]:
    _apply_style()
    t = np.linspace(0, 20, 300)
    fig, ax = plt.subplots(figsize=(8.0, 4.6), constrained_layout=True)
    scenarios = [
        (0.05, 0.45, 0.10, "High training / low dropout"),
        (0.05, 0.25, 0.20, "Moderate frictions"),
        (0.05, 0.15, 0.25, "Security & trust barriers"),
    ]
    palette = [COLORS["tech"], COLORS["adopt"], COLORS["stress"]]
    for (a0, lam, mu, label), color in zip(scenarios, palette):
        a = adoption_trajectory(t, a0=a0, lam=lam, mu=mu)
        ax.plot(t, a, color=color, lw=2.2, label=rf"{label} ($A^\star={lam/(lam+mu):.2f}$)")
    ax.set_xlabel("Time")
    ax.set_ylabel("Effective adoption $A(t)$")
    ax.set_title(r"Adoption curves: $dA/dt=\lambda(1-A)-\mu A$")
    ax.set_ylim(0, 1.05)
    ax.grid(True)
    ax.legend(frameon=False)
    return _save(fig, out_dir, "07_adoption_curves")


def generate_all(out_dir: Path | str = "figures") -> list[Path]:
    """Generate all publication figures into ``out_dir``."""
    out = Path(out_dir)
    paths: list[Path] = []
    for fn in (
        fig_causal_loop,
        fig_tc_crossing,
        fig_growth_comparison,
        fig_stress_overload,
        fig_dev_backlog,
        fig_bifurcation_slowing,
        fig_adoption,
    ):
        paths.extend(fn(out))
    return paths


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Generate acceleration-gap figures")
    parser.add_argument(
        "-o",
        "--out-dir",
        type=Path,
        default=Path("figures"),
        help="Output directory for PNG/SVG/PDF figures",
    )
    args = parser.parse_args(argv)
    paths = generate_all(args.out_dir)
    print(f"Wrote {len(paths)} files to {args.out_dir.resolve()}")


if __name__ == "__main__":
    main()
