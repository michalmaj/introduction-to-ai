"""The robots of the fleet and the rules that steer them (lesson 4.6)."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import NamedTuple

Vector = tuple[float, float]

FLEET_SIZE = 40
"""How many robots the experiments of lesson 4.6 put on the hall."""


class Robot(NamedTuple):
    """One robot: where it is and where it is going, both as ``(x, y)`` in metres."""

    position: Vector
    velocity: Vector


@dataclass(frozen=True)
class Rules:
    """The parameters of the three rules and the speed limits.

    - ``radius``: a robot sees the robots closer than this;
    - ``personal_space``: separation pushes away only from robots closer than this;
    - ``separation``, ``alignment``, ``cohesion``: the weight of each rule;
    - ``min_speed``, ``max_speed``: the speed after steering is kept in this range.

    Distances in metres, speeds in metres per step.
    """

    radius: float = 3.0
    personal_space: float = 1.0
    separation: float = 0.05
    alignment: float = 0.1
    cohesion: float = 0.01
    min_speed: float = 0.1
    max_speed: float = 0.4


def random_fleet(n: int, hall, rng: random.Random, speed: float = 0.3) -> list[Robot]:
    """``n`` robots placed uniformly on the hall, heading in uniform directions at ``speed``."""
    fleet = []
    for _ in range(n):
        x, y = rng.uniform(0, hall.width), rng.uniform(0, hall.height)
        angle = rng.uniform(0, 2 * math.pi)
        fleet.append(Robot((x, y), (speed * math.cos(angle), speed * math.sin(angle))))
    return fleet
