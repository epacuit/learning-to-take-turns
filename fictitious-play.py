# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5"]
# ///
"""Ordinary fictitious play for Figure 1 and the first bar of Figure 2."""

import csv

import numpy as np

from common import DATA, DAYS, RUNS, SEEDS
from common import belief, best_response, outcome_counts, save_outcomes
from games import COMPUTER_GAME, P, S, ann_payoff, bob_payoff


def fictitious_play(game, rng, runs, days, *, ann_prior=0.5, bob_prior=0.5):
    """Each player counts the other's choices of P over all previous days."""
    history = np.empty((runs, days, 2), dtype=np.int8)
    ann_count = np.zeros(runs, dtype=int)
    bob_count = np.zeros(runs, dtype=int)

    for t in range(days):
        # Both players choose before observing the other's action on day t + 1.
        p_bob = belief(bob_count, t, ann_prior)
        p_ann = belief(ann_count, t, bob_prior)
        ann = best_response(game, ann_payoff, p_bob, rng)
        bob = best_response(game, bob_payoff, p_ann, rng)
        history[:, t] = np.column_stack((ann, bob))
        ann_count += ann == P
        bob_count += bob == P

    return history


def write_figure_1_data():
    """Figure 1. Each row records Ann's forecast after t days of play."""
    rng = np.random.default_rng(0)
    actions = {S: "S", P: "P"}
    with (DATA / "fictitious_play.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["ann_prior", "bob_prior", "days_observed",
                         "ann_action", "bob_action", "ann_forecast"])
        for q_ann, q_bob in [(0.4, 0.6), (0.6, 0.4), (0.4, 0.4)]:
            history = fictitious_play(COMPUTER_GAME, rng, runs=1, days=30,
                                      ann_prior=q_ann, bob_prior=q_bob)[0]
            writer.writerow([q_ann, q_bob, 0, "", "", q_ann])
            bob_count = 0
            for t, (ann, bob) in enumerate(history, start=1):
                bob_count += int(bob == P)
                writer.writerow([q_ann, q_bob, t, actions[ann], actions[bob],
                                 belief(bob_count, t, q_ann)])


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    write_figure_1_data()

    # Figure 2, first bar
    rows = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        history = fictitious_play(COMPUTER_GAME, rng, RUNS, DAYS)
        rows.append([seed, "ordinary", RUNS, *outcome_counts(history)])
    save_outcomes("ordinary_outcomes.csv", rows)
