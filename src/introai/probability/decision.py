"""Repairs of a warehouse robot (lesson 6.3).

A state is the set of faults a robot has (``frozenset()`` is a healthy robot). A
repair costs minutes of work and fixes some faults; a robot that still has a fault
after the repair loses a shift, ``downtime`` minutes, however many faults remain.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass

from introai.probability.network import BayesNet
from introai.probability.reference import enumeration_ask, repair_utility


@dataclass(frozen=True)
class Repair:
    """A repair: its cost in minutes and the faults it fixes."""

    cost: float
    fixes: frozenset[str]


FAULTS = ["battery_worn", "charger_fault", "motor_overload"]
"""The faults of the diagnostics network, in network order."""

REPAIRS = {
    "wait": Repair(0, frozenset()),
    "replace_battery": Repair(30, frozenset({"battery_worn"})),
    "repair_charger": Repair(60, frozenset({"charger_fault"})),
    "reduce_load": Repair(5, frozenset({"motor_overload"})),
    "full_service": Repair(150, frozenset(FAULTS)),
}
"""The repairs of lesson 6.3, costs in minutes of lost work."""

DOWNTIME = 200
"""Minutes lost when a robot is left with a fault (a shift)."""


def fault_distribution(
    network: BayesNet,
    faults: Sequence[str],
    evidence: Mapping[str, bool],
    ask: Callable = enumeration_ask,
) -> dict[frozenset, float]:
    """P(set of faults present | evidence), by the chain rule over ``ask`` queries.

    P(f1, f2, f3 | e) = P(f1 | e) · P(f2 | e, f1) · P(f3 | e, f1, f2). States come
    healthy first, then by the number of faults, in the order of ``faults``.
    """
    found: dict[frozenset, float] = {}

    def walk(i: int, known: dict[str, bool], p: float) -> None:
        if i == len(faults):
            found[frozenset(f for f in faults if known[f])] = p
            return
        fault = faults[i]
        if fault in evidence:
            dist = {v: 1.0 if v == evidence[fault] else 0.0 for v in (True, False)}
        elif p == 0:
            dist = {True: 0.0, False: 0.0}
        else:
            dist = ask(network, fault, {**evidence, **known})
        for value in (True, False):
            walk(i + 1, {**known, fault: value}, p * dist[value])

    walk(0, {}, 1.0)
    order = [
        frozenset(c) for r in range(len(faults) + 1) for c in itertools.combinations(faults, r)
    ]
    return {state: found[state] for state in order}


def repair_table(
    repairs: Mapping[str, Repair],
    states: Iterable[frozenset],
    downtime: float,
    utility: Callable = repair_utility,
) -> dict[str, dict[frozenset, float]]:
    """The utility of each repair in each state: {action: {state: utility}}."""
    states = list(states)
    return {
        action: {state: utility(repair, state, downtime) for state in states}
        for action, repair in repairs.items()
    }
