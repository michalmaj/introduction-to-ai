"""Alternative: three functions, MAX-VALUE, MIN-VALUE and CHANCE-VALUE, as in the textbook.

Each kind of node has its own function and the dispatcher picks one by
game.to_move(s). One dictionary, made anew in every call, remembers solved positions.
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
    """Expectiminimax written as in the textbook, with a transposition table."""
    player = game.to_move(state)
    solved: dict = {}

    def value(s):
        if s not in solved:
            if game.is_terminal(s):
                solved[s] = game.utility(s, player), None
            elif game.to_move(s) == CHANCE:
                solved[s] = chance_value(s), None
            elif game.to_move(s) == player:
                solved[s] = max_value(s)
            else:
                solved[s] = min_value(s)
        return solved[s]

    def max_value(s):
        v, move = -float("inf"), None
        for a in game.actions(s):
            v2 = value(game.result(s, a))[0]
            if v2 > v:
                v, move = v2, a
        return v, move

    def min_value(s):
        v, move = float("inf"), None
        for a in game.actions(s):
            v2 = value(game.result(s, a))[0]
            if v2 < v:
                v, move = v2, a
        return v, move

    def chance_value(s):
        return sum(game.probability(s, r) * value(game.result(s, r))[0] for r in game.actions(s))

    return value(state)
