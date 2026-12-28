# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5"]
# ///
"""Markov fictitious play for the second bar of Figure 2."""

import numpy as np

from common import DATA, DAYS, RUNS, SEEDS
from common import belief, best_response, markov_rng, outcome_counts, save_outcomes
from games import ANN, BOB, COMPUTER_GAME, P, ann_payoff, bob_payoff


def markov_fictitious_play(game, rng, runs, days):
    """Count only choices that followed the most recent action pair.

    Vanderschraaf and Skyrms (2003, p. 320), with one prior observation
    of each action after each possible pair.
    """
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
            ann_after[previous] += ann == P
            bob_after[previous] += bob == P

    return history


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)

    # Figure 2, second bar
    rows = []
    for seed in SEEDS:
        rng = markov_rng(seed, RUNS, DAYS)
        history = markov_fictitious_play(COMPUTER_GAME, rng, RUNS, DAYS)
        rows.append([seed, "Markov", RUNS, *outcome_counts(history)])
    save_outcomes("markov_outcomes.csv", rows)
