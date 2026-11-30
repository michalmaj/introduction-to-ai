"""Mutant: a chance node takes the plain average of its outcomes, ignoring their probabilities.

Violated requirement: every outcome counts with its probability, game.probability(s, r).
Common mistake in the lesson: "A plain average".
"""

from introai.games import CHANCE, Game

CAUGHT_BY = ("test_values_on_chance_trees", "test_slippery_positions")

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
    """Expectiminimax whose chance nodes average their outcomes as if all were equally likely."""
    player = game.to_move(state)
    solved: dict = {}

    def value(s):
        if s not in solved:
            if game.is_terminal(s):
                solved[s] = game.utility(s, player), None
            elif game.to_move(s) == CHANCE:
                outcomes = game.actions(s)
                total = sum(value(game.result(s, r))[0] for r in outcomes)
                solved[s] = total / len(outcomes), None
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
