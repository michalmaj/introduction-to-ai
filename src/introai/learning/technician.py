"""The technician's rules for the service log (lesson 7.2).

A technician who knows the robots wrote down a few thresholds and the rules of lesson
5.2. The file ``data/robots/technician.txt`` has two kinds of lines; ``#`` starts a
comment and blank lines are skipped:

- an observation, ``name: feature op value`` with ``op`` one of ``<``, ``<=``, ``>``,
  ``>=``, where ``feature`` is one of the four measurements; it holds when the
  inequality holds (``voltage < 24.3`` does not hold at 24.3, ``voltage <= 24.3`` does);
- a rule, ``a & b => c``, as in lesson 5.2.

The technician's label for a robot is the first of ``REPAIR_ORDER`` that forward
chaining concludes from the observations that hold, or ``wait`` when it concludes none.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from introai.learning.robots import FEATURES, MEASUREMENTS_DIR
from introai.logic.reference import forward_chain, forward_chain_steps
from introai.logic.rules import Rule, parse_rule

REPAIR_ORDER = ("full_service", "replace_battery", "repair_charger", "reduce_load")
"""The repairs the technician's rules conclude, the first one found wins."""

_COMPARE = {
    "<": lambda x, v: x < v,
    "<=": lambda x, v: x <= v,
    ">": lambda x, v: x > v,
    ">=": lambda x, v: x >= v,
}

_OBSERVATION = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*:\s*(\S+)\s*(\S+)\s*(\S+)\Z")


@dataclass(frozen=True)
class Threshold:
    """The observation ``name``: holds when ``feature op value`` (``op``: <, <=, >, >=)."""

    name: str
    feature: str
    op: str
    value: float

    def holds(self, features: Sequence[float]) -> bool:
        x = features[FEATURES.index(self.feature)]
        return _COMPARE[self.op](x, self.value)

    def __str__(self) -> str:
        return f"{self.name}: {self.feature} {self.op} {self.value:g}"


@dataclass(frozen=True)
class Technician:
    """The thresholds and the rules, in file order."""

    thresholds: tuple[Threshold, ...]
    rules: tuple[Rule, ...]


def _threshold(line: str, number: int) -> Threshold:
    match = _OBSERVATION.match(line)
    if not match:
        raise ValueError(f"line {number}: an observation has the form 'name: feature < value'")
    name, feature, op, value = match.groups()
    if feature not in FEATURES:
        raise ValueError(
            f"line {number}: unknown measurement {feature!r}; expected one of {', '.join(FEATURES)}"
        )
    if op not in _COMPARE:
        raise ValueError(f"line {number}: the comparison must be <, <=, > or >=, got {op!r}")
    try:
        bound = float(value)
    except ValueError:
        raise ValueError(f"line {number}: {value!r} is not a number") from None
    return Threshold(name, feature, op, bound)


def parse_technician(text: str) -> Technician:
    """Read the technician's thresholds and rules. Errors name the line."""
    thresholds: list[Threshold] = []
    rules: list[tuple[int, Rule]] = []
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if "=>" in line:
            try:
                rules.append((number, parse_rule(line)))
            except ValueError as error:
                raise ValueError(f"line {number}: {error}") from None
            continue
        threshold = _threshold(line, number)
        if any(t.name == threshold.name for t in thresholds):
            raise ValueError(f"line {number}: the observation {threshold.name!r} is repeated")
        thresholds.append(threshold)
    if not rules:
        raise ValueError("the technician has no rules")
    known = {t.name for t in thresholds} | {rule.conclusion for _, rule in rules}
    for number, rule in rules:
        for premise in rule.premises:
            if premise not in known:
                raise ValueError(
                    f"line {number}: {premise!r} is neither an observation nor the conclusion "
                    "of a rule, so it never holds"
                )
    return Technician(tuple(thresholds), tuple(rule for _, rule in rules))


def read_technician(path: str | Path) -> Technician:
    """``parse_technician`` of a file."""
    return parse_technician(Path(path).read_text(encoding="utf-8"))


def technician() -> Technician:
    """The rules of ``data/robots/technician.txt``."""
    return read_technician(MEASUREMENTS_DIR / "technician.txt")


def observations_of(tech: Technician, features: Sequence[float]) -> list[str]:
    """The observations that hold for a robot, in file order."""
    return [t.name for t in tech.thresholds if t.holds(features)]


def technician_label(tech: Technician, features: Sequence[float]) -> str:
    """The technician's repair for a robot: the first of ``REPAIR_ORDER`` concluded."""
    known = set(forward_chain(list(tech.rules), observations_of(tech, features)))
    return next((repair for repair in REPAIR_ORDER if repair in known), "wait")


def explain(tech: Technician, features: Sequence[float]) -> list[str]:
    """The rules that fired for a robot, in the order forward chaining fired them."""
    steps = forward_chain_steps(list(tech.rules), observations_of(tech, features))
    return [str(tech.rules[k - 1]) for step in steps for k in step.fired]
