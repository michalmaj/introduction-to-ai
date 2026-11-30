"""Players and matches.

A player is a function ``player(game, state) -> move``. Matches start from fixed
openings and swap colours, so every result is reproducible.
"""

from __future__ import annotations

import itertools
import random
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field

from introai.games.core import Action, Game, State
from introai.games.reference import expectiminimax_search, h_alpha_beta_search, mcts_search

Strategy = Callable[[Game, State], Action]
"""A player: a function that picks a move in a state."""


def random_player(seed: int) -> Strategy:
    """A player that picks a legal move at random; the same seed gives the same moves."""
    rng = random.Random(seed)
    return lambda game, state: rng.choice(list(game.actions(state)))


def search_player(search, **kwargs) -> Strategy:
    """A player that plays the move ``search(game, state, **kwargs)`` returns."""
    return lambda game, state: search(game, state, **kwargs)[1]


def alpha_beta_player(depth: int, evaluate) -> Strategy:
    """A player that uses the reference depth-limited alpha-beta with ``evaluate``."""
    return search_player(h_alpha_beta_search, depth=depth, evaluate=evaluate)


def expectimax_player(search=expectiminimax_search, model: Game | None = None) -> Strategy:
    """A player that plays the move ``search(model, state)`` returns (lesson 3.7).

    ``model`` is the game the player believes it is playing, by default the
    game it is given: ``AgainstRandom(game, opponent)`` makes it expect a random
    opponent. The search does not change between calls, so the player keeps
    the move of every position it has already solved.
    """
    moves: dict = {}

    def player(game: Game, state: State) -> Action:
        believed = game if model is None else model
        if (believed, state) not in moves:
            moves[believed, state] = search(believed, state)[1]
        return moves[believed, state]

    return player


def mcts_player(iterations: int, seed: int, search=mcts_search) -> Strategy:
    """A player that runs ``search(game, state, iterations, seed + i)`` for its ``i``-th move.

    One seed gives one sequence of searches, so a game or a match with this
    player can be repeated exactly.
    """
    calls = itertools.count()

    def player(game: Game, state: State) -> Action:
        return search(game, state, iterations, seed + next(calls))[0]

    return player


@dataclass(frozen=True)
class PlayResult:
    """How a game ended: the winner (``None`` for a draw), the final state, the moves played."""

    winner: str | None
    state: State
    moves: list[Action] = field(default_factory=list)


def play(game: Game, players: Mapping[str, Strategy], state: State | None = None) -> PlayResult:
    """Play from ``state`` (the initial state by default) until the game ends."""
    state = game.initial if state is None else state
    moves = []
    while not game.is_terminal(state):
        mover = game.to_move(state)
        move = players[mover](game, state)
        if move not in game.actions(state):
            raise ValueError(f"player {mover} chose {move!r}, which is not a legal move here")
        moves.append(move)
        state = game.result(state, move)
    winner = next((p for p in game.players if game.utility(state, p) > 0), None)
    return PlayResult(winner, state, moves)


MATCH_OPENINGS: list[list[tuple[int, int]]] = [
    [(2, 2), (1, 1)],
    [(2, 2), (0, 0)],
    [(0, 0), (2, 2)],
    [(1, 2), (2, 2)],
    [(2, 1), (2, 3)],
    [(0, 4), (4, 0)],
]
"""The first two moves of every match game on the 5 × 5 board (lesson 3.3)."""


def match(
    game: Game,
    tested: Strategy,
    opponent: Strategy,
    openings: Sequence[Sequence[Action]] = MATCH_OPENINGS,
) -> Counter:
    """Play every opening twice, ``tested`` once with each colour; count its results.

    The counter has the keys ``"win"``, ``"draw"`` and ``"loss"``.
    """
    table = Counter({"win": 0, "draw": 0, "loss": 0})
    for opening in openings:
        start = game.initial
        for move in opening:
            start = game.result(start, move)
        for side in game.players:
            other = next(p for p in game.players if p != side)
            result = play(game, {side: tested, other: opponent}, start)
            if result.winner is None:
                table["draw"] += 1
            else:
                table["win" if result.winner == side else "loss"] += 1
    return table
