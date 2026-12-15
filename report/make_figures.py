"""Draw the report's two figures from committed tables.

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
                label="continuous-time theory" if lr == 1 else None)
        ax.plot(*zip(*pts), "o", ms=4.5, mec="white", mew=0.6, color=color, label="measured" if lr == 1 else None)
        ax.annotate(f"rate {lr:g}", max(pts), xytext=(7, 0), textcoords="offset points", va="center", fontsize=7.5)
    ax.set(xscale="log", yscale="log", xlim=(6e-7, 4e-2), xlabel="base probability of the rare route, $q_0$",
           ylabel="updates to reach 0.1")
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
        ax.plot(ks, passk_curve(j0, ks), "o-", lw=1.6, ms=4.5, mec="white", mew=0.6, color=BLUE, label="base")
        ax.plot(ks, passk_curve(j1, ks), "s-", lw=1.6, ms=4.5, mec="white", mew=0.6, color=ORANGE, label="trained")
        ax.set_xscale("log")
        ax.set_xticks([1, 10, 77])
        ax.xaxis.set_major_formatter(ScalarFormatter())
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set_xlabel("$k$")
        ax.set_title(names[u["arm"]], fontsize=8.5, color=INK)
    axes[0].set_ylabel("mean pass@$k$")
    axes[0].legend(fontsize=7.5, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "rule_misses.png")


if __name__ == "__main__":
    time_to_cross()
    rule_misses()
