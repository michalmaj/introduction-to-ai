"""Continuous optimization: a cost over a box of bounds (lesson 4.4).

A position is a list of floats, one per dimension, and ``problem.bounds`` lists the
``(low, high)`` range of each dimension. ``problem.cost(x)`` is the only way to
measure a position. It emits an ``"evaluate"`` event, so the tests and experiments
can count the measurements, as ``tour_length`` does for tours.

Two problems:

- Rastrigin's function, a classic test with a grid of local minima and the global
  minimum 0 at the origin;
- the charging stations: place ``k`` stations on an open hall of 20 × 12 metres so
  that the 60 work stations are on average as close as possible to the nearest one.
  Distances are straight lines; the shelves of the hall are ignored.
"""

from __future__ import annotations

import math
import numbers
import random
from collections.abc import Callable, Sequence

from introai.trace import emit, wants

HALL = (20.0, 12.0)
"""The open hall's width and depth, in metres."""

STATIONS_BEST = 2.38
"""The lowest mean distance known for three charging stations (found by long runs)."""

_CLUSTERS = [(4, 3), (4, 9), (15, 6), (10, 9)]
_PER_CLUSTER = 15
_SPREAD = 1.2


class ContinuousProblem:
    """A cost function over a box: ``bounds[d] = (low, high)`` for each dimension d."""

    def __init__(self, function: Callable[[Sequence[float]], float], bounds, name: str) -> None:
        self._function = function
        self.bounds = [tuple(b) for b in bounds]
        self.dim = len(self.bounds)
        self.name = name

    def __repr__(self) -> str:
        return f"<{self.name}, {self.dim} dimensions>"

    def cost(self, x: Sequence[float]) -> float:
        """The cost of position ``x``."""
        try:
            values = list(x)
        except TypeError:
            raise ValueError(f"a position is a list of numbers, got {x!r}") from None
        if len(values) != self.dim:
            raise ValueError(f"a position of {self.name} has {self.dim} numbers, got {x!r}")
        if not all(isinstance(v, numbers.Real) and not isinstance(v, bool) for v in values):
            raise ValueError(f"a position holds numbers, got {x!r}")
        value = self._function(values)
        if wants("evaluate"):
            emit("evaluate", x=tuple(values), value=value)
        return value


def rastrigin(x: Sequence[float]) -> float:
    """Rastrigin's function: 10·n + Σ (x_i² − 10·cos(2π·x_i)); minimum 0 at the origin."""
    return 10 * len(x) + sum(v * v - 10 * math.cos(2 * math.pi * v) for v in x)


def rastrigin_problem(dim: int = 2) -> ContinuousProblem:
    """Rastrigin's function on [−5.12, 5.12] in every dimension."""
    return ContinuousProblem(rastrigin, [(-5.12, 5.12)] * dim, f"Rastrigin {dim}D")


def _work_stations() -> tuple[tuple[float, float], ...]:
    rng = random.Random(0)
    points = []
    for cx, cy in _CLUSTERS:
        for _ in range(_PER_CLUSTER):
            x, y = rng.gauss(cx, _SPREAD), rng.gauss(cy, _SPREAD)
            points.append((min(HALL[0], max(0.0, x)), min(HALL[1], max(0.0, y))))
    return tuple(points)


WORK_STATIONS = _work_stations()
"""The 60 work stations of the hall: four clusters of 15, from ``random.Random(0)``."""


def stations_cost(x: Sequence[float]) -> float:
    """The mean distance from each work station to the nearest charging station.

    ``x`` lists the stations' coordinates: [x1, y1, x2, y2, …].
    """
    stations = [(x[i], x[i + 1]) for i in range(0, len(x), 2)]
    total = 0.0
    for px, py in WORK_STATIONS:
        total += min(math.hypot(px - sx, py - sy) for sx, sy in stations)
    return total / len(WORK_STATIONS)


def stations_problem(k: int = 3) -> ContinuousProblem:
    """``k`` charging stations on the hall; a position is [x1, y1, …, xk, yk]."""
    return ContinuousProblem(stations_cost, [(0, HALL[0]), (0, HALL[1])] * k, f"{k} stations")


def random_position(problem: ContinuousProblem, rng: random.Random) -> list[float]:
    """A position drawn uniformly from the bounds with ``rng``."""
    return [rng.uniform(lo, hi) for lo, hi in problem.bounds]
