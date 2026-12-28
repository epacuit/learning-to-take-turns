# Learning to take turns

Simulation code for the computer game. Each script defines one learning rule and writes its own CSV files.

| Simulation code | [Figure 1. Fictitious play](figures/fictitious_play.pdf) | [Figure 2. Outcomes after 500 days](figures/final_outcomes.pdf) |
|---|---|---|
| [fictitious-play.py](fictitious-play.py) | [Daily actions and forecasts](data/fictitious_play.csv) | [Ordinary fictitious play (top bar)](data/ordinary_outcomes.csv) |
| [markov-fictitious-play.py](markov-fictitious-play.py) | — | [Markov fictitious play (bottom bar)](data/markov_outcomes.csv) |

[games.py](games.py) lists the payoffs. [common.py](common.py) contains the shared calculations.

Run the two simulations in either order, then draw the figures.

```sh
uv run fictitious-play.py
uv run markov-fictitious-play.py
uv run figures.py
```

The code implements the Markov learning rule exactly as stated in Peter Vanderschraaf and Brian Skyrms, [“Learning to Take Turns”](https://doi.org/10.1023/A:1026046625024), *Erkenntnis* 59 (2003), p. 320.

[Results for the 16 games in Appendix 2](replication/README.md)

---

ChatGPT Astra produced the code. I checked the code and verified its correctness.
