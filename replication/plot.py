# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib==3.11.1", "numpy==2.5.5"]
# ///
"""Draw separate graphs for the published and simulated turn-taking rates."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / "figures"
RUNS = 10_000
INK, GRAY = "#142e40", "#455f6f"
DOI = "https://doi.org/10.1023/A:1026046625024"


def read_counts(filename):
    with (HERE / filename).open() as file:
        rows = list(csv.DictReader(file))
    fixed = [r for r in rows if r["rule"] == "MFP"]
    new = [r for r in rows if r["rule"] == "RMFP"]
    assert len(fixed) == len(new) == 16
    for a, b in zip(fixed, new):
        assert a["id"] == b["id"] and a["game"] == b["game"]
    return fixed, new


def panel(ax, rows, title, description, color):
    rates = [100 * int(r["turns"]) / RUNS for r in rows]
    ax.barh(range(len(rows)), rates, height=0.55, color=color)
    for y, rate in enumerate(rates):
        ax.text(rate + 0.8, y, f"{rate:.2f}%", va="center", fontsize=10.5, color=INK,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.6))

    ax.set(xlim=(0, 44), ylim=(len(rows) - 0.5, -0.5), yticks=[])
    ax.set_xticks(range(0, 41, 10), [f"{x}%" for x in range(0, 41, 10)])
    ax.xaxis.tick_top()
    ax.tick_params(length=0, pad=6, labelsize=9.5, colors=GRAY)
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#dce4e8", lw=0.75)
    ax.text(0, 1.132, title, transform=ax.transAxes, color=color, size=13, weight="bold")
    ax.text(0, 1.082, description, transform=ax.transAxes, color=GRAY, size=10.5)


def graph(filename, title, definition, note, source):
    fixed, new = read_counts(filename)
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 8.5))
    fig.subplots_adjust(left=0.263, right=0.977, top=0.735, bottom=0.12, wspace=0.115)
    fig.text(0.035, 0.927, title, size=22, family="DejaVu Serif", color=INK)
    fig.text(0.035, 0.878, definition, size=12, color=INK)

    panel(left, fixed, "Same two players", "One pair plays all 500 rounds.", "#23587c")
    panel(right, new, "New players each round", "Each pair sees all earlier rounds.", "#00766a")
    fig.text(0.035, 0.816, "Game", size=13, weight="bold", color=INK)
    fig.text(0.035, 0.785, "10,000 runs per bar", size=10.5, color=GRAY)
    for y, row in enumerate(fixed):
        transform = left.get_yaxis_transform()
        left.text(-0.615, y, row["id"], transform=transform, ha="right", va="center", size=10, color=GRAY)
        left.text(-0.58, y, row["game"], transform=transform, va="center", size=11, color=INK)

    fig.text(0.035, 0.063, note, size=10, color=GRAY)
    fig.text(0.035, 0.033, source, size=9.5, color=GRAY, url=DOI)
    return fig


def main():
    FIGURES.mkdir(exist_ok=True)
    plt.rcParams["pdf.fonttype"] = 42
    published = graph(
        "published.csv", "Taking turns in 16 games",
        "Each bar shows the percentage of runs that ended with the two strict Nash equilibria alternating every round.",
        "The bars show the published results. The authors do not specify how they tested for alternation at the end of a run.",
        "Vanderschraaf and Skyrms (2003), Learning to Take Turns, Appendix 2, Tables II (left) and III (right), pp. 339–340.",
    )
    published.savefig(FIGURES / "games_published.pdf",
                      metadata={"CreationDate": None, "Title": "Taking turns in 16 games"})
    plt.close(published)

    simulated = graph(
        "results.csv", "Simulation results for 16 games",
        "Each bar shows the percentage of runs in which the two strict Nash equilibria alternated throughout rounds 481–500.",
        "The simulation checks the last 20 rounds for turn-taking. The paper does not specify how the authors tested for it.",
        "Vanderschraaf and Skyrms (2003), Learning to Take Turns, Appendix 2, Table I, pp. 337–338.",
    )
    simulated.savefig(FIGURES / "games_simulated.pdf",
                      metadata={"CreationDate": None, "Title": "Simulation results for 16 games"})
    plt.close(simulated)


if __name__ == "__main__":
    main()
