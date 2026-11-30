"""The search tree of Monte Carlo tree search (lesson 3.8): data only, no search.

A ``Node`` holds a state of the game and the statistics of the playouts that
went through it:

- ``visits`` is N(n), the number of playouts through the node;
- ``total`` is U(n), the sum of their rewards for the player who made the move
  into the node, that is the player to move at the parent. A win is worth 1,
  a draw 0.5 and a loss 0. The root's ``total`` is not used.

``untried`` lists the moves whose children have not been added yet, in
``actions`` order; ``children`` lists the children added so far.
"""

from __future__ import annotations

from collections.abc import Mapping

from introai.games.core import Action, Game, State


class Node:
    """A node of the MCTS tree."""

    def __init__(
        self, game: Game, state: State, parent: Node | None = None, move: Action | None = None
    ) -> None:
        self.state = state
        self.parent = parent
        self.move = move
        """The move that led from the parent to this node (``None`` at the root)."""
        self.children: list[Node] = []
        self.untried: list[Action] = [] if game.is_terminal(state) else list(game.actions(state))
        self.visits = 0
        self.total = 0.0

    def __repr__(self) -> str:
        return f"Node({self.move!r}, {self.total:g}/{self.visits})"


def tree_from_stats(game: Game, root_visits: int, stats: Mapping[State, tuple[float, int]]) -> Node:
    """An MCTS tree with given statistics, for exercises and drawings.

    The root is ``game.initial`` with ``root_visits`` visits. A state reachable
    from an added node by one move becomes an added child, in ``actions``
    order, when it is in ``stats`` as ``(total, visits)``; the other moves stay
    untried.
    """
    root = Node(game, game.initial)
    root.visits = root_visits

    def grow(node: Node) -> None:
        for move in list(node.untried):
            state = game.result(node.state, move)
            if state in stats:
                kid = Node(game, state, parent=node, move=move)
                kid.total, kid.visits = stats[state]
                node.untried.remove(move)
                node.children.append(kid)
                grow(kid)

    grow(root)
    return root
