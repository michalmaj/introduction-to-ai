"""Small examples for module 6: worked examples and Part A exercises.

Every factory returns a fresh object.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from introai.probability.decision import DOWNTIME, FAULTS, REPAIRS, fault_distribution, repair_table
from introai.probability.network import BayesNet, Node, parent_rows, robot_diagnostics


@dataclass
class JointExample:
    """Two binary events A and B: ``table[(a, b)] = P(A = a, B = b)``.

    ``symbols`` names the events in formulas, e.g. ("H", "S").
    """

    symbols: tuple[str, str]
    table: dict[tuple[bool, bool], float]


@dataclass
class SensorExample:
    """A prior over hypotheses, a sensor model {h: {reading: P(reading | h)}}, readings."""

    prior: dict[str, float]
    likelihood: dict[str, dict[str, float]]
    readings: list[str]


@dataclass
class QueryExample:
    """A network, a query variable, and one evidence set per question."""

    network: BayesNet
    query: str
    evidence: list[dict[str, bool]]


@dataclass
class AssignmentExample:
    """A network and a full assignment of its variables."""

    network: BayesNet
    assignment: dict[str, bool]


@dataclass
class DecisionExample:
    """A distribution over states and each action's utility in every state."""

    distribution: dict
    utilities: dict[str, dict]


def _sensor(prior: float, hit: float, false_alarm: float, readings: list[str]) -> SensorExample:
    return SensorExample(
        {"fault": prior, "healthy": round(1 - prior, 10)},
        {
            "fault": {"alarm": hit, "silence": round(1 - hit, 10)},
            "healthy": {"alarm": false_alarm, "silence": round(1 - false_alarm, 10)},
        },
        readings,
    )


def _root(name: str, p: float) -> Node:
    return Node(name, (), {(): p})


def _child(name: str, parents: tuple[str, ...], *rows: float) -> Node:
    """A node whose rows come in the order T…T, …, F…F (as in the network files)."""
    return Node(name, parents, dict(zip(parent_rows(len(parents)), rows)))


def joint_worked() -> JointExample:
    """A hot motor H and a slow robot S."""
    return JointExample(
        ("H", "S"),
        {(True, True): 0.10, (True, False): 0.05, (False, True): 0.15, (False, False): 0.70},
    )


def joint_exercise() -> JointExample:
    """Part A of lesson 6.1, exercise 1: water on a cell W and a "wet" reading R."""
    return JointExample(
        ("W", "R"),
        {(True, True): 0.18, (True, False): 0.02, (False, True): 0.08, (False, False): 0.72},
    )


def alarm_worked() -> SensorExample:
    """A fault in 1% of robots; alarms for 95% of faulty and 5% of healthy robots."""
    return _sensor(0.01, 0.95, 0.05, ["alarm", "alarm"])


def alarm_exercise() -> SensorExample:
    """Part A of lesson 6.1, exercise 2: a lidar fault in 10%; alarms 80% and 20%."""
    return _sensor(0.10, 0.80, 0.20, ["alarm", "alarm"])


def overload_worked() -> QueryExample:
    """A common cause: an overloaded motor makes it hot and the robot slow."""
    network = BayesNet(
        [
            _root("motor_overload", 0.1),
            _child("motor_hot", ("motor_overload",), 0.7, 0.05),
            _child("robot_slow", ("motor_overload",), 0.8, 0.1),
        ]
    )
    return QueryExample(
        network, "motor_overload", [{"motor_hot": True}, {"motor_hot": True, "robot_slow": True}]
    )


def battery_exercise() -> QueryExample:
    """Part A of lesson 6.2, exercise 2: a common effect (explaining away)."""
    network = BayesNet(
        [
            _root("battery_worn", 0.1),
            _root("charger_fault", 0.05),
            _child("battery_light_red", ("battery_worn", "charger_fault"), 0.95, 0.90, 0.80, 0.02),
        ]
    )
    return QueryExample(
        network,
        "battery_worn",
        [{"battery_light_red": True}, {"battery_light_red": True, "charger_fault": True}],
    )


def joint_exercise_assignment() -> AssignmentExample:
    """Part A of lesson 6.2, exercise 1: one full assignment of the diagnostics network."""
    return AssignmentExample(
        robot_diagnostics(),
        {
            "battery_worn": True,
            "charger_fault": False,
            "motor_overload": False,
            "power_fault": True,
            "battery_light_red": True,
            "charging_slow": False,
            "robot_slow": True,
            "motor_hot": False,
        },
    )


def _shortcut(safe: float, fast: float, slow: float, blocked: float) -> DecisionExample:
    return DecisionExample(
        {"open": round(1 - blocked, 10), "blocked": blocked},
        {
            "safe": {"open": -safe, "blocked": -safe},
            "shortcut": {"open": -fast, "blocked": -slow},
        },
    )


def shortcut_worked() -> DecisionExample:
    """Safe route 9 min; shortcut 5 min open, 20 min blocked, blocked with p = 0.2."""
    return _shortcut(9, 5, 20, 0.2)


def shortcut_exercise() -> DecisionExample:
    """Part A of lesson 6.3: safe 10 min; shortcut 4 or 18 min, blocked with p = 0.45."""
    return _shortcut(10, 4, 18, 0.45)


def repair_worked() -> DecisionExample:
    """The repair decision for a robot whose battery light is red."""
    dist = fault_distribution(robot_diagnostics(), FAULTS, {"battery_light_red": True})
    return DecisionExample(dist, repair_table(REPAIRS, dist, DOWNTIME))


PROBABILITY_EXAMPLES: dict[str, Callable[[], object]] = {
    "joint_worked": joint_worked,
    "joint_exercise": joint_exercise,
    "alarm_worked": alarm_worked,
    "alarm_exercise": alarm_exercise,
    "overload_worked": overload_worked,
    "battery_exercise": battery_exercise,
    "joint_exercise_assignment": joint_exercise_assignment,
    "shortcut_worked": shortcut_worked,
    "shortcut_exercise": shortcut_exercise,
    "repair_worked": repair_worked,
}

PROBABILITY_EXERCISES = {
    "joint_exercise",
    "alarm_exercise",
    "battery_exercise",
    "joint_exercise_assignment",
    "shortcut_exercise",
}

NETWORKS: dict[str, Callable[[], BayesNet]] = {
    "robot_diagnostics": robot_diagnostics,
    "overload_worked": lambda: overload_worked().network,
    "battery_exercise": lambda: battery_exercise().network,
}
"""Networks that ``network-tables`` and ``network-diagram`` blocks can show."""
