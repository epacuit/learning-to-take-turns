# Taking turns in 16 games

![The percentage of runs that ended in turn-taking, with the same two players on the left and a new pair each round on the right.](output/games.png)

[Download the graph (PDF)](output/pdf/games.pdf) · [Published counts (CSV)](published.csv)

The graph plots the “Take turns” column of Tables II and III in Vanderschraaf and Skyrms, [*Learning to Take Turns*](https://doi.org/10.1023/A:1026046625024) (2003, Appendix 2, pp. 339–340). Each bar represents 10,000 runs of 500 rounds.

- **Left, Table II.** The same two players play every round. The authors call this *Markov fictitious play* (MFP).
- **Right, Table III.** A new pair plays each round. Each player sees all earlier rounds and brings their own initial beliefs. The authors call this *representative Markov fictitious play* (RMFP).

**Taking turns** means alternating between the game's two strict Nash equilibria. In the Computer Game, play settles into `(P,S), (S,P), (P,S), (S,P), …` or the reverse. In Stag Hunt, both players hunt stag one round and both hunt hare the next.

**Reproducibility note.** The authors describe the pattern but do not say how their program identified it in 500 rounds. We require uninterrupted alternation over the final 20 rounds. In the Computer Game with the same two players, we get 18.15% compared with the published 34.68%.

<details>
<summary>Our simulation and how we counted runs</summary>

![Our simulation results using uninterrupted alternation over the final 20 rounds.](output/rerun.png)

These two counts come from the **same 10,000 runs** of the Computer Game with the same two players.

| What we counted | Exact test | Runs |
| --- | --- | ---: |
| Taking turns (`turns`) | The two strict equilibria alternate every round from 481 through 500, starting with either one. | 1,815 (18.15%) |
| Any final change (`last_change`) | At least one player changes action between rounds 499 and 500. The first 498 rounds play no role. | 3,508 (35.08%) |

The graph above uses only the first count. The second includes all 1,815 of those runs plus 1,693 others. For example, one run ended `(S,S), (S,P), (P,P), (S,P)`. Ann changed her action in the last round, but she never played alone in those four rounds.

For a fixed pair, Proposition 2 says that once the two strict equilibria occur in the order `X,Y,X` or `Y,X,Y`, they alternate forever. Checking for either sequence anywhere in these runs gives the same 1,815 runs. Changing the test from 20 rounds to three therefore does not explain the gap in the Computer Game.

In [our data](results.csv), `s11`, `s12`, `s21` and `s22` count runs that repeated the indicated strict equilibrium for all 20 rounds. The `other` column counts runs that neither repeated an equilibrium nor took turns. These four counts plus `turns` and `other` sum to 10,000. The rows marked `neutral` use the starting beliefs from [Figure 2](../README.md) and are excluded from both graphs.

For each game in Table I, we choose the first action pair uniformly. For each row of a player's initial transition matrix, we divide four independent uniform draws by their sum. These are our choices. Following Appendix 2, each player gives their initial beliefs weight $10|Z|$, with $Z$ standard normal. Each new pair draws its own beliefs and weights.

</details>

Run `uv run replication/plot.py` from the repository root to redraw the graphs from the saved counts. To regenerate our simulation counts first, run `uv run replication/run.py`.
