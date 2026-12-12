"""Planning in the hall when the model is known (tools for lessons 8.2 and 8.3).

- :func:`value_iteration` computes the best values of the states, and
  :func:`greedy_from_values` the policy they give;
- :func:`policy_values` evaluates a policy exactly: the expected sum of rewards from each
  state. With γ = 1 a policy that may never reach the end gets −∞ instead of looping;
- :func:`replanning_policy` is a robot that plans with A* of module 2 from every cell it
  lands on, as if the floor were not slippery (puddles are walls for it);
- :func:`a_star_route` is the route A* plans from ``R``.

Lesson 8.3 asks you to write value iteration yourself; your ``task.py`` must not import
this module.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import replace
from typing import Any, Protocol

from introai.reinforcement.hall import Hall, Outcome
from introai.search.reference import a_star
from introai.trace import record
from introai.world.reference import manhattan
from introai.world.warehouse import Cell, RouteProblem

_TIE = 1e-9  # values closer than this count as equal when choosing an action


class MDP(Protocol):
    """What planning needs: the hall of lesson 8.2, the 4 × 3 world, a rewarded hall."""

    states: list
    actions: tuple[str, ...]

    def outcomes(self, state: Any, action: str) -> list[Outcome]: ...

    def is_terminal(self, state: Any) -> bool: ...


class NotConverged(RuntimeError):
    """Value iteration did not settle within its limit of sweeps.

    ``values`` and ``previous`` are the values of the last two sweeps, so a caller can tell
    values that keep growing (a loop that pays, with γ = 1) from values that settle slowly.
    """

    def __init__(self, sweeps: int, values: dict, previous: dict) -> None:
        super().__init__(f"value iteration did not converge in {sweeps} sweeps")
        self.values = values
        self.previous = previous


def _outcome_table(mdp: MDP, policy: Mapping[Any, str] | None = None) -> dict:
    """The outcomes of every action (or only the policy's) in every non-terminal state."""
    return {
        (s, a): mdp.outcomes(s, a)
        for s in mdp.states
        if not mdp.is_terminal(s)
        for a in (mdp.actions if policy is None else (policy[s],))
    }


def _q(outcomes: list[Outcome], values: Mapping[Any, float], gamma: float) -> float:
    return sum(
        o.probability * (o.reward + (0.0 if o.done else gamma * values[o.next_state]))
        for o in outcomes
    )


def _change(new: float, old: float) -> float:
    return 0.0 if new == old else abs(new - old)


def value_iteration(
    hall: MDP, gamma: float = 1.0, tol: float = 1e-9, max_iterations: int = 100_000
) -> tuple[dict[Any, float], int]:
    """Best state values, updating all states from the previous sweep's values.

    Stops after the first sweep in which no value changes by ``tol`` or more; returns the
    values and the number of sweeps. Terminal states keep the value 0. Raises
    :class:`NotConverged` (a ``RuntimeError``) if the values have not settled after
    ``max_iterations`` sweeps.
    """
    table = _outcome_table(hall)
    values = {s: 0.0 for s in hall.states}
    previous = values
    for iteration in range(1, max_iterations + 1):
        new = {
            s: 0.0
            if hall.is_terminal(s)
            else max(_q(table[s, a], values, gamma) for a in hall.actions)
            for s in hall.states
        }
        delta = max(_change(new[s], values[s]) for s in hall.states)
        previous, values = values, new
        if delta < tol:
            return values, iteration
    raise NotConverged(max_iterations, values, previous)


def greedy_from_values(
    hall: MDP, values: Mapping[Any, float], gamma: float = 1.0
) -> dict[Any, str]:
    """For each non-terminal state, the action with the best value (ties: N, E, S, W)."""
    table = _outcome_table(hall)
    policy = {}
    for s in hall.states:
        if hall.is_terminal(s):
            continue
        scores = [_q(table[s, a], values, gamma) for a in hall.actions]
        best = max(scores)
        policy[s] = next(a for a, v in zip(hall.actions, scores) if v >= best - _TIE)
    return policy


def policy_values(
    hall: MDP, policy: Mapping[Any, str], gamma: float = 1.0, tol: float = 1e-12
) -> dict[Any, float]:
    """The expected sum of (discounted) rewards from each state when following ``policy``.

    With γ = 1, a state from which the robot may reach, with positive probability, a part
    of the hall it can never leave gets −∞. The other states are solved by repeated
    sweeps until no value changes by more than ``tol``.
    """
    inner = [s for s in hall.states if not hall.is_terminal(s)]
    table = _outcome_table(hall, policy)
    lost: set = set()
    if gamma >= 1.0:
        lost = _lost_states(table, policy, inner)
    values = {s: 0.0 for s in hall.states}
    solve = [s for s in inner if s not in lost]
    for _ in range(1_000_000):
        delta = 0.0
        for s in solve:
            new = _q(table[s, policy[s]], values, gamma)
            delta = max(delta, abs(new - values[s]))
            values[s] = new
        if delta < tol * max(1.0, max((abs(values[s]) for s in solve), default=1.0)):
            break
    for s in lost:
        values[s] = -math.inf
    return values


def _lost_states(table: dict, policy: Mapping[Any, str], inner: list) -> set:
    """States that can reach, with positive probability, a set with no way to the end."""
    successors = {s: {o.next_state for o in table[s, policy[s]] if not o.done}
                  for s in inner}  # fmt: skip
    finishing = {s for s in inner if any(o.done for o in table[s, policy[s]])}
    can_finish = set(finishing)
    changed = True
    while changed:
        changed = False
        for s in inner:
            if s not in can_finish and successors[s] & can_finish:
                can_finish.add(s)
                changed = True
    trapped = set(inner) - can_finish
    lost = set(trapped)
    changed = True
    while changed:
        changed = False
        for s in inner:
            if s not in lost and successors[s] & lost:
                lost.add(s)
                changed = True
    return lost


def a_star_route(hall: Hall) -> tuple[float, list[str], int]:
    """A* of module 2 from ``R`` to the dock, with puddles as walls.

    Returns the cost, the moves and the number of expanded nodes.
    """
    return _route(hall, hall.start)


def _route(hall: Hall, start: Cell) -> tuple[float, list[str], int]:
    warehouse = hall.map.without_puddles()
    problem = RouteProblem(replace(warehouse, start=start))
    with record(kinds={"expand"}, keep=False) as trace:
        node = a_star(problem, lambda cell: manhattan(cell, hall.dock))
    if node is None:
        raise ValueError(f"no route from {start} to the dock {hall.dock}")
    return node.path_cost, list(node.solution()), trace.count("expand")


def replanning_policy(hall: Hall) -> dict[Cell, str]:
    """In every non-terminal cell, the first move of A*'s route from that cell.

    A cell with no route keeps the first action (``N``).
    """
    policy = {}
    for s in hall.states:
        if hall.is_terminal(s):
            continue
        try:
            _, moves, _ = _route(hall, s)
        except ValueError:
            moves = [hall.actions[0]]
        policy[s] = moves[0]
    return policy
