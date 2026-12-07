"""Small examples for module 6: worked examples and Part A exercises.

Every factory returns a fresh object.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from introai.probability import reference
from introai.probability.corridor import Corridor, Sensor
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


@dataclass
class CorridorExample:
    """A corridor, motion and sensor models, and events: "station" and "no station"
    (readings) or "move". The belief starts uniform."""

    corridor: Corridor
    motion: dict[int, float]
    sensor: Sensor
    events: list[str]

    def beliefs(
        self, predict: Callable = reference.predict, update: Callable = reference.update
    ) -> list[list[float]]:
        """The uniform start, then the belief after each event."""
        belief = [1 / self.corridor.n] * self.corridor.n
        found = [belief]
        for event in self.events:
            if event == "move":
                belief = predict(belief, self.motion)
            else:
                belief = update(belief, self.corridor.likelihood(event == "station", self.sensor))
            found.append(belief)
        return found


@dataclass
class NaiveBayesExample:
    """Training robots (symptoms, label) and query robots (symptoms)."""

    examples: list[tuple[dict[str, bool], str]]
    queries: list[dict[str, bool]]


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


def corridor_worked() -> CorridorExample:
    """Six cells with a station at cell 0: a station seen, a move, no station seen."""
    return CorridorExample(
        Corridor.from_text("S....."), {0: 0.2, 1: 0.8}, Sensor(0.9, 0.1),
        ["station", "move", "no station"],
    )  # fmt: skip


def corridor_exercise() -> CorridorExample:
    """Part A of lesson 6.4: five cells, stations at 1 and 2, the same three events."""
    return CorridorExample(
        Corridor.from_text(".SS.."), {1: 0.7, 2: 0.3}, Sensor(0.8, 0.1),
        ["station", "move", "no station"],
    )  # fmt: skip


def vpi_worked() -> DecisionExample:
    """The shortcut of lesson 6.3: is it worth knowing whether it is blocked?"""
    return shortcut_worked()


def vpi_exercise() -> DecisionExample:
    """Part A of lesson 6.5: a ramp, slippery after cleaning with p = 0.3, or the lift."""
    return DecisionExample(
        {"dry": 0.7, "slippery": 0.3},
        {"ramp": {"dry": -4, "slippery": -30}, "lift": {"dry": -12, "slippery": -12}},
    )


def _robots(names: tuple[str, str], *rows: tuple[bool, bool, str]) -> list:
    return [({names[0]: a, names[1]: b}, label) for a, b, label in rows]


def nb_worked() -> NaiveBayesExample:
    """Eight robots with a red light and slow driving."""
    examples = _robots(
        ("light", "slow"),
        (True, True, "replace_battery"),
        (False, True, "reduce_load"),
        (False, False, "wait"),
        (True, False, "replace_battery"),
        (False, False, "wait"),
        (False, True, "reduce_load"),
        (False, False, "wait"),
        (False, False, "wait"),
    )
    return NaiveBayesExample(
        examples, [{"light": True, "slow": True}, {"light": True, "slow": False}]
    )


def nb_exercise() -> NaiveBayesExample:
    """Part A of lesson 6.6: ten robots with a red light and a hot motor."""
    examples = _robots(
        ("light", "hot"),
        (True, False, "replace_battery"),
        (False, True, "reduce_load"),
        (False, False, "wait"),
        (True, False, "replace_battery"),
        (False, True, "reduce_load"),
        (False, False, "wait"),
        (True, True, "replace_battery"),
        (False, False, "wait"),
        (False, True, "reduce_load"),
        (False, True, "wait"),
    )
    return NaiveBayesExample(
        examples, [{"light": True, "hot": True}, {"light": False, "hot": True}]
    )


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
    "corridor_worked": corridor_worked,
    "corridor_exercise": corridor_exercise,
    "vpi_worked": vpi_worked,
    "vpi_exercise": vpi_exercise,
    "nb_worked": nb_worked,
    "nb_exercise": nb_exercise,
}

PROBABILITY_EXERCISES = {
    "joint_exercise",
    "alarm_exercise",
    "battery_exercise",
    "joint_exercise_assignment",
    "shortcut_exercise",
    "corridor_exercise",
    "vpi_exercise",
    "nb_exercise",
}

NETWORKS: dict[str, Callable[[], BayesNet]] = {
    "robot_diagnostics": robot_diagnostics,
    "overload_worked": lambda: overload_worked().network,
    "battery_exercise": lambda: battery_exercise().network,
}
"""Networks that ``network-tables`` and ``network-diagram`` blocks can show."""
