"""Game trees and positions used in lessons, exercises and tests.

``worked_tree`` is traced step by step in the lessons. ``minimax_exercise`` and
``alpha_beta_exercise`` are the trees students work through by hand, so their
values and traces must never appear in lesson pages (see ``GAME_EXERCISES``).
The trees with chance nodes of lesson 3.7 are in ``CHANCE_EXAMPLES`` and the
MCTS trees of lesson 3.8 in ``MCTS_EXAMPLES``.
"""

from __future__ import annotations

import random
from collections.abc import Callable

from introai.games.core import CHANCE
from introai.games.mcts import Node, tree_from_stats
from introai.games.trees import ChanceTree, GameTree


def _tree(spec, evaluations=None) -> GameTree:
    """Build a tree from nested ``(name, value)`` and ``(name, [children])`` pairs."""
    children: dict[str, list[str]] = {}
    leaves: dict[str, float] = {}

    def walk(name, sub):
        if isinstance(sub, list):
            children[name] = [child for child, _ in sub]
            for child, grandchildren in sub:
                walk(child, grandchildren)
        else:
            leaves[name] = sub

    walk(*spec)
    return GameTree(children, leaves, spec[0], evaluations)


def worked_tree() -> GameTree:
    """Two moves deep, three choices each: traced in the lessons on minimax and alpha-beta."""
    return _tree(
        (
            "A",
            [
                ("B", [("B1", 4), ("B2", 9), ("B3", 6)]),
                ("C", [("C1", 2), ("C2", 7), ("C3", 1)]),
                ("D", [("D1", 5), ("D2", 3), ("D3", 8)]),
            ],
        )
    )


def minimax_exercise() -> GameTree:
    """The tree students solve by hand in lesson 3.1, Part A."""
    return _tree(
        (
            "A",
            [
                ("B", [("D", [("H", 3), ("I", 7)]), ("E", [("J", 5), ("K", 1)])]),
                ("C", [("F", [("L", 2), ("M", 6)]), ("G", [("N", 9), ("O", 4)])]),
            ],
        )
    )


def alpha_beta_exercise() -> GameTree:
    """The tree students prune by hand in lesson 3.2, Part A."""
    return _tree(
        (
            "A",
            [
                ("B", [("E", [("K", 3), ("L", 6)]), ("F", [("M", 7), ("N", 2)])]),
                ("C", [("G", [("O", 5), ("P", 8)]), ("H", [("Q", 1), ("R", 4)])]),
                ("D", [("I", [("S", 2), ("T", 1)]), ("J", [("U", 9), ("V", 6)])]),
            ],
        )
    )


def ties_tree() -> GameTree:
    """Equal values: alpha-beta with ``>=`` prunes C2, with ``>`` it prunes nothing."""
    return _tree(("A", [("B", [("B1", 3), ("B2", 5)]), ("C", [("C1", 3), ("C2", 9)])]))


def evaluation_tree() -> GameTree:
    """The worked tree with estimates of B, C and D that mislead a one-move search."""
    tree = worked_tree()
    tree.evaluations = {"B": 5, "C": 2, "D": 6}
    return tree


def cutoff_tree() -> GameTree:
    """Three moves deep, with an estimate at every inner node.

    Searches cut off at depth 1, 2 and 3 all return different values.
    """
    return _tree(
        (
            "A",
            [
                ("B", [("D", [("H", 5), ("I", 1)]), ("E", [("J", 8), ("K", 6)])]),
                ("C", [("F", [("L", 3), ("M", 2)]), ("G", [("N", 9), ("O", 7)])]),
            ],
        ),
        evaluations={"A": 4, "B": 6, "C": 3, "D": 2, "E": 7, "F": 5, "G": 4},
    )


def random_game_tree(branching: int, depth: int, seed: int) -> GameTree:
    """A full tree whose leaf values are 1, 2, ..., branching**depth in a random order.

    Nodes are named by their path: ``"r"``, ``"r.0"``, ``"r.0.2"``, ... All leaf
    values differ, so no two moves ever tie.
    """
    rng = random.Random(seed)
    values = list(range(1, branching**depth + 1))
    rng.shuffle(values)
    children: dict[str, list[str]] = {}
    level = ["r"]
    for _ in range(depth):
        next_level = []
        for node in level:
            children[node] = [f"{node}.{i}" for i in range(branching)]
            next_level += children[node]
        level = next_level
    return GameTree(children, dict(zip(level, values, strict=True)), "r")


def tree_evaluation(game: GameTree, state: str, player: str) -> float:
    """The estimate stored in a tree for an inner node, negated for MIN."""
    if game.is_terminal(state):
        raise ValueError(
            f"{state!r} is a leaf: a terminal state gets its utility, not an evaluation"
        )
    if not game.evaluations or state not in game.evaluations:
        raise ValueError(f"this tree has no evaluation for {state!r}")
    value = game.evaluations[state]
    return value if player == "MAX" else -value


def _chance_tree(spec) -> ChanceTree:
    """Build a chance tree from nested ``(name, kind, children)`` and ``(name, value)``.

    The children of a ``CHANCE`` node are ``(probability, child)`` pairs.
    """
    children: dict[str, list[str]] = {}
    leaves: dict[str, float] = {}
    kinds: dict[str, str] = {}
    probabilities: dict[str, float] = {}

    def walk(node):
        if len(node) == 2:
            name, value = node
            leaves[name] = value
            return name
        name, kind, kids = node
        kinds[name] = kind
        names = []
        for kid in kids:
            if kind == CHANCE:
                probability, kid = kid
                probabilities[kid[0]] = probability
            names.append(walk(kid))
        children[name] = names
        return name

    walk(spec)
    return ChanceTree(children, leaves, spec[0], kinds, probabilities)


def _min(name, *values):
    return (name, "MIN", [(f"{name}{i}", v) for i, v in enumerate(values, 1)])


def worked_chance_tree() -> ChanceTree:
    """MAX chooses between two chance nodes above MIN nodes: traced in lesson 3.7."""
    return _chance_tree(
        (
            "A",
            "MAX",
            [
                ("B", CHANCE, [(0.5, _min("D", 2, 4)), (0.5, _min("E", 7, 3))]),
                ("C", CHANCE, [(0.25, _min("F", 1, 6)), (0.75, _min("G", 5, 4))]),
            ],
        )
    )


def expectimax_exercise() -> ChanceTree:
    """The tree students solve by hand in lesson 3.7, Part A."""
    return _chance_tree(
        (
            "A",
            "MAX",
            [
                ("B", CHANCE, [(0.5, _min("E", 3, 8)), (0.5, _min("F", 6, 4))]),
                ("C", CHANCE, [(0.2, _min("G", 9, 1)), (0.8, _min("H", 5, 7))]),
                ("D", CHANCE, [(0.7, _min("I", 2, 6)), (0.3, _min("J", 8, 9))]),
            ],
        )
    )


def scale_exercise() -> ChanceTree:
    """Two chance nodes over leaves: squaring the leaves changes expectimax's choice (3.7)."""
    return _chance_tree(
        (
            "A",
            "MAX",
            [
                ("B", CHANCE, [(0.5, ("B1", 2)), (0.5, ("B2", 8))]),
                ("C", CHANCE, [(0.5, ("C1", 5)), (0.5, ("C2", 6))]),
            ],
        )
    )


def squared_leaves(tree: ChanceTree) -> ChanceTree:
    """The same tree with every leaf value squared."""
    squared = tree.subtree(tree.initial)
    squared.leaves = {name: value**2 for name, value in tree.leaves.items()}
    return squared


def random_chance_tree(branching: int, depth: int, seed: int) -> ChanceTree:
    """A full tree whose levels are MAX, CHANCE, MIN, CHANCE, MAX, ... from the root.

    Nodes are named by their path, as in ``random_game_tree``. The leaf values
    are 1, 2, ..., branching**depth in a random order, and the probabilities
    below each chance node are tenths drawn from the seed (so ``branching`` is
    at most 10).
    """
    if not 1 <= branching <= 10:
        raise ValueError("probabilities in tenths need between 1 and 10 children per node")
    rng = random.Random(seed)
    values = list(range(1, branching**depth + 1))
    rng.shuffle(values)
    level_kinds = ["MAX", CHANCE, "MIN", CHANCE]
    children: dict[str, list[str]] = {}
    kinds: dict[str, str] = {}
    probabilities: dict[str, float] = {}
    level = ["r"]
    for d in range(depth):
        next_level = []
        for node in level:
            kinds[node] = level_kinds[d % 4]
            children[node] = [f"{node}.{i}" for i in range(branching)]
            if kinds[node] == CHANCE:
                cuts = sorted(rng.sample(range(1, 10), branching - 1))
                tenths = [b - a for a, b in zip([0, *cuts], [*cuts, 10], strict=True)]
                for child, t in zip(children[node], tenths, strict=True):
                    probabilities[child] = t / 10
            next_level += children[node]
        level = next_level
    return ChanceTree(children, dict(zip(level, values, strict=True)), "r", kinds, probabilities)


def _mcts_game(leaves: dict[str, float]) -> GameTree:
    """The shape of both MCTS trees: A → B, C, D, each with two children over two leaves."""
    middle = {"B": "EF", "C": "GH", "D": "IJ"}
    below = dict(zip("EFGHIJ", ["KL", "MN", "OP", "QR", "ST", "UV"], strict=True))
    spec = (
        "A",
        [
            (m, [(n, [(leaf, leaves[leaf]) for leaf in below[n]]) for n in kids])
            for m, kids in middle.items()
        ],
    )
    return _tree(spec)


def mcts_worked() -> tuple[GameTree, Node]:
    """The MCTS tree traced in lesson 3.8: after 10 playouts, before the 11th.

    The leaf values agree with the statistics: they are where the earlier
    playouts could have ended.
    """
    game = _mcts_game(dict(K=0, L=1, M=1, N=-1, O=-1, P=1, Q=-1, R=0, S=-1, T=0, U=1, V=-1))
    stats = {
        "B": (3, 4),
        "E": (0, 1),
        "F": (0, 2),
        "M": (1, 1),
        "C": (1, 3),
        "G": (1, 1),
        "H": (1, 1),
        "D": (1, 3),
        "I": (1, 1),
        "J": (0, 1),
    }
    return game, tree_from_stats(game, 10, stats)


def mcts_exercise() -> tuple[GameTree, Node]:
    """The MCTS tree students work through by hand in lesson 3.8, Part A.

    Only the root's children and the subtree of D carry statistics; the
    subtrees of B and C are left out of the exercise.
    """
    game = _mcts_game(dict(K=1, L=1, M=0, N=-1, O=-1, P=0, Q=1, R=-1, S=1, T=-1, U=1, V=0))
    stats = {"B": (6, 8), "C": (2, 5), "D": (1, 3), "I": (1, 1), "J": (0, 1)}
    return game, tree_from_stats(game, 16, stats)


TIC_TAC_TOE_POSITIONS: dict[str, tuple[str, ...]] = {
    "win_now": ("X.X", "OO.", "..."),
    "block": ("X..", ".OX", ".O."),
    "fork": ("XO.", ".X.", "..O"),
    "o_to_move": (".X.", ".O.", ".X."),
    "draw": ("X..", ".O.", "..."),
}
"""Tic-tac-toe positions the tests search (X to move, except in ``o_to_move``)."""

MCTS_POSITIONS: dict[str, tuple[str, ...]] = {
    "o_stops_a_fork": ("O.X", "...", ".X."),
    "o_blocks_a_row": ("..O", ".XX", "..."),
    "x_blocks_a_row": (".X.", "OO.", "..X"),
    "block": TIC_TAC_TOE_POSITIONS["block"],
}
"""Tic-tac-toe positions with one move that does not lose: the tests of MCTS (lesson 3.8)."""

GAME_EXAMPLES: dict[str, Callable[[], GameTree]] = {
    "worked_tree": worked_tree,
    "minimax_exercise": minimax_exercise,
    "alpha_beta_exercise": alpha_beta_exercise,
    "ties_tree": ties_tree,
    "evaluation_tree": evaluation_tree,
    "cutoff_tree": cutoff_tree,
}

CHANCE_EXAMPLES: dict[str, Callable[[], ChanceTree]] = {
    "worked_chance_tree": worked_chance_tree,
    "expectimax_exercise": expectimax_exercise,
    "scale_exercise": scale_exercise,
}
"""Trees with chance nodes (lesson 3.7), kept apart so ``GAME_EXAMPLES`` holds ``GameTree``s."""

MCTS_EXAMPLES: dict[str, Callable[[], tuple[GameTree, Node]]] = {
    "mcts_worked": mcts_worked,
    "mcts_exercise": mcts_exercise,
}
"""MCTS trees with statistics (lesson 3.8): each function returns ``(game, root)``."""

GAME_EXERCISES: frozenset[str] = frozenset(
    {
        "minimax_exercise",
        "alpha_beta_exercise",
        "expectimax_exercise",
        "scale_exercise",
        "mcts_exercise",
    }
)
"""Trees students solve by hand: lesson pages must not show their values or traces."""
