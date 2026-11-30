"""Mutant: a maximizing flag is flipped at every level, the chance levels too.

Violated requirement: after a chance node the player who moved before it is still not
to move: the turn passes once per move, not once per level of the tree.
Common mistake in the lesson: "The turn flips at a chance node".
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
    """Expectiminimax that decides who moves by depth parity, counting chance levels."""
    player = game.to_move(state)
    solved: dict = {}

    def value(s, maximizing):
        key = (s, maximizing)
        if key not in solved:
            if game.is_terminal(s):
                solved[key] = game.utility(s, player), None
            elif game.to_move(s) == CHANCE:
                expected = sum(
                    game.probability(s, r) * value(game.result(s, r), not maximizing)[0]
                    for r in game.actions(s)
                )
                solved[key] = expected, None
            else:
                best, move = None, None
                for a in game.actions(s):
                    v = value(game.result(s, a), not maximizing)[0]
                    if best is None or (v > best if maximizing else v < best):
                        best, move = v, a
                solved[key] = best, move
        return solved[key]

    return value(state, True)
