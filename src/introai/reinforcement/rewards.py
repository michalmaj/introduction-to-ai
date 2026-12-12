"""Designed rewards and reward shaping in the hall (lesson 8.4).

- :class:`RewardedHall` is the hall with a reward you write: the same moves, slips and
  episode ends, but ``reward_fn(state, next_state)`` instead of the hall's rewards;
- :class:`Shaped` adds a shaping term ``shaping(state, next_state, done)`` to the rewards
  of a model, and of an environment when the inner object is one;
- :func:`manhattan_potential` and :func:`naive_bonus` are the potential and the naive
  bonus of the lesson;
- :func:`best_policy` plans with the package's value iteration, :func:`follow` drives a
  policy from a cell, :func:`ending` says how a route ends, and :func:`fastest_times` and
  :func:`route_time` measure time as in module 2 (1 per move or bump, 3 for entering a
  slow zone).
"""

from __future__ import annotations

import heapq
import random
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from introai.reinforcement.hall import _MOVES, Hall, Outcome
from introai.reinforcement.planning import greedy_from_values, value_iteration
from introai.world.reference import manhattan
from introai.world.warehouse import Cell

RewardFn = Callable[[Cell, Cell], float]
Shaping = Callable[[Any, Any, bool], float]


class RewardedHall:
    """The hall's model and environment with ``reward_fn(state, next_state)`` as rewards.

    A bump into a wall has ``next_state == state``. Moves, slips and the end of an episode
    (the dock or a puddle) stay as in the hall.
    """

    def __init__(self, hall: Hall, reward_fn: RewardFn) -> None:
        self.hall = hall
        self.reward_fn = reward_fn
        self.map = hall.map
        self.states = hall.states
        self.actions = hall.actions
        self.start = hall.start
        self.dock = hall.dock
        self._state: Cell | None = None

    def is_terminal(self, state: Cell) -> bool:
        return self.hall.is_terminal(state)

    def outcomes(self, state: Cell, action: str) -> list[Outcome]:
        return [
            Outcome(o.probability, o.next_state, self.reward_fn(state, o.next_state), o.done)
            for o in self.hall.outcomes(state, action)
        ]

    def reset(self) -> Cell:
        self._state = self.hall.reset()
        return self._state

    def step(self, action: str, rng: random.Random) -> tuple[Cell, float, bool]:
        state = self._state
        next_state, _, done = self.hall.step(action, rng)
        self._state = next_state
        return next_state, self.reward_fn(state, next_state), done  # type: ignore[arg-type]


class Shaped:
    """A model, and an environment if ``mdp`` is one, with ``shaping`` added to rewards.

    Every other attribute (``states``, ``dock``, ``map``, …) is the inner object's.
    """

    def __init__(self, mdp: Any, shaping: Shaping) -> None:
        self.mdp = mdp
        self.shaping = shaping
        self._state: Any = None

    def __getattr__(self, name: str) -> Any:
        if name in ("mdp", "shaping", "_state"):
            raise AttributeError(name)
        return getattr(self.mdp, name)

    def outcomes(self, state: Any, action: str) -> list[Outcome]:
        return [
            Outcome(
                o.probability,
                o.next_state,
                o.reward + self.shaping(state, o.next_state, o.done),
                o.done,
            )
            for o in self.mdp.outcomes(state, action)
        ]

    def reset(self) -> Any:
        self._state = self.mdp.reset()
        return self._state

    def step(self, action: str, rng: random.Random) -> tuple[Any, float, bool]:
        state = self._state
        next_state, reward, done = self.mdp.step(action, rng)
        self._state = next_state
        return next_state, reward + self.shaping(state, next_state, done), done


def manhattan_potential(hall: Hall) -> Callable[[Cell], float]:
    """Φ(cell) = −(the Manhattan distance from ``cell`` to the dock)."""
    dock = hall.dock
    return lambda cell: -float(manhattan(cell, dock))


def naive_bonus(hall: Hall, bonus: float) -> Shaping:
    """A shaping term that adds ``bonus`` for every move that gets closer to the dock."""
    dock = hall.dock

    def shaping(state: Cell, next_state: Cell, done: bool) -> float:
        return bonus if manhattan(next_state, dock) < manhattan(state, dock) else 0.0

    return shaping


def best_policy(model: Any, gamma: float = 1.0, max_iterations: int = 100_000) -> dict:
    """The best policy of ``model`` by the package's value iteration (ties: N, E, S, W).

    Raises :class:`~introai.reinforcement.planning.NotConverged` when the values do not
    settle within ``max_iterations`` sweeps, for example when a loop earns a positive reward
    and γ = 1.
    """
    values, _ = value_iteration(model, gamma=gamma, max_iterations=max_iterations)
    return greedy_from_values(model, values, gamma=gamma)


def follow(mdp: Any, policy: Mapping[Any, str], start: Any, max_steps: int) -> list:
    """The cells visited from ``start`` following ``policy``, taking the intended move.

    The route ends at a terminal state, after an outcome that ends the episode (a
    puddle), or after ``max_steps`` moves.
    """
    route = [start]
    state = start
    for _ in range(max_steps):
        if mdp.is_terminal(state):
            break
        outcome = mdp.outcomes(state, policy[state])[0]
        route.append(outcome.next_state)
        state = outcome.next_state
        if outcome.done:
            break
    return route


def ending(hall: Hall, route: Sequence[Cell]) -> str:
    """``"dock"``, ``"puddle"`` or ``"never"`` (the route stops anywhere else)."""
    last = route[-1]
    if last == hall.dock:
        return "dock"
    if last in hall.map.puddles:
        return "puddle"
    return "never"


def fastest_times(hall: Hall) -> dict[Cell, int]:
    """The shortest time from each cell to the dock, with puddles as walls.

    Entering a cell takes 1, or 3 in a slow zone; cells with no way to the dock are left
    out.
    """
    warehouse = hall.map.warehouse
    puddles = hall.map.puddles
    times = {hall.dock: 0}
    frontier = [(0, hall.dock)]
    while frontier:
        time, cell = heapq.heappop(frontier)
        if time > times[cell]:
            continue
        for d_row, d_col in _MOVES.values():
            before = (cell[0] + d_row, cell[1] + d_col)
            if not warehouse.is_free(before) or before in puddles:
                continue
            new = time + warehouse.cost(cell)
            if new < times.get(before, new + 1):
                times[before] = new
                heapq.heappush(frontier, (new, before))
    return times


def route_time(hall: Hall, cells: Sequence[Cell]) -> int:
    """The time of a route: 1 for a bump, otherwise the cost of the cell entered."""
    cost = hall.map.warehouse.cost
    return sum(1 if b == a else cost(b) for a, b in zip(cells, cells[1:]))
