"""Draw the report's figures. The data figures come from committed tables; split_labels is a schematic.

Run from anywhere: python report/make_figures.py   (needs the viz extra and src on the path)
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import NullLocator, ScalarFormatter

from capsplit.crossing import integral_time
from capsplit.diagnostics import passk_curve

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "report" / "figures"
INK, MUTED, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, ORANGE = "#2a78d6", "#eb6834"
plt.rcParams.update({
    "font.size": 8, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": AXIS, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False, "savefig.dpi": 300,
})


def rows(path):
    with open(ROOT / path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def time_to_cross():
    fig, ax = plt.subplots(figsize=(4.2, 2.7))
    noise = {}
    for r in rows("results/published/rq2/tables/robust.csv"):
        if r["condition"] == "R1":
            noise.setdefault(float(r["q0_target"]), []).append(int(r["updates"]))
    qs = sorted(noise)
    ax.fill_between(qs, [min(noise[q]) for q in qs], [max(noise[q]) for q in qs], color="#c2c2c2", lw=0,
                    label="20 random bases, rate 1")
    dense = np.logspace(-6, -2, 100)
    for lr, color in ((0.5, "#6aabf1"), (1.0, "#257de0"), (2.0, "#0f4a96")):
        pts = [(float(r["q0"]), int(r["updates"])) for r in rows("results/published/rq2/tables/arm_a.csv") if float(r["lr"]) == lr]
        ax.plot(dense, [integral_time(q, 8, lr, 0.1) for q in dense], "-", lw=1.2, color=color,
                label="Continuous-time theory" if lr == 1 else None)
        ax.plot(*zip(*pts), "o", ms=4.5, mec="white", mew=0.6, color=color, label="Measured" if lr == 1 else None)
        ax.annotate(f"Rate {lr:g}", max(pts), xytext=(7, 0), textcoords="offset points", va="center", fontsize=7.5)
    ax.set(xscale="log", yscale="log", xlim=(6e-7, 4e-2), xlabel="Base probability of the rare route, $q_0$",
           ylabel="Updates to reach 0.1")
    ax.legend(fontsize=7.5, loc="lower left")
    fig.tight_layout()
    fig.savefig(OUT / "time_to_cross.png")


def rule_misses():
    ks = [1, 2, 5, 10, 20, 50, 77]
    curves = {}
    for r in rows("results/published/rq4/tables/unit_j.csv"):
        if r["phase"] == "phase2":
            j0, j1 = curves.setdefault((r["arm"], r["factors"], r["seed"]), ([], []))
            j0.append(float(r["j0"]))
            j1.append(float(r["j1"]))
    missed = [u for u in rows("results/published/rq4/tables/units.csv") if u["phase"] == "phase2" and u["step"] == "1000"
              and u["group"] == "heldout" and u["label"] == "capability" and u["rule"] == "sharpening"]
    names = {"rloo": "RLOO", "grpo": "GRPO-style", "hints_h1": "Hints, length 1"}
    fig, axes = plt.subplots(1, 3, figsize=(7, 2.2), sharey=True)
    for ax, u in zip(axes, missed, strict=True):
        j0, j1 = curves[u["arm"], u["factors"], u["seed"]]
        ax.axvline(10, ls=":", lw=1, color=MUTED)
        ax.plot(ks, passk_curve(j0, ks), "o-", lw=1.6, ms=4.5, mec="white", mew=0.6, color=BLUE, label="Base")
        ax.plot(ks, passk_curve(j1, ks), "s-", lw=1.6, ms=4.5, mec="white", mew=0.6, color=ORANGE, label="Trained")
        ax.set_xscale("log")
        ax.set_xticks([1, 10, 77])
        ax.xaxis.set_major_formatter(ScalarFormatter())
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set_xlabel("Number of samples, $k$")
        ax.set_title(names[u["arm"]], fontsize=8.5, color=INK)
    axes[0].set_ylabel("Mean pass@$k$")
    axes[0].legend(fontsize=7.5, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "rule_misses.png")


def split_labels():
    """Schematic with made-up probabilities: the split on the left, the four labels on the right."""
    fig, (ax, grid) = plt.subplots(1, 2, figsize=(7, 2.5), gridspec_kw={"width_ratios": [1.15, 1]})
    line = 1 / 64
    solutions = [("Solution A", 0.2, 0.5), ("Solution B", 0.05, 0.12), ("Solution C", 0.001, 0.1)]
    for y, (_, before, after) in zip((2, 1, 0), solutions):
        color = BLUE if before >= line else ORANGE
        ax.annotate("", (after, y), (before, y), arrowprops={"arrowstyle": "-|>", "color": color, "lw": 2, "shrinkA": 4, "shrinkB": 0})
        ax.plot(before, y, "o", ms=7, mfc="white", mec=color, mew=1.8)
    ax.axvline(line, ls="--", lw=1, color=INK)
    ax.text(line * 0.85, 2.55, "Unreachable", ha="right", fontsize=8)
    ax.text(line * 1.18, 2.55, "Reachable", ha="left", fontsize=8)
    ax.text(0.145, 1.45, "Reliability gain", ha="center", va="center", fontsize=8)
    ax.text(0.0042, 0.3, "Capability gain", ha="center", va="center", fontsize=8)
    ax.set(xscale="log", xlim=(4e-4, 1), ylim=(-0.5, 2.9), yticks=(2, 1, 0), xlabel="Probability of producing the solution")
    ax.set_yticklabels([s[0] for s in solutions])
    ax.set_xticks([1e-3, line, 1e-1, 1])
    ax.set_xticklabels(["0.001", "$1/N$", "0.1", "1"])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.grid(False)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)

    cells = {(0, 1): ("Pure sharpening", "#f1f1f1"), (1, 1): ("Compounded\nsharpening", "#f1f1f1"),
             (0, 0): ("Reweighting", "#f1f1f1"), (1, 0): ("Capability", "#fbdccf")}
    for (x, y), (name, fill) in cells.items():
        grid.add_patch(plt.Rectangle((x + 0.015, y + 0.02), 0.97, 0.96, fc=fill, ec="none"))
        grid.text(x + 0.5, y + 0.5, name, ha="center", va="center", fontsize=8.5, weight="bold" if name == "Capability" else "normal")
    grid.set(xlim=(0, 2), ylim=(0, 2), xticks=(0.5, 1.5), yticks=(0.5, 1.5))
    grid.set_xticklabels(["Nothing new\nbecomes reachable", "A new solution\nbecomes reachable"])
    grid.set_yticklabels(["Beats every\ntempered base", "A tempered base\ndoes as well"])
    grid.grid(False)
    grid.tick_params(length=0)
    grid.spines[:].set_visible(False)
    fig.tight_layout(w_pad=2)
    fig.savefig(OUT / "split_labels.png")


def gains_over_training():
    curves = {}
    for r in rows("results/published/experiment_main/tables/trajectory.csv"):
        if r["arm"] == "rloo" and r["factors"] == "task.shared_prefix=0":
            point = (int(r["step"]), *(float(r[v]) for v in ("mean", "min", "max")))
            curves.setdefault((r["group"], r["metric"]), []).append(point)
    panels = (
        ("All prompts", (("all", "delta_rel", BLUE, "Reliability"), ("all", "delta_cap", ORANGE, "Capability"))),
        ("Hard prompts, capability only", (("hard_train", "delta_cap", ORANGE, "Trained prompts"),
                                           ("hard_heldout", "delta_cap", MUTED, "Held-out prompts"))),
    )
    fig, axes = plt.subplots(1, 2, figsize=(7, 2.5))
    for ax, (title, lines) in zip(axes, panels):
        for (group, metric, color, label), marker in zip(lines, "os"):
            steps, mean, low, high = zip(*sorted(curves[group, metric]))
            ax.fill_between(steps, low, high, color=color, alpha=0.15, lw=0)
            ax.plot(steps, mean, marker + "-", lw=1.8, ms=4.5, mec="white", mew=0.6, color=color, label=label)
        ax.set(xlabel="Training updates", ylabel="Gain in success probability", ylim=(-0.03, None))
        ax.set_title(title, fontsize=8.5, color=INK)
        ax.legend(fontsize=7.5, loc="lower right", bbox_to_anchor=(1, 0 if title == "All prompts" else 0.08))
    fig.tight_layout(w_pad=2)
    fig.savefig(OUT / "gains_over_training.png")


if __name__ == "__main__":
    split_labels()
    gains_over_training()
    time_to_cross()
    rule_misses()
