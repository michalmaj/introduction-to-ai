"""Small fleets for lesson 4.6: the worked example and the Part A exercises.

In the boids examples robot 0 is the one whose steering we compute (M); the other
robots are named in ``names``. Every factory returns a fresh object.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from introai.swarm.fleet import Robot, Rules
from introai.swarm.hall import Hall


@dataclass
class BoidsExample:
    """A hall, a small fleet (robot 0 is M) and the rules."""

    hall: Hall
    fleet: list[Robot]
    rules: Rules
    names: list[str]


def boids_worked() -> BoidsExample:
    """The worked example of lesson 4.6: default rules, no robot near the edge."""
    return BoidsExample(
        Hall(),
        [
            Robot((5.0, 5.0), (0.3, 0.0)),
            Robot((5.3, 5.4), (0.2, 0.2)),
            Robot((7.0, 5.5), (0.1, 0.2)),
            Robot((5.7, 2.9), (0.3, -0.4)),
            Robot((9.0, 9.0), (0.0, 0.3)),
        ],
        Rules(),
        ["M", "A", "B", "C", "D"],
    )


def boids_exercise() -> BoidsExample:
    """Part A of lesson 4.6: M near the east edge, one robot seen across it."""
    return BoidsExample(
        Hall(),
        [
            Robot((19.0, 6.0), (0.2, 0.1)),
            Robot((1.0, 6.0), (0.4, 0.0)),
            Robot((19.0, 6.5), (0.1, 0.2)),
            Robot((17.0, 4.0), (0.4, -0.2)),
            Robot((15.0, 6.0), (-0.3, 0.0)),
        ],
        Rules(separation=0.1, alignment=0.5, cohesion=0.2, max_speed=0.3),
        ["M", "P", "Q", "R", "S"],
    )


def polarization_exercise() -> list[Robot]:
    """Part A of lesson 4.6: four robots heading east, north, east and south."""
    return [
        Robot((2.0, 2.0), (0.3, 0.0)),
        Robot((6.0, 3.0), (0.0, 0.2)),
        Robot((10.0, 8.0), (0.1, 0.0)),
        Robot((15.0, 4.0), (0.0, -0.4)),
    ]


SWARM_EXAMPLES: dict[str, Callable[[], object]] = {
    "boids_worked": boids_worked,
    "boids_exercise": boids_exercise,
    "polarization_exercise": polarization_exercise,
}

SWARM_EXERCISES = {"boids_exercise", "polarization_exercise"}
