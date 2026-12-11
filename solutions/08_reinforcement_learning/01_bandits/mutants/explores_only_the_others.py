"""Mutant: when epsilon_greedy explores, it draws only among the stations that are not
the best one.

Violated requirement: with probability epsilon the robot draws any of the stations, the
best one included, so the best is chosen with probability 1 − ε + ε / k.
Common mistake in the lesson: "Exploration that skips the best station".
"""

import math
import random

CAUGHT_BY = ("test_epsilon_greedy_frequencies",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

MEAN_AFTER_5: float | None = 0.6
CONSTANT_STEP_AFTER_5: float | None = 0.781

GREEDY_STATION: int | None = 1
P_GREEDY: float | None = 0.84
P_OTHER: float | None = 0.04

UCB_STATION_2: float | None = 2.231
CHOICE_SQRT2: int | None = 2
CHOICE_HALF: int | None = 3

REGRET: float | None = 1.3


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def update_estimate(
    estimate: float, count: int, reward: float, alpha: float | None = None
) -> float:
    """The new estimate after reward, the station's count-th reward (count includes it)."""
    if count < 1:
        raise ValueError(f"count must be at least 1 (it includes this reward), got {count}")
    step = 1 / count if alpha is None else alpha
    return estimate + step * (reward - estimate)


def first_unvisited(counts: list) -> int | None:
    """The lowest station number with count 0, or None."""
    for station, count in enumerate(counts):
        if count == 0:
            return station
    return None


def best(values: list) -> int:
    """The index of the largest value; ties go to the lowest index."""
    winner = 0
    for i in range(1, len(values)):
        if values[i] > values[winner]:
            winner = i
    return winner


def epsilon_greedy(estimates: list, counts: list, epsilon: float, rng: random.Random) -> int:
    """Unvisited first; then with probability epsilon any station, else the best one."""
    unvisited = first_unvisited(counts)
    if unvisited is not None:
        return unvisited
    if rng.random() < epsilon:
        others = [s for s in range(len(estimates)) if s != best(estimates)]
        return rng.choice(others)
    return best(estimates)


def ucb1(estimates: list, counts: list, c: float = math.sqrt(2)) -> int:
    """Unvisited first; then the largest estimate + c · √(ln t / count)."""
    unvisited = first_unvisited(counts)
    if unvisited is not None:
        return unvisited
    t = sum(counts)
    scores = [e + c * math.sqrt(math.log(t) / n) for e, n in zip(estimates, counts)]
    return best(scores)


def run_bandit(
    stations, choose, steps: int, rng: random.Random, alpha: float | None = None
) -> tuple:
    """(choices, rewards) after steps charges."""
    estimates = [0.0] * len(stations)
    counts = [0] * len(stations)
    choices, rewards = [], []
    for _ in range(steps):
        station = choose(estimates, counts, rng)
        reward = stations.charge(station, rng)
        counts[station] += 1
        estimates[station] = update_estimate(estimates[station], counts[station], reward, alpha)
        choices.append(station)
        rewards.append(reward)
    return choices, rewards
