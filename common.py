"""Beliefs, best replies and outcome counts shared by both simulations."""

import csv
from pathlib import Path

import numpy as np

from games import ANN, BOB, P, S

DATA = Path(__file__).resolve().parent / "data"
RUNS = 10_000
DAYS = 500
WINDOW = 20
SEEDS = range(101)  # Figure 2 uses seed 0. Seeds 1–100 repeat the experiment.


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


def belief(count, total, q=0.5, weight=2):
    """Update the probability of an action seen `count` times in `total` observations.

    `q` is the prior probability and `weight` is the number of prior
    observations. The defaults give each action one prior observation.
    """
    return (count + weight * q) / (total + weight)


def markov_rng(seed, runs, days):
    """Start at the same point in the random sequence as the original Figure 2."""
    rng = np.random.default_rng(seed)
    # Ordinary play originally drew two tie-breaking coins per run per day
    # before Markov play began. One PCG64 step supplies both coin draws.
    rng.bit_generator.advance(runs * days)
    return rng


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


def save_outcomes(filename, rows):
    """Write one row of Figure 2 counts per seed."""
    with (DATA / filename).open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["seed", "rule", "runs", "ann_only", "bob_only", "turns", "other"])
        writer.writerows(rows)
