"""Mutant: the transposition table lives at module level and survives between calls.

Violated requirement: each search starts with an empty table; values remembered from
another game (another p) or for the other player are wrong in this one.
Common mistake in the lesson: "A table shared between calls".
"""

from introai.games import CHANCE, Game

CAUGHT_BY = ("test_table_is_new_for_every_call",)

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


_SOLVED: dict = {}  # shared by every call: the bug


def expectiminimax_search(game: Game, state) -> tuple[float, object]:
    """Expectiminimax with a transposition table made once, when the module is imported."""
    player = game.to_move(state)

    def value(s):
        if s not in _SOLVED:
            if game.is_terminal(s):
                _SOLVED[s] = game.utility(s, player), None
            elif game.to_move(s) == CHANCE:
                expected = sum(
                    game.probability(s, r) * value(game.result(s, r))[0] for r in game.actions(s)
                )
                _SOLVED[s] = expected, None
            else:
                maximizing = game.to_move(s) == player
                best, move = None, None
                for a in game.actions(s):
                    v = value(game.result(s, a))[0]
                    if best is None or (v > best if maximizing else v < best):
                        best, move = v, a
                _SOLVED[s] = best, move
        return _SOLVED[s]

    return value(state)
