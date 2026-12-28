# Learning to take turns

Each day Ann and Bob choose whether to play on the computer (P) or sit out (S). Ann's action comes first in each pair. Under fictitious play, each player counts how often the other has played. Under Markov fictitious play, each counts only what followed earlier occurrences of yesterday's pair.

## Figure 1. Fictitious play

![Ann's forecast of Bob playing over 30 days for three pairs of initial beliefs.](output/png/fictitious_play.png)

The labels give each player's initial probability that the other plays. Day 0 shows the initial belief, which has the weight of two observations. On the gray path, the players alternate between playing together and sitting out together.

[Figure 1 (PDF)](output/pdf/fictitious_play.pdf) · [Daily actions and forecasts (CSV)](data/fictitious_play.csv)

## Figure 2. Outcomes after 500 days

![All ordinary runs repeated one equilibrium. In the Markov runs, 75.17% repeated one equilibrium and 24.83% took turns.](output/png/final_outcomes.png)

Each rule ran 10,000 times. Players start with one prior observation of each action, separately for each previous pair under the Markov rule. They break ties independently with fair coins. Taking turns means alternating between (P, S) and (S, P) throughout the final 20 days.

[Figure 2 (PDF)](output/pdf/final_outcomes.pdf) · [Outcome counts (CSV)](data/final_outcomes.csv)

Figure 2 uses seed 0. With seeds 1 through 100, the players took turns in 250,274 of 1,000,000 additional Markov runs (25.03%).

## Reproduce the figures

Run `uv run figures.py` to redraw both figures from the saved data. To regenerate the data first, run `uv run simulate.py`. Both scripts specify their dependencies inline.

The Markov rule follows Peter Vanderschraaf and Brian Skyrms (2003), “[Learning to Take Turns](https://doi.org/10.1023/A:1026046625024),” *Erkenntnis* 59, 311–347.

[See the graph of turn-taking in all 16 games from Appendix 2](replication/README.md).
