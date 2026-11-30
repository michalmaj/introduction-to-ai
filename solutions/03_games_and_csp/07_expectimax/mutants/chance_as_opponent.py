"""Mutant: a chance node is treated as the opponent, so it takes the worst outcome.

Violated requirement: a chance node is worth the expected value of its outcomes.
Common mistake in the lesson: "Chance as an opponent".
"""

from introai.games import Game

CAUGHT_BY = ("test_values_on_chance_trees",)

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
    """Minimax with chance nodes in it: every node that is not the player's minimises."""
    player = game.to_move(state)
    solved: dict = {}

    def value(s):
        if s not in solved:
            if game.is_terminal(s):
                solved[s] = game.utility(s, player), None
            else:
                maximizing = game.to_move(s) == player
                best, move = None, None
                for a in game.actions(s):
                    v = value(game.result(s, a))[0]
                    if best is None or (v > best if maximizing else v < best):
                        best, move = v, a
                solved[s] = best, move
        return solved[s]

    return value(state)
