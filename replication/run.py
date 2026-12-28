# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5"]
# ///
"""Test the 16 games in Vanderschraaf and Skyrms (2003), Appendix 2."""

import csv
from itertools import product
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import belief, best_response, markov_rng
from games import GAMES, S1, S2, ann_payoff, bob_payoff

RUNS, ROUNDS, WINDOW = 10_000, 500, 20
PROFILES = list(product([S1, S2], repeat=2))  # s11, s12, s21, s22


def transition_priors(rng, shape):
    """Draw and normalize four uniform weights for each row of each player's matrix.

    Appendix 2 specifies uniform draws but leaves the normalization open.
    Only the opponent's marginal probability of s2 enters a best reply.
    For player 1 sum s12 and s22. For player 2 sum s21 and s22.
    """
    first = rng.random((*shape, 4))
    second = rng.random((*shape, 4))
    p_col = (first[..., 1] + first[..., 3]) / first.sum(axis=-1)
    p_row = (second[..., 2] + second[..., 3]) / second.sum(axis=-1)
    return p_col, p_row


def neutral_reply(game, payoff, count, total, rng):
    """With one prior observation of each action, compare integer payoff totals.

    Dividing first can round mathematically equal payoffs differently at 1/3.
    Both expected payoffs have the same denominator, so it cancels.
    """
    n1, n2 = total - count + 1, count + 1
    value1 = n1 * payoff(game, S1, S1) + n2 * payoff(game, S1, S2)
    value2 = n1 * payoff(game, S2, S1) + n2 * payoff(game, S2, S2)
    coin = rng.choice([S1, S2], size=count.shape)
    return np.where(value1 == value2, coin, np.where(value2 > value1, S2, S1))


def play(game, rng, rule, runs=RUNS, rounds=ROUNDS):
    """MFP keeps each player's prior and weight. RMFP draws new ones each round."""
    if rule not in ("MFP", "RMFP", "neutral"):
        raise ValueError("Use MFP, RMFP or neutral.")
    history = np.empty((runs, rounds, 2), dtype=np.int8)
    if rule == "neutral":
        zeros = np.zeros(runs, dtype=int)
        history[:, 0, 0] = neutral_reply(game, ann_payoff, zeros, zeros, rng)
        history[:, 0, 1] = neutral_reply(game, bob_payoff, zeros, zeros, rng)
    else:
        # Appendix 2 does not specify an opening. Give all four profiles equal chances.
        history[:, 0] = rng.integers(2, size=(runs, 2))
    index = np.arange(runs)
    visits = np.zeros((runs, 4), dtype=int)
    row_after = np.zeros_like(visits)
    col_after = np.zeros_like(visits)

    if rule == "MFP":
        col_priors, row_priors = transition_priors(rng, (runs, 4))
        w1, w2 = 10 * np.abs(rng.standard_normal((2, runs)))

    for t in range(1, rounds):
        a, b = history[:, t - 1].T
        previous = (index, 2 * a + b)
        n = visits[previous]  # completed transitions from the previous profile
        if rule == "neutral":
            row = neutral_reply(game, ann_payoff, col_after[previous], n, rng)
            col = neutral_reply(game, bob_payoff, row_after[previous], n, rng)
        else:
            if rule == "RMFP":
                # Fresh players see the same history. Only the current row is needed.
                q_col, q_row = transition_priors(rng, (runs,))
                w1, w2 = 10 * np.abs(rng.standard_normal((2, runs)))
            else:
                q_col, q_row = col_priors[previous], row_priors[previous]

            # Vanderschraaf and Skyrms (2003), pp. 320 and 324.
            p_col = belief(col_after[previous], n, q_col, w1)
            p_row = belief(row_after[previous], n, q_row, w2)
            row = best_response(game, ann_payoff, p_col, rng)
            col = best_response(game, bob_payoff, p_row, rng)
        history[:, t, 0], history[:, t, 1] = row, col

        visits[previous] += 1
        row_after[previous] += (row == S2)
        col_after[previous] += (col == S2)

    return history


def strict_equilibria(game):
    """Check both players' payoffs against a unilateral switch."""
    return [(a, b) for a, b in PROFILES
            if game[a, b][0] > game[1 - a, b][0] and game[a, b][1] > game[a, 1 - b][1]]


def classify(game, history, window=WINDOW):
    """Count a run as taking turns if its last 'window' rounds alternate X,Y,X,Y,... or Y,X,Y,X,...

    X and Y are the game's two strict equilibria. The default is 20 rounds.
    Separately, last_change counts any difference between the last two action
    pairs, even if neither pair is an equilibrium.
    """
    if not 2 <= window <= history.shape[1]:
        raise ValueError("The window must span at least two rounds and fit the history.")
    x, y = strict_equilibria(game)
    last = history[:, -window:]
    at_x = (last == x).all(axis=2)
    at_y = (last == y).all(axis=2)
    fixed = {x: at_x.all(axis=1).sum(), y: at_y.all(axis=1).sum()}
    turns = (at_x | at_y).all(axis=1) & (at_x[:, 1:] != at_x[:, :-1]).all(axis=1)
    other = len(history) - sum(fixed.values()) - turns.sum()
    # This diagnostic overlaps the outcome counts and is never added to them.
    changed = (last[:, -1] != last[:, -2]).any(axis=1)
    return [fixed.get(pair, 0) for pair in PROFILES] + [turns.sum(), other, changed.sum()]


def main():
    rows = []
    for number, (name, game) in enumerate(GAMES.items(), start=1):
        for model, rule in enumerate(["MFP", "RMFP"]):
            rng = np.random.default_rng([0, number, model])
            history = play(game, rng, rule)
            rows.append([number, name, rule, *classify(game, history)])

        # Use the same neutral prior and random draws as the Markov bar in Figure 2.
        rng = markov_rng(0, RUNS, ROUNDS)
        history = play(game, rng, "neutral")
        rows.append([number, name, "neutral", *classify(game, history)])
        print(f"{number:2}. {name}")

    with (HERE / "results.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["id", "game", "rule", "s11", "s12", "s21", "s22",
                         "turns", "other", "last_change"])
        writer.writerows(rows)


if __name__ == "__main__":
    main()
