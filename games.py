"""Payoffs for the computer game and the other games in Appendix 2."""

ANN, BOB = 0, 1  # Ann chooses the row and Bob chooses the column.
S1, S2 = 0, 1
S, P = S1, S2  # In the computer game the actions are sit out and play.


def game(s11, s12, s21, s22):
    """List payoff pairs row by row, with Ann's payoff first in each pair."""
    return {
        (S1, S1): s11,
        (S1, S2): s12,
        (S2, S1): s21,
        (S2, S2): s22,
    }


COMPUTER_GAME = game(
    (1, 1),
    (2, 3),  # Ann sits out
    (3, 2),
    (0, 0),  # Ann plays
)


def ann_payoff(game, own, other):
    return game[own, other][ANN]


def bob_payoff(game, own, other):
    return game[other, own][BOB]


# Vanderschraaf and Skyrms (2003), Appendix 2, Table I, pp. 337–338.
GAMES = {
    "Computer Game": COMPUTER_GAME,
    "Battle of the Sexes I": game((2, 1), (0, 0), (0, 0), (1, 2)),
    "Battle of the Sexes II": game((3, 1), (0, 0), (0, 0), (1, 3)),
    "Battle of the Sexes III": game((5, 1), (0, 0), (0, 0), (1, 5)),
    "Telephone Tag I": game((0, 0), (2, 1), (1, 2), (0, 0)),
    "Telephone Tag II": game((0, 0), (3, 1), (1, 3), (0, 0)),
    "Telephone Tag III": game((0, 0), (5, 1), (1, 5), (0, 0)),
    "Chicken I": game((6, 6), (2, 7), (7, 2), (0, 0)),
    "Chicken II": game((3, 3), (2, 4), (4, 2), (0, 0)),
    "Chicken III": game((0, 0), (2, 3), (3, 2), (-10, -10)),
    "Pickup": game((4, 4), (4, 5), (5, 4), (0, 0)),
    "Stag Hunt": game((2, 2), (0, 1), (1, 0), (1, 1)),
    "Winding Road": game((1, 1), (0, 0), (0, 0), (1, 1)),
    "Intersection": game((0, 0), (1, 1), (1, 1), (0, 0)),
    "Battle of the Sexes IV": game((3, 1), (0, 0), (0, 0), (1, 4)),
    "Chicken IV": game((6, 6), (2, 7), (8, 2), (0, 0)),
}
