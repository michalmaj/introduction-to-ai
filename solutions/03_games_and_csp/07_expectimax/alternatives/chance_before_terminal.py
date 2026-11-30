"""Alternative: the chance case is checked before the terminal test.

A chance node is never terminal, so the order of the two tests does not matter:
every game with chance must say CHANCE only where the game goes on.
"""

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
    """The best move for the player to move in ``state``, with its expected value."""
    player = game.to_move(state)
    solved: dict = {}  # the transposition table: made anew in every call

    def value(s):
        if s in solved:
            return solved[s]
        if game.to_move(s) == CHANCE:  # asked before is_terminal: a chance node never ends
            expected = sum(
                game.probability(s, r) * value(game.result(s, r))[0] for r in game.actions(s)
            )
            result = expected, None
        elif game.is_terminal(s):
            result = game.utility(s, player), None
        else:
            maximizing = game.to_move(s) == player
            best, move = None, None
            for a in game.actions(s):
                v = value(game.result(s, a))[0]
                if best is None or (v > best if maximizing else v < best):
                    best, move = v, a
            result = best, move
        solved[s] = result
        return result

    return value(state)
