"""Alternative: functools.cache on an inner function, created anew in every call.

The cache is the transposition table. It belongs to the inner function, and a new
inner function is made in every call, so no call sees another call's values.
"""

import functools

from introai.games import CHANCE, Game

# ---------------------------------------------------------------------------------------
# Part A: answers for the exercise trees.
# ---------------------------------------------------------------------------------------

EXPECTIMINIMAX_VALUES: dict[str, float | None] = {
    "A": 4.2,
    "B": 3.5,
    "C": 4.2,
    "D": 3.8,
    "E": 3,
    "F": 4,
    "G": 1,
    "H": 5,
    "I": 2,
    "J": 8,
}

BEST_MOVE: str | None = "C"

SQUARED_BEST_MOVE: str | None = "B"


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def expectiminimax_search(game: Game, state) -> tuple[float, object]:
    """Expectiminimax whose inner function remembers its results with functools.cache."""
    player = game.to_move(state)

    @functools.cache
    def value(s):
        if game.is_terminal(s):
            return game.utility(s, player), None
        mover = game.to_move(s)
        if mover == CHANCE:
            return sum(
                game.probability(s, r) * value(game.result(s, r))[0] for r in game.actions(s)
            ), None
        options = [(value(game.result(s, a))[0], a) for a in game.actions(s)]
        best = (max if mover == player else min)(v for v, _ in options)
        return best, next(a for v, a in options if v == best)

    return value(state)
