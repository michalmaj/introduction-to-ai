"""Repairs of a warehouse robot (lesson 6.3) and the tests before them (lesson 6.5).

A state is the set of faults a robot has (``frozenset()`` is a healthy robot). A
repair costs minutes of work and fixes some faults; a robot that still has a fault
after the repair loses a shift, ``downtime`` minutes, however many faults remain.

Before choosing a repair, a technician can run tests (``TESTS``). Each reveals one
variable of the diagnostics network and costs minutes.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass

from introai.probability.network import BayesNet, Node
from introai.probability.reference import (
    best_action,
    best_test,
    enumeration_ask,
    repair_utility,
)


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


TESTS = {
    "measure_motor": ("motor_hot", 2),
    "test_drive": ("robot_slow", 5),
    "test_battery": ("battery_worn", 10),
    "test_charger": ("charger_fault", 10),
    "test_charging": ("charging_slow", 15),
}
"""The tests of lesson 6.5: {name: (the variable it reveals, its cost in minutes)}."""


def repair_decider(
    network: BayesNet,
    repairs: Mapping[str, Repair] = REPAIRS,
    downtime: float = DOWNTIME,
    ask: Callable = enumeration_ask,
) -> Callable[[Mapping[str, bool]], tuple[str, float]]:
    """``decide(evidence) -> (best repair, its expected utility)`` for ``network``.

    The answers are remembered, so asking again about the same evidence is free.
    """
    known: dict[frozenset, tuple[str, float]] = {}

    def decide(evidence: Mapping[str, bool]) -> tuple[str, float]:
        key = frozenset(evidence.items())
        if key not in known:
            dist = fault_distribution(network, FAULTS, evidence, ask)
            known[key] = best_action(dist, repair_table(repairs, dist, downtime))
        return known[key]

    return decide


def two_state_problem(
    example, variable: str, when_true: str
) -> tuple[BayesNet, Callable[[Mapping[str, bool]], tuple[str, float]]]:
    """A one-variable network and ``decide`` for a decision with two states.

    ``example`` is a ``DecisionExample``; ``variable`` is true in the state ``when_true``.
    """
    p = example.distribution[when_true]
    network = BayesNet([Node(variable, (), {(): p})])

    def decide(evidence: Mapping[str, bool]) -> tuple[str, float]:
        if variable in evidence:
            dist = {s: float((s == when_true) == evidence[variable]) for s in example.distribution}
        else:
            dist = dict(example.distribution)
        return best_action(dist, example.utilities)

    return network, decide


@dataclass
class Consultation:
    """What happened to one robot: the tests run, their minutes, the repair chosen and
    the minutes lost in all (tests, the repair, and the downtime if a fault remains)."""

    tests: list[str]
    test_minutes: float
    action: str
    minutes_lost: float


POLICIES = ("none", "myopic", "all")


def consult(
    robot: Mapping[str, bool],
    free: Iterable[str],
    policy: str,
    *,
    network: BayesNet,
    decide: Callable,
    tests: Mapping[str, tuple[str, float]] = TESTS,
    ask: Callable = enumeration_ask,
    choose: Callable = best_test,
    repairs: Mapping[str, Repair] = REPAIRS,
    downtime: float = DOWNTIME,
) -> Consultation:
    """Diagnose one robot whose true values are ``robot``.

    The variables in ``free`` are observed at no cost. Then, by ``policy``:

    - ``"none"``: no tests;
    - ``"myopic"``: run ``choose(network, evidence, tests, ask, decide)`` until it
      returns None (``best_test`` runs a test while its VPI is larger than its cost);
    - ``"all"``: every test whose variable is not known yet, in the order of ``tests``.
    """
    if policy not in POLICIES:
        raise ValueError(f"unknown policy {policy!r}; use one of {', '.join(POLICIES)}")
    evidence = {v: robot[v] for v in free}
    done: list[str] = []
    if policy == "all":
        done = [name for name, (variable, _) in tests.items() if variable not in evidence]
    elif policy == "myopic":
        while (found := choose(network, dict(evidence), tests, ask, decide)) is not None:
            variable = tests[found[0]][0]
            if variable in evidence:
                raise ValueError(f"{found[0]!r} was chosen, but {variable!r} is already known")
            done.append(found[0])
            evidence[variable] = robot[variable]
    for name in done:
        evidence[tests[name][0]] = robot[tests[name][0]]
    minutes = sum(tests[name][1] for name in done)
    action = decide(evidence)[0]
    faults = frozenset(f for f in FAULTS if robot[f])
    lost = minutes - repair_utility(repairs[action], faults, downtime)
    return Consultation(done, minutes, action, lost)
