"""Mutant: every node gets the reward of the player to move at the root.

Violated requirement: a node's total counts the rewards of the player who moved into it.
Common mistake in the lesson: "Every reward for the root player".
"""

import math
import random

from introai.games import Game
from introai.games.mcts import Node

CAUGHT_BY = ("test_backpropagate_win_draw_loss", "test_mcts_finds_the_only_good_move")

# ---------------------------------------------------------------------------------------
# Part A: answers for the exercise tree.
# ---------------------------------------------------------------------------------------

UCB_AT_ROOT: dict[str, float | None] = {"B": 1.58, "C": 1.45, "D": 1.69}

SELECTED_PATH: list[str] | None = ["A", "D", "I"]

STATS_AFTER: dict[str, tuple[float, int]] | None = {
    "B": (6, 8),
    "C": (2, 5),
    "D": (2, 4),
    "I": (1, 2),
    "J": (0, 1),
    "S": (1, 1),
}


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def ucb1(node: Node, c: float = math.sqrt(2)) -> float:
    """UCB1 of a visited node that has a parent."""
    exploitation = node.total / node.visits
    exploration = c * math.sqrt(math.log(node.parent.visits) / node.visits)
    return exploitation + exploration


def select(node: Node, c: float = math.sqrt(2)) -> Node:
    """SELECT: from ``node`` go down by the largest UCB1 to a node worth expanding."""
    while not node.untried and node.children:
        node = max(node.children, key=lambda child: ucb1(child, c))
    return node


def expand(game: Game, node: Node) -> Node:
    """EXPAND: add the child of one untried move and return it; a terminal node stays."""
    if not node.untried:
        return node
    move = node.untried.pop(0)
    child = Node(game, game.result(node.state, move), parent=node, move=move)
    node.children.append(child)
    return child


def simulate(game: Game, state, rng: random.Random):
    """SIMULATE: play random moves chosen with ``rng`` until the game ends; return that state."""
    while not game.is_terminal(state):
        state = game.result(state, rng.choice(game.actions(state)))
    return state


def backpropagate(game: Game, node: Node, terminal) -> None:
    """BACK-PROPAGATE: count the playout that ended in ``terminal`` on the way to the root."""
    root = node
    while root.parent is not None:
        root = root.parent
    me = game.to_move(root.state)
    while node is not None:
        node.visits += 1
        if node.parent is not None:
            node.total += (game.utility(terminal, me) + 1) / 2  # always the root player's view
        node = node.parent


def mcts_search(game: Game, state, iterations: int, seed: int, c: float = math.sqrt(2)):
    """Monte Carlo tree search from ``state``; return (move, root)."""
    rng = random.Random(seed)
    root = Node(game, state)
    for _ in range(iterations):
        leaf = select(root, c)
        child = expand(game, leaf)
        terminal = simulate(game, child.state, rng)
        backpropagate(game, child, terminal)
    if not root.children:
        return None, root
    best = max(root.children, key=lambda child: child.visits)
    return best.move, root
