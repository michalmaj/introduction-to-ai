"""Lesson 8.1: multi-armed bandits.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: estimates, ε-greedy chances, UCB1 values and regret, by hand.
Part B: implement update_estimate, epsilon_greedy, ucb1 and run_bandit.

Check your work from the repository root:

    uv run pytest modules/08_reinforcement_learning/01_bandits
"""

import math
import random

# ---------------------------------------------------------------------------------------
# Part A: the exercises in "Your turn". Numbers rounded to three decimal places, e.g.
# 0.123; station numbers as whole numbers from 0, e.g. 4.
# ---------------------------------------------------------------------------------------

MEAN_AFTER_5: float | None = None  # the mean after the five rewards
CONSTANT_STEP_AFTER_5: float | None = None  # the estimate with α = 0.5 after the five rewards

GREEDY_STATION: int | None = None  # the station ε-greedy chooses when it does not explore
P_GREEDY: float | None = None  # the chance that ε-greedy chooses that station
P_OTHER: float | None = None  # the chance that it chooses any one of the other stations

UCB_STATION_2: float | None = None  # the UCB1 value of station 2 with c = √2
CHOICE_SQRT2: int | None = None  # the station UCB1 chooses with c = √2
CHOICE_HALF: int | None = None  # the station UCB1 chooses with c = 0.5

REGRET: float | None = None  # the cumulative regret after the eight charges


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - stations are numbered from 0, like list indices; estimates and counts are lists
#     with one entry per station;
#   - ties go to the lowest station number;
#   - all randomness comes from the rng you are given;
#   - no function changes its arguments.
# ---------------------------------------------------------------------------------------


def update_estimate(
    estimate: float, count: int, reward: float, alpha: float | None = None
) -> float:
    """The new estimate after reward, the station's count-th reward (count includes it).

    Without alpha: the mean, estimate + (reward − estimate) / count. With alpha: estimate
    + alpha · (reward − estimate). A count below 1 raises a ValueError.
    """
    raise NotImplementedError(
        "TODO: implement update_estimate in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def epsilon_greedy(estimates: list, counts: list, epsilon: float, rng: random.Random) -> int:
    """The first station with count 0, if any. Otherwise, with probability epsilon, a
    station drawn from all of them (rng.random(), then rng.randrange); else the station
    with the highest estimate.
    """
    raise NotImplementedError(
        "TODO: implement epsilon_greedy in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def ucb1(estimates: list, counts: list, c: float = math.sqrt(2)) -> int:
    """The first station with count 0, if any. Otherwise the station with the largest
    estimate + c · √(ln t / count), where t = sum(counts).
    """
    raise NotImplementedError(
        "TODO: implement ucb1 in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def run_bandit(
    stations, choose, steps: int, rng: random.Random, alpha: float | None = None
) -> tuple:
    """(choices, rewards) after steps charges.

    Estimates start at 0.0 and counts at 0, one per station (len(stations)). Each step:
    station = choose(estimates, counts, rng); reward = stations.charge(station, rng); add 1
    to the station's count; update its estimate with update_estimate(..., alpha).
    """
    raise NotImplementedError(
        "TODO: implement run_bandit in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
