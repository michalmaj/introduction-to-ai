"""Lesson 3.8: Monte Carlo tree search.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: follow one iteration of MCTS on the exercise tree by hand and write the results below.
Part B: implement ucb1, select, expand, simulate, backpropagate and mcts_search.

Check your work from the repository root:

    uv run pytest modules/03_games_and_csp/08_mcts
"""

import math
import random

from introai.games import Game
from introai.games.mcts import Node

# ---------------------------------------------------------------------------------------
# Part A: compute it by hand.
# The tree is in the lesson, section "Your turn". Statistics are written total/visits.
# ---------------------------------------------------------------------------------------

# UCB1 of the root's children, with c = √2, rounded to two decimals.
UCB_AT_ROOT: dict[str, float | None] = {"B": None, "C": None, "D": None}

# The nodes SELECT passes through, from the root to the node where it stops,
# for example ["A", "B", "E"].
SELECTED_PATH: list[str] | None = None

# (total, visits) of every node below the root after the iteration has been
# backpropagated, keyed by the node's name: the drawn nodes B, C, D, I and J, and the
# node EXPAND adds, for example {"B": (6, 8), ...}.
STATS_AFTER: dict[str, tuple[float, int]] | None = None


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a Node (from introai.games.mcts) has state, parent, move, children, untried
#     (the moves not expanded yet), visits (N) and total (U);
#   - U counts the rewards of the player who made the move into the node, that is the
#     player to move at its parent: 1 for a win, 0.5 for a draw, 0 for a loss;
#   - use only the game's methods and the random.Random you are given: no other randomness;
#   - mcts_search makes random.Random(seed) once and passes it to simulate.
# ---------------------------------------------------------------------------------------


def ucb1(node: Node, c: float = math.sqrt(2)) -> float:
    """UCB1(n) = U(n)/N(n) + c·√(ln N(parent) / N(n)) of a visited node that has a parent."""
    raise NotImplementedError(
        "TODO: implement ucb1 in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def select(node: Node, c: float = math.sqrt(2)) -> Node:
    """SELECT: while ``node`` has no untried moves and has children, go to the child with
    the largest UCB1; return the node where you stop."""
    raise NotImplementedError(
        "TODO: implement select in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def expand(game: Game, node: Node) -> Node:
    """EXPAND: take one untried move of ``node``, add its child and return the child.

    A node with no untried moves is terminal: return it unchanged.
    """
    raise NotImplementedError(
        "TODO: implement expand in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def simulate(game: Game, state, rng: random.Random):
    """SIMULATE: from ``state`` play moves chosen uniformly at random with ``rng`` until the
    game ends; return the terminal state."""
    raise NotImplementedError(
        "TODO: implement simulate in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def backpropagate(game: Game, node: Node, terminal) -> None:
    """BACK-PROPAGATE: from ``node`` up to the root add 1 to visits and, except at the
    root, the reward in ``terminal`` of the player who moved into the node to total."""
    raise NotImplementedError(
        "TODO: implement backpropagate in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def mcts_search(game: Game, state, iterations: int, seed: int, c: float = math.sqrt(2)):
    """Run ``iterations`` iterations of MCTS from ``state`` with random.Random(seed).

    Pass ``c`` on to select, so that it is the constant UCB1 uses.

    Return (move, root): the move to the root's child with the most visits (None when
    the game is over) and the root of the tree you grew.
    """
    raise NotImplementedError(
        "TODO: implement mcts_search in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
