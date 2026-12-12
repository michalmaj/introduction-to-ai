"""Reference versions of what lessons 8.1–8.4 ask you to write.

Your ``task.py`` must not import this module.

Lesson 8.1 (charging stations; stations are numbered from 0):

- ``update_estimate``: the mean, or a constant step ``alpha``;
- ``epsilon_greedy`` and ``ucb1``: unvisited stations first, the lowest number first; ties
  go to the lowest number;
- ``run_bandit``: the loop of charges.

Lesson 8.2 (Q-learning; a Q-table is a dict ``{(state, action): value}``, missing entries
count as 0):

- ``greedy_action``: ties go to the first action in ``actions``;
- ``q_update``: returns the new value and does not store it;
- ``q_learning``: the loop of episodes.

Lesson 8.3 (value iteration for any MDP with ``states``, ``actions``, ``outcomes`` and
``is_terminal``):

- ``action_value``: one Bellman backup of an action;
- ``value_iteration`` and ``extract_policy``: the package's planning (synchronous sweeps;
  ties go to the first action in ``mdp.actions``).

Lesson 8.4 (reward design):

- ``reward``: time as a cost, and a puddle worse than any route on the hall;
- ``potential_shaping``: γ · Φ(s′) − Φ(s), with Φ(s′) = 0 when the episode ends.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Hashable, Mapping, Sequence
from typing import Any, Protocol

Strategy = Callable[[list[float], list[int], random.Random], int]
QTable = dict[tuple[Hashable, str], float]


# --- lesson 8.1 -------------------------------------------------------------------------


def update_estimate(
    estimate: float, count: int, reward: float, alpha: float | None = None
) -> float:
    """The new estimate after ``reward``, the station's ``count``-th reward."""
    if count < 1:
        raise ValueError(f"count must be at least 1 (it includes this reward), got {count}")
    step = 1 / count if alpha is None else alpha
    return estimate + step * (reward - estimate)


def _first_unvisited(counts: Sequence[int]) -> int | None:
    for station, count in enumerate(counts):
        if count == 0:
            return station
    return None


def _best(values: Sequence[float]) -> int:
    best = 0
    for station in range(1, len(values)):
        if values[station] > values[best]:
            best = station
    return best


def epsilon_greedy(
    estimates: Sequence[float], counts: Sequence[int], epsilon: float, rng: random.Random
) -> int:
    """An unvisited station first; then with probability ε any station, else the best."""
    unvisited = _first_unvisited(counts)
    if unvisited is not None:
        return unvisited
    if rng.random() < epsilon:
        return rng.randrange(len(estimates))
    return _best(estimates)


def ucb1(estimates: Sequence[float], counts: Sequence[int], c: float = math.sqrt(2)) -> int:
    """An unvisited station first; then the largest estimate + c·√(ln t / count)."""
    unvisited = _first_unvisited(counts)
    if unvisited is not None:
        return unvisited
    t = sum(counts)
    scores = [e + c * math.sqrt(math.log(t) / n) for e, n in zip(estimates, counts, strict=True)]
    return _best(scores)


class Stations(Protocol):
    def __len__(self) -> int: ...

    def charge(self, station: int, rng: random.Random) -> int: ...


def run_bandit(
    stations: Stations,
    choose: Strategy,
    steps: int,
    rng: random.Random,
    alpha: float | None = None,
) -> tuple[list[int], list[int]]:
    """``steps`` charges: choose, charge, count, update. Returns the choices and rewards."""
    estimates = [0.0] * len(stations)
    counts = [0] * len(stations)
    choices: list[int] = []
    rewards: list[int] = []
    for _ in range(steps):
        station = choose(estimates, counts, rng)
        reward = stations.charge(station, rng)
        counts[station] += 1
        estimates[station] = update_estimate(estimates[station], counts[station], reward, alpha)
        choices.append(station)
        rewards.append(reward)
    return choices, rewards


# --- lesson 8.2 -------------------------------------------------------------------------


def greedy_action(q: Mapping[tuple[Any, str], float], state: Any, actions: Sequence[str]) -> str:
    """The action with the highest Q(state, ·); ties go to the first in ``actions``."""
    best = actions[0]
    for action in actions[1:]:
        if q.get((state, action), 0.0) > q.get((state, best), 0.0):
            best = action
    return best


def q_update(
    q: Mapping[tuple[Any, str], float],
    state: Any,
    action: str,
    reward: float,
    next_state: Any,
    done: bool,
    alpha: float,
    gamma: float,
    actions: Sequence[str],
) -> float:
    """The new Q(state, action) after one step; the table is not changed."""
    old = q.get((state, action), 0.0)
    if done:
        target = reward
    else:
        target = reward + gamma * max(q.get((next_state, a), 0.0) for a in actions)
    return old + alpha * (target - old)


class Environment(Protocol):
    actions: tuple[str, ...]

    def reset(self) -> Any: ...

    def step(self, action: str, rng: random.Random) -> tuple[Any, float, bool]: ...


def q_learning(
    env: Environment,
    episodes: int,
    alpha: float,
    gamma: float,
    epsilon: float,
    rng: random.Random,
    max_steps: int,
) -> tuple[QTable, list[float]]:
    """Q-learning with ε-greedy choice; returns the table and each episode's sum of rewards."""
    q: QTable = {}
    totals: list[float] = []
    for _ in range(episodes):
        state = env.reset()
        total = 0.0
        for _ in range(max_steps):
            if rng.random() < epsilon:
                action = rng.choice(env.actions)
            else:
                action = greedy_action(q, state, env.actions)
            next_state, reward, done = env.step(action, rng)
            q[(state, action)] = q_update(
                q, state, action, reward, next_state, done, alpha, gamma, env.actions
            )
            total += reward
            state = next_state
            if done:
                break
        totals.append(total)
    return q, totals


# --- lesson 8.3 -------------------------------------------------------------------------


def action_value(mdp: Any, values: Mapping, state: Any, action: str, gamma: float) -> float:
    """Σ probability · (reward + γ · values[next_state]); only the reward when ``done``."""
    return sum(
        o.probability * (o.reward + (0.0 if o.done else gamma * values[o.next_state]))
        for o in mdp.outcomes(state, action)
    )


def value_iteration(mdp: Any, gamma: float = 1.0, tol: float = 1e-9) -> tuple[dict, int]:
    """(values, sweeps): synchronous sweeps from 0 until the largest change is below ``tol``."""
    from introai.reinforcement.planning import value_iteration as planned

    return planned(mdp, gamma=gamma, tol=tol)


def extract_policy(mdp: Any, values: Mapping, gamma: float = 1.0) -> dict:
    """The action with the largest value in every non-terminal state (ties: the first)."""
    from introai.reinforcement.planning import greedy_from_values

    return greedy_from_values(mdp, values, gamma=gamma)


# --- lesson 8.4 -------------------------------------------------------------------------


def reward(hall: Any, state: Any, next_state: Any) -> float:
    """−1 for a move or a bump, −3 for entering a slow zone, and a puddle worse than any route.

    The fastest route visits each cell at most once and pays at most 3 per cell, so a
    penalty above 3 · (the number of cells) beats every route on that hall.
    """
    if next_state in hall.map.puddles:
        return -3.0 * len(hall.states) - 1.0
    if next_state != state and next_state in hall.map.slow:
        return -3.0
    return -1.0


def potential_shaping(
    potential: Callable[[Any], float], state: Any, next_state: Any, done: bool, gamma: float
) -> float:
    """γ · Φ(next_state) − Φ(state), with Φ(next_state) counted as 0 when ``done``."""
    after = 0.0 if done else potential(next_state)
    return gamma * after - potential(state)
