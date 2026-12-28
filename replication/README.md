# Taking turns in 16 games

Simulation code for Appendix 2 of Vanderschraaf and Skyrms (2003), [“Learning to Take Turns”](https://doi.org/10.1023/A:1026046625024). The code implements the learning rules exactly as stated on pp. 320 and 324.

- [Published results from Tables II and III](../figures/games_published.pdf) · [Data](published.csv)
- [Simulation results](../figures/games_simulated.pdf) · [Data](results.csv)

On the left, the same pair plays all 500 rounds (`MFP`). On the right, a new pair plays each round and sees all earlier play (`RMFP`). The `neutral` rows use one prior observation of each action, as in [Figure 2](../figures/final_outcomes.pdf).

From the repository root, run `uv run replication/run.py` to generate the simulation data and `uv run replication/plot.py` to draw both graphs.

**Note.** The paper does not specify how the authors tested for turn-taking. The simulation counts a run only if the two strict equilibria alternate throughout rounds 481–500. The separate `last_change` column counts any change between rounds 499 and 500.
