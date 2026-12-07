"""A loop corridor with charging stations, for the Bayes filter of lesson 6.4.

Cells are numbered 0 … n − 1 around a loop: after cell n − 1 comes cell 0. Some cells
have a charging station, which the robot's sensor can notice. A belief is a list of n
probabilities, one per cell.

- A motion model is a dict {step: probability}: the robot asks to move one cell, and
  the wheels slip, so it may stay (step 0) or overshoot (step 2).
- A sensor model gives P(station seen | at a station) = ``hit`` and
  P(station seen | elsewhere) = ``false_alarm``.

Corridor files (``data/corridors/*.txt``) hold one line of cells, ``.`` for floor and
``S`` for a station. ``#`` starts a comment and blank lines are skipped::

    # stations at cells 3, 4 and 10
    ...SS.....S.........
"""

from __future__ import annotations

import random
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

from introai.probability import reference

CORRIDORS_DIR = Path(__file__).resolve().parents[3] / "data" / "corridors"


@dataclass(frozen=True)
class Sensor:
    """P(station seen | at a station) and P(station seen | elsewhere)."""

    hit: float
    false_alarm: float

    def __post_init__(self) -> None:
        for p in (self.hit, self.false_alarm):
            if not 0 <= p <= 1:
                raise ValueError(f"probability {p} is outside [0, 1]")


@dataclass(frozen=True)
class Corridor:
    """A loop of ``n`` cells with charging stations on the cells in ``stations``."""

    n: int
    stations: tuple[int, ...]

    def __init__(self, n: int, stations: Iterable[int]) -> None:
        stations = list(stations)
        if n < 1:
            raise ValueError("a corridor needs at least one cell")
        for cell in stations:
            if not 0 <= cell < n:
                raise ValueError(f"station {cell} is outside the corridor (cells 0 … {n - 1})")
        if len(set(stations)) != len(stations):
            raise ValueError("a station is listed twice")
        object.__setattr__(self, "n", n)
        object.__setattr__(self, "stations", tuple(sorted(stations)))

    @classmethod
    def from_text(cls, text: str) -> Corridor:
        """Read a corridor: one line of ``.`` and ``S``, comments after ``#``."""
        found: list[tuple[int, str]] = []
        for number, raw in enumerate(text.splitlines(), 1):
            line = raw.split("#", 1)[0].strip()
            if line:
                found.append((number, line))
        if not found:
            raise ValueError("the corridor has no cells")
        if len(found) > 1:
            raise ValueError(f"line {found[1][0]}: a corridor is one line of '.' and 'S'")
        number, line = found[0]
        for symbol in line:
            if symbol not in ".S":
                raise ValueError(
                    f"line {number}: {symbol!r} is not a cell ('.' floor, 'S' a station)"
                )
        return cls(len(line), [i for i, symbol in enumerate(line) if symbol == "S"])

    @classmethod
    def from_file(cls, path: str | Path) -> Corridor:
        return cls.from_text(Path(path).read_text(encoding="utf-8"))

    def __str__(self) -> str:
        return "".join("S" if i in self.stations else "." for i in range(self.n))

    def likelihood(self, seen: bool, sensor: Sensor) -> list[float]:
        """P(reading | robot in cell i) for every cell i; ``seen`` is True for "station"."""
        at = sensor.hit if seen else 1 - sensor.hit
        elsewhere = sensor.false_alarm if seen else 1 - sensor.false_alarm
        return [at if i in self.stations else elsewhere for i in range(self.n)]


def warehouse_loop() -> Corridor:
    """The 20-cell loop of lesson 6.4, ``data/corridors/warehouse_loop.txt``."""
    return Corridor.from_file(CORRIDORS_DIR / "warehouse_loop.txt")


def sample_step(motion: Mapping[int, float], rng: random.Random) -> int:
    """Draw a step from a motion model {step: probability}."""
    if not motion or any(p < 0 for p in motion.values()) or abs(sum(motion.values()) - 1) > 1e-9:
        raise ValueError("a motion model maps steps to probabilities that sum to 1")
    r, total = rng.random(), 0.0
    for step, p in motion.items():
        total += p
        if r < total:
            return step
    return step  # rounding left r just above the sum


@dataclass
class FilterRun:
    """One simulated run: true positions, readings and the filter's beliefs.

    ``positions[0]`` and ``beliefs[0]`` (uniform) come before the first step; step t
    moves the robot to ``positions[t]``, reads ``readings[t - 1]`` and gives
    ``beliefs[t]``.
    """

    positions: list[int]
    readings: list[bool]
    beliefs: list[list[float]]

    def most_likely(self) -> list[int]:
        """The cell with the largest belief at each step (the first on a tie)."""
        return [max(range(len(b)), key=b.__getitem__) for b in self.beliefs]

    def confident_step(self, threshold: float) -> tuple[int, bool] | None:
        """The first step whose largest belief exceeds ``threshold``, and whether that
        cell is the robot's true position; None if the belief never gets there."""
        for t, (belief, cell) in enumerate(zip(self.beliefs, self.most_likely())):
            if belief[cell] > threshold:
                return t, cell == self.positions[t]
        return None


def simulate(
    corridor: Corridor,
    motion: Mapping[int, float],
    sensor: Sensor,
    steps: int,
    rng: random.Random,
    predict: Callable = reference.predict,
    update: Callable = reference.update,
    start: int | None = None,
) -> FilterRun:
    """Move a robot around the loop and track it with the filter ``predict``/``update``.

    The robot starts at ``start`` (a random cell if None); the filter starts uniform.
    """
    n = corridor.n
    if start is None:
        start = rng.randrange(n)
    elif not 0 <= start < n:
        raise ValueError(f"start {start} is outside the corridor (cells 0 … {n - 1})")
    stations = set(corridor.stations)
    seen_true, seen_false = corridor.likelihood(True, sensor), corridor.likelihood(False, sensor)
    run = FilterRun([start], [], [[1 / n] * n])
    position, belief = start, run.beliefs[0]
    for _ in range(steps):
        position = (position + sample_step(motion, rng)) % n
        seen = rng.random() < (sensor.hit if position in stations else sensor.false_alarm)
        belief = update(predict(belief, motion), list(seen_true if seen else seen_false))
        run.positions.append(position)
        run.readings.append(seen)
        run.beliefs.append(belief)
    return run
