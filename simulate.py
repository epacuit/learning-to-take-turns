# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5"]
# ///
"""Generate the two data tables for the computer game."""

import csv
from pathlib import Path

import numpy as np

ANN, BOB = 0, 1  # Ann comes first in each action and payoff pair.
S, P = 0, 1      # Sit out or play.
COMPUTER_GAME = {
    (S, S): (1, 1), (S, P): (2, 3),
    (P, S): (3, 2), (P, P): (0, 0),
}

RUNS = 10_000
DAYS = 500
WINDOW = 20
DATA = Path(__file__).resolve().parent / "data"


def ann_payoff(game, own, other):
    return game[own, other][ANN]


def bob_payoff(game, own, other):
    return game[other, own][BOB]


def best_response(game, payoff, p, rng):
    """Choose a best reply when the opponent plays P with probability p.

    A single probability p represents the distribution (1 - p, p) over (S, P).
    An array gives one such probability per run, all for the same day.
    """
    p = np.asarray(p)
    sit = (1 - p) * payoff(game, S, S) + p * payoff(game, S, P)
    play = (1 - p) * payoff(game, P, S) + p * payoff(game, P, P)

    # Draw one independent fair coin per run. Only ties use the draw.
    coin = rng.choice([S, P], size=p.shape)
    preferred = np.where(play > sit, P, S)
    action = np.where(play == sit, coin, preferred)
    return int(action) if p.ndim == 0 else action


def belief(count, total, q=0.5):
    """Update the initial probability q of P, giving it the weight of two observations."""
    return (count + 2 * q) / (total + 2)


def fictitious_play(game, rng, runs=RUNS, days=DAYS, *, ann_prior=0.5, bob_prior=0.5):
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
        ann_count += (ann == P)
        bob_count += (bob == P)

    return history


def markov_fictitious_play(game, rng, runs=RUNS, days=DAYS):
    """Count only choices that followed the most recent action pair."""
    history = np.empty((runs, days, 2), dtype=np.int8)
    # Each count is indexed by run, Ann's previous action and Bob's previous action.
    run = np.arange(runs)
    visits = np.zeros((runs, 2, 2), dtype=int)
    ann_after = np.zeros_like(visits)
    bob_after = np.zeros_like(visits)

    for t in range(days):
        if t == 0:
            p_bob = p_ann = np.full(runs, 0.5)
        else:
            previous = (run, history[:, t - 1, ANN], history[:, t - 1, BOB])
            p_bob = belief(bob_after[previous], visits[previous])
            p_ann = belief(ann_after[previous], visits[previous])

        ann = best_response(game, ann_payoff, p_bob, rng)
        bob = best_response(game, bob_payoff, p_ann, rng)
        history[:, t] = np.column_stack((ann, bob))

        # Count a transition only after observing what followed the previous pair.
        if t > 0:
            visits[previous] += 1
            ann_after[previous] += (ann == P)
            bob_after[previous] += (bob == P)

    return history


def write_beliefs():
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


def outcome_counts(history):
    """Count runs by their pattern over the last 20 days of the computer game."""
    ann = history[:, -WINDOW:, ANN]
    bob = history[:, -WINDOW:, BOB]
    ann_only = ((ann == P) & (bob == S)).all(axis=1)
    bob_only = ((ann == S) & (bob == P)).all(axis=1)
    # Exactly one player plays on each day, and the player changes every day.
    turns = (ann != bob).all(axis=1) & (ann[:, 1:] != ann[:, :-1]).all(axis=1)
    other = ~(ann_only | bob_only | turns)
    return ann_only.sum(), bob_only.sum(), turns.sum(), other.sum()


def write_outcomes():
    """Figure 2 uses seed 0. The remaining seeds repeat the same experiment."""
    rows = []
    for seed in range(101):
        # Match the paper's order on a single random stream for each seed.
        rng = np.random.default_rng(seed)
        for name, rule in [("ordinary", fictitious_play), ("Markov", markov_fictitious_play)]:
            history = rule(COMPUTER_GAME, rng)
            rows.append([seed, name, RUNS, *outcome_counts(history)])

    with (DATA / "final_outcomes.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["seed", "rule", "runs", "ann_only", "bob_only", "turns", "other"])
        writer.writerows(rows)


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    write_beliefs()
    write_outcomes()
