"""Mutant: correct expectiminimax without a transposition table.

Violated requirement: the whole slippery game must be solved within the test's limit,
which takes remembering the positions already solved.
Common mistake in the lesson: "No transposition table".
"""

from introai.games import CHANCE, Game

CAUGHT_BY = ("test_whole_game",)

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
    """Expectiminimax that solves every position again each time it reaches it."""
    player = game.to_move(state)

    def value(s):
        if game.is_terminal(s):
            return game.utility(s, player), None
        if game.to_move(s) == CHANCE:
            expected = sum(
                game.probability(s, r) * value(game.result(s, r))[0] for r in game.actions(s)
            )
            return expected, None
        maximizing = game.to_move(s) == player
        best, move = None, None
        for a in game.actions(s):
            v = value(game.result(s, a))[0]
            if best is None or (v > best if maximizing else v < best):
                best, move = v, a
        return best, move

    return value(state)
