"""Reference game-playing searches and evaluation functions.

These are the course's own versions of what students write in lessons 3.1–3.3
and 3.7. Every search returns ``(value, move)``: the value of ``state`` for the
player to move there, and the move that achieves it (``None`` when the game is
over). Of moves with equal value the first in ``actions`` order is kept.

Monte Carlo tree search (lesson 3.8) is the exception: ``mcts_search`` returns
``(move, root)``, the move and the search tree it grew.
"""

from __future__ import annotations

import math
import random

from introai.games.core import CHANCE, Game, Player, State
from introai.games.mcts import Node
from introai.trace import emit, wants


def minimax_value(game: Game, state: State, player: Player) -> float:
    """The minimax value of ``state`` for ``player``."""
    if game.is_terminal(state):
        return game.utility(state, player)
    values = [minimax_value(game, game.result(state, a), player) for a in game.actions(state)]
    return max(values) if game.to_move(state) == player else min(values)


def minimax_search(game: Game, state: State):
    """The move with the best minimax value for the player to move (lesson 3.1)."""
    player = game.to_move(state)

    def max_value(s):
        if game.is_terminal(s):
            return game.utility(s, player), None
        v, move = -math.inf, None
        for a in game.actions(s):
            v2, _ = min_value(game.result(s, a))
            if v2 > v:
                v, move = v2, a
        return v, move

    def min_value(s):
        if game.is_terminal(s):
            return game.utility(s, player), None
        v, move = math.inf, None
        for a in game.actions(s):
            v2, _ = max_value(game.result(s, a))
            if v2 < v:
                v, move = v2, a
        return v, move

    return max_value(state)


def memoized_minimax_search(game: Game, state: State):
    """Minimax that remembers every position it has solved (a transposition table).

    The same position reached by different move orders is solved only once,
    like a state in the reached set of lesson 2.1.
    """
    player = game.to_move(state)
    solved: dict = {}

    def value(s):
        if s not in solved:
            if game.is_terminal(s):
                solved[s] = game.utility(s, player), None
            else:
                maximizing = game.to_move(s) == player
                v, move = (-math.inf if maximizing else math.inf), None
                for a in game.actions(s):
                    v2 = value(game.result(s, a))[0]
                    if (v2 > v) if maximizing else (v2 < v):
                        v, move = v2, a
                solved[s] = v, move
        return solved[s]

    return value(state)


def alpha_beta_search(game: Game, state: State, *, strict: bool = False):
    """Minimax with alpha-beta pruning, cutting off at ``v >= β`` and ``v <= α`` (lesson 3.2).

    With ``strict=True`` it cuts off only at ``v > β`` and ``v < α``: also correct,
    but it prunes less when values tie.

    With a recording that keeps ``"alpha-beta"`` events, every leaf and every
    finished inner node is reported with α, β and v at that moment, the window
    (α, β) it was entered with, and the moves it skipped after a cutoff.
    """
    player = game.to_move(state)

    def report(s, outcome, alpha, beta, v, window, skipped=()):
        if wants("alpha-beta"):
            emit(
                "alpha-beta",
                node=s,
                outcome=outcome,
                alpha=alpha,
                beta=beta,
                value=v,
                window=window,
                skipped=list(skipped),
            )

    def max_value(s, alpha, beta):
        if game.is_terminal(s):
            v = game.utility(s, player)
            report(s, "leaf", alpha, beta, v, (alpha, beta))
            return v, None
        window = (alpha, beta)
        v, move = -math.inf, None
        actions = game.actions(s)
        for i, a in enumerate(actions):
            v2, _ = min_value(game.result(s, a), alpha, beta)
            if v2 > v:
                v, move = v2, a
                alpha = max(alpha, v)
            if v > beta or (v == beta and not strict):
                report(s, "cutoff", alpha, beta, v, window, actions[i + 1 :])
                return v, move
        report(s, "return", alpha, beta, v, window)
        return v, move

    def min_value(s, alpha, beta):
        if game.is_terminal(s):
            v = game.utility(s, player)
            report(s, "leaf", alpha, beta, v, (alpha, beta))
            return v, None
        window = (alpha, beta)
        v, move = math.inf, None
        actions = game.actions(s)
        for i, a in enumerate(actions):
            v2, _ = max_value(game.result(s, a), alpha, beta)
            if v2 < v:
                v, move = v2, a
                beta = min(beta, v)
            if v < alpha or (v == alpha and not strict):
                report(s, "cutoff", alpha, beta, v, window, actions[i + 1 :])
                return v, move
        report(s, "return", alpha, beta, v, window)
        return v, move

    return max_value(state, -math.inf, math.inf)


def h_alpha_beta_search(game: Game, state: State, depth: int, evaluate):
    """Alpha-beta that stops ``depth`` moves below ``state`` (lesson 3.3).

    A terminal state gets its utility; a state at the depth limit that is not
    terminal gets ``evaluate(game, state, player)``, with ``player`` the player to
    move at ``state``.
    """
    player = game.to_move(state)

    def max_value(s, alpha, beta, d):
        if game.is_terminal(s):
            return game.utility(s, player), None
        if d == 0:
            return evaluate(game, s, player), None
        v, move = -math.inf, None
        for a in game.actions(s):
            v2, _ = min_value(game.result(s, a), alpha, beta, d - 1)
            if v2 > v:
                v, move = v2, a
                alpha = max(alpha, v)
            if v >= beta:
                return v, move
        return v, move

    def min_value(s, alpha, beta, d):
        if game.is_terminal(s):
            return game.utility(s, player), None
        if d == 0:
            return evaluate(game, s, player), None
        v, move = math.inf, None
        for a in game.actions(s):
            v2, _ = max_value(game.result(s, a), alpha, beta, d - 1)
            if v2 < v:
                v, move = v2, a
                beta = min(beta, v)
            if v <= alpha:
                return v, move
        return v, move

    return max_value(state, -math.inf, math.inf, depth)


def expectiminimax_value(game: Game, state: State, player: Player) -> float:
    """The expectiminimax value of ``state`` for ``player`` (lesson 3.7).

    At a chance node it is the expected value of the outcomes; every position
    is solved once per call.
    """
    solved: dict = {}

    def value(s):
        if s not in solved:
            if game.is_terminal(s):
                solved[s] = game.utility(s, player)
            else:
                mover = game.to_move(s)
                if mover == CHANCE:
                    solved[s] = sum(
                        game.probability(s, r) * value(game.result(s, r)) for r in game.actions(s)
                    )
                else:
                    values = [value(game.result(s, a)) for a in game.actions(s)]
                    solved[s] = max(values) if mover == player else min(values)
        return solved[s]

    return value(state)


def expectiminimax_search(game: Game, state: State):
    """The move with the best expected value for the player to move (lesson 3.7).

    MAX and MIN nodes work as in minimax; a chance node is worth the sum of
    P(r) times the value of each outcome r. A transposition table, made anew
    in every call, solves each position once. ``state`` must be a state where a
    player moves: at a chance node nobody chooses, so a ``ValueError`` is raised.
    """
    player = game.to_move(state)
    if player == CHANCE:
        raise ValueError(f"{state!r} is a chance node: nobody chooses a move there")
    solved: dict = {}

    def value(s):
        if s not in solved:
            if game.is_terminal(s):
                solved[s] = game.utility(s, player), None
            else:
                mover = game.to_move(s)
                if mover == CHANCE:
                    v = sum(
                        game.probability(s, r) * value(game.result(s, r))[0]
                        for r in game.actions(s)
                    )
                    solved[s] = v, None
                else:
                    maximizing = mover == player
                    v, move = (-math.inf if maximizing else math.inf), None
                    for a in game.actions(s):
                        v2 = value(game.result(s, a))[0]
                        if (v2 > v) if maximizing else (v2 < v):
                            v, move = v2, a
                    solved[s] = v, move
        return solved[s]

    return value(state)


SQRT2 = math.sqrt(2)
"""The default exploration constant *c* of UCB1."""


def ucb1(node: Node, c: float = SQRT2) -> float:
    """UCB1(n) = U(n)/N(n) + c·√(ln N(parent) / N(n)) for a visited, non-root node."""
    return node.total / node.visits + c * math.sqrt(math.log(node.parent.visits) / node.visits)


def select(node: Node, c: float = SQRT2) -> Node:
    """SELECT: go down by the largest UCB1 until a node has untried moves or is terminal."""
    while not node.untried and node.children:
        node = max(node.children, key=lambda child: ucb1(child, c))
    return node


def expand(game: Game, node: Node) -> Node:
    """EXPAND: add the child of the first untried move and return it; a terminal node stays."""
    if not node.untried:
        return node
    move = node.untried.pop(0)
    child = Node(game, game.result(node.state, move), parent=node, move=move)
    node.children.append(child)
    return child


def simulate(game: Game, state: State, rng: random.Random) -> State:
    """SIMULATE: play uniformly random moves with ``rng`` until the game ends."""
    while not game.is_terminal(state):
        state = game.result(state, rng.choice(game.actions(state)))
    return state


def backpropagate(game: Game, node: Node, terminal: State) -> None:
    """BACK-PROPAGATE: from ``node`` up to the root, count the playout that ended in ``terminal``.

    Every node gets one more visit and the reward, (utility + 1) / 2, of the
    player who made the move into it.
    """
    while node is not None:
        node.visits += 1
        if node.parent is not None:
            mover = game.to_move(node.parent.state)
            node.total += (game.utility(terminal, mover) + 1) / 2
        node = node.parent


def mcts_search(game: Game, state: State, iterations: int, seed: int, c: float = SQRT2):
    """Monte Carlo tree search from ``state``: ``iterations`` playouts with ``random.Random(seed)``.

    Returns ``(move, root)``: the move to the most visited child of the root
    (``None`` when the game is over) and the tree grown.
    """
    rng = random.Random(seed)
    root = Node(game, state)
    for _ in range(iterations):
        leaf = select(root, c)
        child = expand(game, leaf)
        terminal = simulate(game, child.state, rng)
        backpropagate(game, child, terminal)
    if not root.children:
        return None, root
    return max(root.children, key=lambda child: child.visits).move, root


def _opponent(game: Game, player: Player) -> Player:
    first, second = game.players
    return second if player == first else first


def zero_evaluation(game: Game, state: State, player: Player) -> float:
    """An evaluation that knows nothing: every position is worth 0."""
    return 0.0


def open_lines(game, state, player: Player) -> float:
    """Lines still open for ``player`` minus lines still open for the opponent.

    A line is open for a player while the opponent has no mark on it. The
    difference is divided by the number of lines plus one, so the result lies
    strictly between −1 (a loss) and 1 (a win).
    """
    opponent = _opponent(game, player)
    difference = 0
    for line in game.lines:
        marks = {state[r][c] for r, c in line}
        difference += (opponent not in marks) - (player not in marks)
    return difference / (len(game.lines) + 1)


def weighted_lines(game, state, player: Player) -> float:
    """Lines with marks of only one player, worth 10**(marks − 1) each.

    Lines of ``player`` count plus, lines of the opponent minus; the sum *x* is
    squeezed into (−1, 1) as *x* / (1 + |*x*|).
    """
    opponent = _opponent(game, player)
    score = 0
    for line in game.lines:
        marks = [state[r][c] for r, c in line]
        mine, theirs = marks.count(player), marks.count(opponent)
        if mine and not theirs:
            score += 10 ** (mine - 1)
        elif theirs and not mine:
            score -= 10 ** (theirs - 1)
    return score / (1 + abs(score))
