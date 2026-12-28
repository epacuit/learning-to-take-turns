# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib==3.11.1", "numpy==2.5.5"]
# ///
"""Draw both paper figures from the saved CSV files."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUTPUT = ROOT / "output"
STYLE = {
    "font.family": "STIXGeneral",
    "mathtext.fontset": "stix",
    "font.size": 10.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "legend.frameon": False,
    "pdf.fonttype": 42,
}


def save(fig, name):
    """Save a vector PDF for the paper and a preview for the README."""
    fig.savefig(OUTPUT / "pdf" / f"{name}.pdf", bbox_inches="tight", pad_inches=0.04,
                metadata={"CreationDate": None})
    fig.savefig(OUTPUT / "png" / f"{name}.png", bbox_inches="tight", pad_inches=0.04, dpi=200)
    plt.close(fig)


def plot_beliefs():
    """Figure 1. Group the observations by the players' initial beliefs."""
    paths = {}
    with (DATA / "fictitious_play.csv").open() as file:
        for row in csv.DictReader(file):
            priors = float(row["ann_prior"]), float(row["bob_prior"])
            point = int(row["days_observed"]), float(row["ann_forecast"])
            paths.setdefault(priors, []).append(point)

    fig, ax = plt.subplots(figsize=(3.8, 2.4))
    ax.set(xlim=(0, 30), ylim=(0, 1.04), xlabel="Days observed",
           ylabel="Pr(Bob plays tomorrow)")
    ax.tick_params(direction="in", length=2.5)
    ax.axhline(0.5, color="0.6", linewidth=0.7, dashes=(4, 3))
    ax.set_xticks(range(0, 31, 5))
    ax.set_yticks([0, 0.4, 0.5, 0.6, 1], ["0", "0.4", "0.5", "0.6", "1"])

    labels = {
        (0.4, 0.6): r"$(P,S)$ every day",
        (0.6, 0.4): r"$(S,P)$ every day",
        (0.4, 0.4): r"$(P,P)$ and $(S,S)$ alternate",
    }
    for (ann, bob), label in labels.items():
        days, forecast = zip(*paths[ann, bob])
        ax.plot(days, forecast, color="0.40" if ann == bob else "black", linewidth=1.05)
        ax.text(31.5, forecast[-1], label, va="bottom")
        ax.text(31.5, forecast[-1], f"Ann {ann}, Bob {bob}", va="top", fontsize=9.5)
    save(fig, "fictitious_play")


def plot_outcomes():
    """Figure 2. Use the paper's two rows, without pooling the replications."""
    with (DATA / "final_outcomes.csv").open() as file:
        rows = {row["rule"]: row for row in csv.DictReader(file) if row["seed"] == "0"}

    shares = []
    for rule in ["ordinary", "Markov"]:
        row = rows[rule]
        fixed = int(row["ann_only"]) + int(row["bob_only"])
        counts = np.array([fixed, int(row["turns"]), int(row["other"])])
        shares.append(counts / int(row["runs"]))

    fig, ax = plt.subplots(figsize=(4.5, 1.15))
    y = [1, 0]
    left = np.zeros(2)
    categories = [("one equilibrium", "0.30"), ("taking turns", "0.65"), ("other", "0.90")]
    shares = np.array(shares)
    for i, (label, shade) in enumerate(categories):
        widths = shares[:, i]
        if not widths.any():
            continue
        bars = ax.barh(y, widths, left=left, height=0.6, color=shade, label=label)
        values = [f"{100 * p:g}%" if p >= 0.14 else "" for p in widths]
        ax.bar_label(bars, labels=values, label_type="center",
                     color="white" if i == 0 else "black")
        left += widths
    ax.set(xlim=(0, 1), ylim=(-0.5, 1.45))
    ax.set_yticks(y, ["Fictitious play", "Markov fictitious play"])
    ax.set_xticks([0, 0.5, 1], ["0%", "50%", "100%"])
    ax.spines.left.set_visible(False)
    ax.tick_params(axis="y", length=0, pad=5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncols=2,
              handlelength=0.9, handletextpad=0.35, columnspacing=1, fontsize=9)
    save(fig, "final_outcomes")


if __name__ == "__main__":
    (OUTPUT / "pdf").mkdir(parents=True, exist_ok=True)
    (OUTPUT / "png").mkdir(parents=True, exist_ok=True)
    with plt.rc_context(STYLE):
        plot_beliefs()
        plot_outcomes()
