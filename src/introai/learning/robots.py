"""The service log with measurements (module 7).

Each robot is drawn once from the diagnostics network of lesson 6.2
(``introai.probability.network.robot_diagnostics``), with the same faults and the same
labels as the robots of lesson 6.6. Instead of four symptoms 0/1, the service measured
four quantities; their values depend on the robot's faults, with noise:

- ``voltage`` [V]: lower with a worn battery;
- ``charge_minutes`` [min]: longer with a charger fault, a little longer with a worn
  battery;
- ``speed`` [m/s]: lower with a power fault and lower with an overloaded motor;
- ``motor_temp`` [°C]: higher with an overloaded motor.

The data files (``data/robots/measurements_*.csv``) have a header line, then one robot
per line: the four measurements, then the label::

    voltage,charge_minutes,speed,motor_temp,repair
    25.12,61,1.48,44.7,wait

An example is a pair ``(features, label)``: ``features`` is a tuple of four floats in
the order of ``FEATURES``.
"""

from __future__ import annotations

import random
from collections.abc import Mapping, Sequence
from pathlib import Path

from introai.probability.network import robot_diagnostics
from introai.probability.reference import prior_sample
from introai.probability.robots import LABELS, ROBOTS_DIR, repair_label

MEASUREMENTS_DIR = ROBOTS_DIR
"""``data/robots``: the service logs and the technician's rules."""

FEATURES = ("voltage", "charge_minutes", "speed", "motor_temp")
"""The measurements, in the order of every features tuple."""

UNITS = {"voltage": "V", "charge_minutes": "min", "speed": "m/s", "motor_temp": "°C"}

__all__ = [
    "FEATURES",
    "LABELS",
    "MEASUREMENTS_DIR",
    "UNITS",
    "Example",
    "measure",
    "measurements_test",
    "measurements_train",
    "read_measurements",
    "sample_measurements",
    "write_measurements",
]

Example = tuple[tuple[float, ...], str]

_HEADER = ",".join([*FEATURES, "repair"])
_DIGITS = (2, 0, 2, 1)


def measure(sample: Mapping[str, bool], rng: random.Random) -> tuple[float, float, float, float]:
    """The four measurements of a robot whose network variables are ``sample``."""
    if sample["battery_worn"]:
        voltage = rng.gauss(24.0, 0.6)
    else:
        voltage = rng.gauss(25.1, 0.42)
    if sample["charger_fault"]:
        minutes = rng.gauss(100, 22)
    elif sample["battery_worn"]:
        minutes = rng.gauss(70, 12)
    else:
        minutes = rng.gauss(60, 9)
    speed = 1.50 + rng.gauss(0, 0.10)
    speed -= 0.17 if sample["power_fault"] else 0
    speed -= 0.17 if sample["motor_overload"] else 0
    temp = rng.gauss(60, 9) if sample["motor_overload"] else rng.gauss(45, 6.5)
    return (round(voltage, 2), float(round(minutes)), round(speed, 2), round(temp, 1))


def sample_measurements(n: int, rng: random.Random) -> list[Example]:
    """``n`` robots: a draw from the network, then its measurements, with the same rng."""
    network = robot_diagnostics()
    rows = []
    for _ in range(n):
        sample = prior_sample(network, rng)
        rows.append((measure(sample, rng), repair_label(sample)))
    return rows


def _text(value: float, digits: int) -> str:
    return f"{value:.{digits}f}"


def write_measurements(path: str | Path, rows: Sequence[Example]) -> None:
    """Save robots in the format of ``data/robots/measurements_*.csv``."""
    lines = [_HEADER]
    for features, label in rows:
        values = [_text(v, d) for v, d in zip(features, _DIGITS, strict=True)]
        lines.append(",".join([*values, label]))
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_measurements(path: str | Path) -> list[Example]:
    """Read robots saved by ``write_measurements``. Errors name the line."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != _HEADER:
        raise ValueError(f"line 1: the header must be {_HEADER}")
    rows = []
    for number, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        *values, label = line.strip().split(",")
        if len(values) != len(FEATURES):
            raise ValueError(f"line {number}: expected {len(FEATURES)} numbers, then a label")
        try:
            features = tuple(float(v) for v in values)
        except ValueError:
            raise ValueError(f"line {number}: the measurements must be numbers") from None
        if label not in LABELS:
            raise ValueError(f"line {number}: unknown label {label!r}")
        rows.append((features, label))
    return rows


def measurements_train() -> list[Example]:
    """2000 robots for training (``data/robots/measurements_train.csv``, seed 71)."""
    return read_measurements(MEASUREMENTS_DIR / "measurements_train.csv")


def measurements_test() -> list[Example]:
    """1000 other robots for testing (``data/robots/measurements_test.csv``, seed 72)."""
    return read_measurements(MEASUREMENTS_DIR / "measurements_test.csv")
