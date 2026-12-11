"""Small examples of module 8: worked examples and Part A exercises.

The generated blocks (``introai.authoring.reinforcement_blocks``) and the lesson tests
read them from here, so the numbers in the READMEs, the answers and the tests stay the
same.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

from introai.reinforcement.hall import ACTIONS, HallMap
from introai.world.warehouse import Cell

# --- lesson 8.1 -------------------------------------------------------------------------


@dataclass(frozen=True)
class EstimateExample:
    """The rewards of one station in the order they came, and a constant step α."""

    rewards: tuple[int, ...]
    alpha: float

    def means(self) -> list[float]:
        """The mean after each reward."""
        total, out = 0.0, []
        for n, reward in enumerate(self.rewards, 1):
            total += reward
            out.append(total / n)
        return out

    def constant_step(self) -> list[float]:
        """The estimate with the constant step α after each reward, starting from 0."""
        estimate, out = 0.0, []
        for reward in self.rewards:
            estimate += self.alpha * (reward - estimate)
            out.append(estimate)
        return out


@dataclass(frozen=True)
class EpsilonExample:
    """Estimates of stations that have all been visited, and ε."""

    estimates: tuple[float, ...]
    epsilon: float

    def greedy(self) -> int:
        """The station with the highest estimate; ties go to the lowest number."""
        return self.estimates.index(max(self.estimates))

    def probabilities(self) -> list[float]:
        """The chance that ε-greedy chooses each station."""
        k = len(self.estimates)
        return [
            (1 - self.epsilon if i == self.greedy() else 0.0) + self.epsilon / k for i in range(k)
        ]


@dataclass(frozen=True)
class UcbExample:
    """Estimates and counts after some charges, and the constants *c* to compare."""

    estimates: tuple[float, ...]
    counts: tuple[int, ...]
    cs: tuple[float, ...] = (math.sqrt(2), 0.5)

    @property
    def t(self) -> int:
        return sum(self.counts)

    @property
    def log_t(self) -> float:
        return math.log(self.t)

    def bonuses(self, c: float) -> list[float]:
        return [c * math.sqrt(self.log_t / n) for n in self.counts]

    def scores(self, c: float) -> list[float]:
        return [e + b for e, b in zip(self.estimates, self.bonuses(c), strict=True)]

    def choice(self, c: float) -> int:
        scores = self.scores(c)
        return scores.index(max(scores))


@dataclass(frozen=True)
class RegretExample:
    """The true probabilities and the stations a robot chose, in order."""

    probabilities: tuple[float, ...]
    choices: tuple[int, ...]

    def regrets(self) -> list[float]:
        best = max(self.probabilities)
        return [best - self.probabilities[c] for c in self.choices]

    def cumulative(self) -> list[float]:
        total, out = 0.0, []
        for r in self.regrets():
            total += r
            out.append(total)
        return out


@dataclass(frozen=True)
class GreedyRow:
    """One charge of a greedy robot (``charge`` counts from 1)."""

    charge: int
    estimates_before: tuple[float, ...]
    counts_before: tuple[int, ...]
    choice: int
    unvisited: bool
    reward: int
    estimates_after: tuple[float, ...]


@dataclass(frozen=True)
class GreedyTraceExample:
    """Scripted outcomes of successive arrivals at each station, and the true probabilities."""

    outcomes: tuple[tuple[int, ...], ...]
    probabilities: tuple[float, ...]

    def rows(self) -> list[GreedyRow]:
        """Greedy with unvisited stations first, until every scripted outcome is used."""
        k = len(self.outcomes)
        estimates, counts = [0.0] * k, [0] * k
        rows = []
        for charge in range(1, sum(len(o) for o in self.outcomes) + 1):
            unvisited = 0 in counts
            choice = counts.index(0) if unvisited else estimates.index(max(estimates))
            reward = self.outcomes[choice][counts[choice]]
            before = (tuple(estimates), tuple(counts))
            counts[choice] += 1
            estimates[choice] += (reward - estimates[choice]) / counts[choice]
            rows.append(GreedyRow(charge, *before, choice, unvisited, reward, tuple(estimates)))
        return rows


def estimate_worked() -> EstimateExample:
    return EstimateExample((0, 1, 1, 0), 0.5)


def estimate_exercise() -> EstimateExample:
    return EstimateExample((1, 0, 0, 1, 1), 0.5)


def epsilon_worked() -> EpsilonExample:
    return EpsilonExample((0.3, 0.8, 0.5), 0.1)


def epsilon_exercise() -> EpsilonExample:
    return EpsilonExample((0.50, 0.70, 0.70, 0.40, 0.65), 0.2)


def ucb_worked() -> UcbExample:
    return UcbExample((0.6, 2 / 3, 0.5), (5, 3, 2))


def ucb_exercise() -> UcbExample:
    return UcbExample((0.625, 0.5, 0.5, 0.75), (8, 6, 2, 4))


def regret_worked() -> RegretExample:
    return RegretExample((0.4, 0.7, 0.6), (0, 1, 2, 1, 1))


def regret_exercise() -> RegretExample:
    return RegretExample((0.5, 0.8, 0.6), (0, 1, 2, 2, 1, 2, 2, 2))


def greedy_worked() -> GreedyTraceExample:
    return GreedyTraceExample(((1, 0, 1), (0,), (1, 1, 0, 0)), (0.5, 0.8, 0.55))


# --- lesson 8.2 -------------------------------------------------------------------------


@dataclass(frozen=True)
class ReturnExample:
    """The rewards of one episode, in order, and the discount factors to compare."""

    rewards: tuple[float, ...]
    gammas: tuple[float, ...] = (1.0, 0.9)

    def discounted(self, gamma: float) -> list[float]:
        return [gamma**t * r for t, r in enumerate(self.rewards)]

    def total(self, gamma: float) -> float:
        return sum(self.discounted(gamma))


@dataclass(frozen=True)
class QUpdateExample:
    """Q(s, a), the values of the next state (N, E, S, W), and transitions (reward, done)."""

    value: float
    action: str
    next_values: tuple[float, float, float, float]
    transitions: tuple[tuple[float, bool], ...]
    alpha: float = 0.5
    gamma: float = 1.0

    def target(self, i: int) -> float:
        reward, done = self.transitions[i]
        return reward if done else reward + self.gamma * max(self.next_values)

    def new_value(self, i: int) -> float:
        return self.value + self.alpha * (self.target(i) - self.value)


@dataclass(frozen=True)
class PolicyExample:
    """A small hall and a learned Q-table: for each cell, Q of N, E, S and W."""

    map_text: str
    q: tuple[tuple[Cell, tuple[float, float, float, float]], ...]

    def hall_map(self) -> HallMap:
        return HallMap.from_text(self.map_text)

    def greedy(self) -> dict[Cell, str]:
        """The action with the highest Q in each cell; ties go to the first in N, E, S, W."""
        return {cell: ACTIONS[values.index(max(values))] for cell, values in self.q}


def return_worked() -> ReturnExample:
    return ReturnExample((-1, -1, -3, -1))


def return_exercise() -> ReturnExample:
    return ReturnExample((-1, -3, -1, -1, -50))


def q_update_worked() -> QUpdateExample:
    return QUpdateExample(-4.0, "N", (-3.0, -2.5, -5.0, -4.0), ((-1, False), (-50, True)))


def q_update_exercise() -> QUpdateExample:
    return QUpdateExample(-6.0, "E", (-4.5, -5.0, -7.0, -6.5), ((-1, False), (-50, True)))


def policy_worked() -> PolicyExample:
    return PolicyExample(
        "####\n#R.#\n#.D#\n####\n",
        (
            ((1, 1), (-2.2, -2.0, -2.0, -2.3)),
            ((1, 2), (-2.1, -2.0, -1.0, -2.2)),
            ((2, 1), (-2.0, -1.0, -2.1, -2.1)),
        ),
    )


def policy_exercise() -> PolicyExample:
    return PolicyExample(
        "#####\n#R..#\n#.WD#\n#####\n",
        (
            ((1, 1), (-4.0, -3.1, -3.1, -4.2)),
            ((1, 2), (-3.1, -2.0, -27.5, -4.1)),
            ((1, 3), (-2.9, -2.0, -1.0, -3.0)),
            ((2, 1), (-4.0, -26.0, -5.1, -5.0)),
        ),
    )


REINFORCEMENT_EXAMPLES: dict[str, Callable[[], object]] = {
    "estimate_worked": estimate_worked,
    "estimate_exercise": estimate_exercise,
    "epsilon_worked": epsilon_worked,
    "epsilon_exercise": epsilon_exercise,
    "ucb_worked": ucb_worked,
    "ucb_exercise": ucb_exercise,
    "regret_worked": regret_worked,
    "regret_exercise": regret_exercise,
    "greedy_worked": greedy_worked,
    "return_worked": return_worked,
    "return_exercise": return_exercise,
    "q_update_worked": q_update_worked,
    "q_update_exercise": q_update_exercise,
    "policy_worked": policy_worked,
    "policy_exercise": policy_exercise,
}

REINFORCEMENT_EXERCISES = {
    "estimate_exercise",
    "epsilon_exercise",
    "ucb_exercise",
    "regret_exercise",
    "return_exercise",
    "q_update_exercise",
    "policy_exercise",
}
"""Examples whose results are Part A answers: blocks show them only with ``show=inputs``."""
