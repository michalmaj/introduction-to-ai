"""Lesson 3.7: expectimax, games with chance.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: compute the expectiminimax values of the exercise tree by hand and write them below.
Part B: implement expectiminimax_search().

Check your work from the repository root:

    uv run pytest modules/03_games_and_csp/07_expectimax
"""

from introai.games import CHANCE, Game

# ---------------------------------------------------------------------------------------
# Part A: compute it by hand.
# The trees are in the lesson, section "Your turn". Values are from MAX's point of view.
# ---------------------------------------------------------------------------------------

# The expectiminimax value of every inner node of the first exercise tree.
EXPECTIMINIMAX_VALUES: dict[str, float | None] = {
    "A": None,
    "B": None,
    "C": None,
    "D": None,
    "E": None,
    "F": None,
    "G": None,
    "H": None,
    "I": None,
    "J": None,
}

# The move MAX should make at the root A of the first tree: "B", "C" or "D".
BEST_MOVE: str | None = None

# The second tree with every leaf value squared: MAX's move at its root A, "B" or "C".
SQUARED_BEST_MOVE: str | None = None


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - use only game.to_move, game.actions, game.result, game.is_terminal, game.utility
#     and game.probability;
#   - at a chance node game.to_move(s) == CHANCE: nobody chooses there, game.actions(s)
#     lists the outcomes and game.probability(s, r) is the probability of outcome r;
#   - return (value, move): the expected value of `state` for the player to move there,
#     and the move that achieves it; when the game is already over, the move is None;
#   - `state` is always a state where a player moves, never a chance node;
#   - the test of the whole slippery game needs a transposition table (lesson 3.1):
#     a dictionary of positions already solved, made anew in every call.
# ---------------------------------------------------------------------------------------


def expectiminimax_search(game: Game, state) -> tuple[float, object]:
    """The best move for the player to move in ``state``, with its expected value."""
    raise NotImplementedError(
        "TODO: implement expectiminimax_search in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
