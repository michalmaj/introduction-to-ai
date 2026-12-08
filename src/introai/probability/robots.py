"""Robots with symptoms and the right repair, for the naive Bayes classifier of lesson 6.6.

Each robot is drawn once from the diagnostics network (``robot_diagnostics()``). Its
symptoms are the four symptom variables; its label is the right repair of lesson 6.3:
``wait`` with no fault, the repair of its only fault with one, ``full_service`` with
two or more.

The data files (``data/robots/*.csv``) have a header line, then one robot per line:
the symptoms as 0 or 1, then the label::

    battery_light_red,charging_slow,robot_slow,motor_hot,repair
    1,0,0,0,replace_battery

Module 7 draws robots from the same network, measured instead of described by symptoms
(``introai.learning.robots``).
"""

from __future__ import annotations

import random
from collections.abc import Mapping, Sequence
from pathlib import Path

from introai.probability.decision import FAULTS
from introai.probability.network import robot_diagnostics
from introai.probability.reference import prior_sample

ROBOTS_DIR = Path(__file__).resolve().parents[3] / "data" / "robots"

SYMPTOMS = ["battery_light_red", "charging_slow", "robot_slow", "motor_hot"]
"""The symptoms of the diagnostics network, in network order."""

LABELS = ["wait", "replace_battery", "repair_charger", "reduce_load", "full_service"]
"""The labels: the repairs of lesson 6.3."""

_ONE_FAULT = {
    "battery_worn": "replace_battery",
    "charger_fault": "repair_charger",
    "motor_overload": "reduce_load",
}

Row = tuple[dict[str, bool], str]


def repair_label(sample: Mapping[str, bool]) -> str:
    """The right repair for a robot with these faults."""
    faults = [f for f in FAULTS if sample[f]]
    if not faults:
        return "wait"
    if len(faults) == 1:
        return _ONE_FAULT[faults[0]]
    return "full_service"


def sample_repairs(n: int, rng: random.Random) -> list[Row]:
    """``n`` robots drawn from the diagnostics network: (symptoms, label) pairs."""
    network = robot_diagnostics()
    rows = []
    for _ in range(n):
        sample = prior_sample(network, rng)
        rows.append(({s: sample[s] for s in SYMPTOMS}, repair_label(sample)))
    return rows


def write_repairs(path: str | Path, rows: Sequence[Row]) -> None:
    """Save robots in the format of ``data/robots``."""
    lines = [",".join([*SYMPTOMS, "repair"])]
    for symptoms, label in rows:
        lines.append(",".join([*(str(int(symptoms[s])) for s in SYMPTOMS), label]))
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_repairs(path: str | Path) -> list[Row]:
    """Read robots saved by ``write_repairs``."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].split(",") != [*SYMPTOMS, "repair"]:
        raise ValueError(f"line 1: the header must be {','.join([*SYMPTOMS, 'repair'])}")
    rows = []
    for number, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        *values, label = line.split(",")
        if len(values) != len(SYMPTOMS) or not set(values) <= {"0", "1"}:
            raise ValueError(f"line {number}: expected {len(SYMPTOMS)} values 0 or 1, then a label")
        if label not in LABELS:
            raise ValueError(f"line {number}: unknown label {label!r}")
        rows.append(({s: v == "1" for s, v in zip(SYMPTOMS, values)}, label))
    return rows


def repairs_train() -> list[Row]:
    """2000 robots for training (``data/robots/repairs_train.csv``, seed 61)."""
    return read_repairs(ROBOTS_DIR / "repairs_train.csv")


def repairs_test() -> list[Row]:
    """1000 other robots for testing (``data/robots/repairs_test.csv``, seed 62)."""
    return read_repairs(ROBOTS_DIR / "repairs_test.csv")
