"""Delivery routes and their energy (lesson 7.6).

Before a delivery a robot must know whether its battery lasts. Each route has a length
[m] and a load [kg]; the energy it took [Wh] was measured. The energy grows with the
length, with the load, and with both together (a heavy load costs more on every metre):

    energy = 6 + 0.03 · length + 0.1 · load + 0.006 · length · load + noise,

with normal noise of standard deviation 2.5 Wh (6 Wh is spent on every route: starting,
stopping, the sensors). The data files
(``data/routes/routes_*.csv``) have a header line, then one route per line::

    length,load,energy
    120,12.5,16.4

An example is a pair ``(features, energy)``: ``features`` is ``(length, load)``.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from pathlib import Path

ROUTES_DIR = Path(__file__).resolve().parents[3] / "data" / "routes"
"""``data/routes``: the routes for training and for testing."""

FEATURES = ("length", "load")
"""The features, in the order of every features tuple."""

UNITS = {"length": "m", "load": "kg", "energy": "Wh"}

NOISE = 2.5
"""The standard deviation of the measurement noise, in Wh."""

Example = tuple[tuple[float, ...], float]

_HEADER = "length,load,energy"


def energy(length: float, load: float) -> float:
    """The energy of a route without noise, in Wh."""
    return 6 + 0.03 * length + 0.1 * load + 0.006 * length * load


def sample_routes(n: int, rng: random.Random) -> list[Example]:
    """``n`` routes: length 20–200 m (whole metres), load 0–30 kg (steps of 0.5 kg), and
    the measured energy rounded to 0.1 Wh."""
    rows = []
    for _ in range(n):
        length = float(rng.randint(20, 200))
        load = rng.randint(0, 60) / 2
        measured = round(energy(length, load) + rng.gauss(0, NOISE), 1)
        rows.append(((length, load), measured))
    return rows


def write_routes(path: str | Path, rows: Sequence[Example]) -> None:
    """Save routes in the format of ``data/routes/routes_*.csv``."""
    lines = [_HEADER]
    for (length, load), measured in rows:
        lines.append(f"{int(length)},{load:.1f},{measured:.1f}")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_routes(path: str | Path) -> list[Example]:
    """Read routes saved by ``write_routes``. Errors name the line."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != _HEADER:
        raise ValueError(f"line 1: the header must be {_HEADER}")
    rows = []
    for number, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        parts = line.strip().split(",")
        if len(parts) != 3:
            raise ValueError(f"line {number}: expected a length, a load and an energy")
        try:
            length, load, measured = (float(p) for p in parts)
        except ValueError:
            raise ValueError(f"line {number}: the values must be numbers") from None
        rows.append(((length, load), measured))
    return rows


def routes_train() -> list[Example]:
    """300 routes for training (``data/routes/routes_train.csv``, seed 91)."""
    return read_routes(ROUTES_DIR / "routes_train.csv")


def routes_test() -> list[Example]:
    """200 other routes for testing (``data/routes/routes_test.csv``, seed 92)."""
    return read_routes(ROUTES_DIR / "routes_test.csv")


def with_product(examples: Sequence[Example]) -> list[Example]:
    """The same routes with a third feature, length × load."""
    return [((*features, features[0] * features[1]), target) for features, target in examples]
