"""Reinforcement learning (module 8).

- ``bandits``: the charging stations of lesson 8.1, regret, Thompson sampling;
- ``hall``: the slippery hall with puddles, an MDP and an environment (lesson 8.2);
- ``parcels``: the parcel world of lesson 1.2 as an environment;
- ``planning``: value iteration, exact policy evaluation and the A* robot;
- ``gridworld``: the 4 × 3 world of Russell and Norvig and other small grids (lesson 8.3);
- ``rewards``: halls with a designed reward, reward shaping, routes and their times
  (lesson 8.4);
- ``examples``: the worked examples and Part A exercises.

Reference versions of what the student writes live in ``introai.reinforcement.reference``;
fast NumPy sweeps of many bandit runs in ``fast``, and the plots in ``plot``.
"""

from introai.reinforcement.bandits import (
    FREE_PROBABILITIES,
    WAIT_MINUTES,
    ChargingStations,
    minutes_waited,
    queue_change,
    regret_curve,
    stations,
    thompson,
)
from introai.reinforcement.hall import ACTIONS, SPLASH, Hall, HallMap, Outcome, load_hall
from introai.reinforcement.parcels import ParcelTask, parcel_optimum, run_greedy

__all__ = [
    "ACTIONS",
    "FREE_PROBABILITIES",
    "SPLASH",
    "WAIT_MINUTES",
    "ChargingStations",
    "Hall",
    "HallMap",
    "Outcome",
    "ParcelTask",
    "load_hall",
    "minutes_waited",
    "parcel_optimum",
    "queue_change",
    "regret_curve",
    "run_greedy",
    "stations",
    "thompson",
]
