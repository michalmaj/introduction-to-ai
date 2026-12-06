import itertools

import pytest

from introai.probability.decision import (
    DOWNTIME,
    FAULTS,
    REPAIRS,
    Repair,
    fault_distribution,
    repair_table,
)
from introai.probability.examples import repair_worked
from introai.probability.network import BayesNet, Node, robot_diagnostics
from introai.probability.reference import (
    best_action,
    enumeration_ask,
    joint_probability,
    repair_utility,
)

ALL_FOUR = {
    "battery_light_red": True,
    "charging_slow": True,
    "robot_slow": True,
    "motor_hot": True,
}


def brute_force(network, faults, evidence):
    hidden = [v for v in network.variables if v not in evidence]
    weights: dict[frozenset, float] = {}
    for values in itertools.product((True, False), repeat=len(hidden)):
        a = {**evidence, **dict(zip(hidden, values))}
        state = frozenset(f for f in faults if a[f])
        weights[state] = weights.get(state, 0.0) + joint_probability(network, a)
    total = sum(weights.values())
    return {s: w / total for s, w in weights.items()}


def decide(evidence, downtime=DOWNTIME):
    dist = fault_distribution(robot_diagnostics(), FAULTS, evidence)
    return best_action(dist, repair_table(REPAIRS, dist, downtime))[0], dist


def test_the_repairs():
    assert FAULTS == ["battery_worn", "charger_fault", "motor_overload"]
    assert DOWNTIME == 200
    assert list(REPAIRS) == [
        "wait",
        "replace_battery",
        "repair_charger",
        "reduce_load",
        "full_service",
    ]
    assert REPAIRS["wait"] == Repair(0, frozenset())
    assert REPAIRS["replace_battery"] == Repair(30, frozenset({"battery_worn"}))
    assert REPAIRS["repair_charger"] == Repair(60, frozenset({"charger_fault"}))
    assert REPAIRS["reduce_load"] == Repair(5, frozenset({"motor_overload"}))
    assert REPAIRS["full_service"] == Repair(150, frozenset(FAULTS))


def test_fault_distribution_matches_brute_force_in_a_readable_order():
    net = robot_diagnostics()
    for evidence in [{}, {"battery_light_red": True}, ALL_FOUR, {"robot_slow": False}]:
        dist = fault_distribution(net, FAULTS, evidence)
        assert list(dist) == [
            frozenset(c) for r in range(4) for c in itertools.combinations(FAULTS, r)
        ]
        assert dist == pytest.approx(brute_force(net, FAULTS, evidence))


def test_fault_distribution_uses_the_given_ask_and_skips_impossible_branches():
    calls = []

    def ask(network, query, evidence):
        calls.append(query)
        evidence["changed"] = True  # a careless ask must not leak into later calls
        evidence.pop("changed")
        return enumeration_ask(network, query, evidence)

    net = robot_diagnostics()
    fault_distribution(net, FAULTS, {"motor_hot": True}, ask)
    assert len(calls) == 7
    certain = BayesNet([Node("a", (), {(): 1.0}), Node("b", ("a",), {(True,): 0.5, (False,): 0.5})])
    dist = fault_distribution(certain, ["a", "b"], {})
    assert dist[frozenset()] == 0 and dist[frozenset({"a"})] == pytest.approx(0.5)
    fixed = fault_distribution(net, FAULTS, {"battery_worn": True})
    assert sum(p for s, p in fixed.items() if "battery_worn" not in s) == 0


def test_repair_table_charges_downtime_through_the_utility():
    states = [frozenset(), frozenset({"battery_worn", "charger_fault"})]
    table = repair_table(REPAIRS, states, 100)
    assert list(table) == list(REPAIRS)
    assert table["replace_battery"] == {states[0]: -30, states[1]: -130}
    assert table["full_service"] == {states[0]: -150, states[1]: -150}
    doubled = repair_table(REPAIRS, states, 100, lambda r, f, d: 2 * repair_utility(r, f, d))
    assert doubled["wait"][states[1]] == -200


@pytest.mark.parametrize(
    "evidence, action, likeliest",
    [
        ({"battery_light_red": True}, "replace_battery", {"battery_worn"}),
        ({"battery_light_red": True, "charging_slow": True}, "replace_battery", {"charger_fault"}),
        ({"robot_slow": True}, "reduce_load", {"motor_overload"}),
        ({"robot_slow": True, "motor_hot": True}, "reduce_load", {"motor_overload"}),
        (ALL_FOUR, "full_service", {"charger_fault", "motor_overload"}),
    ],
)
def test_the_repair_decisions(evidence, action, likeliest):
    best, dist = decide(evidence)
    assert best == action
    assert max(dist, key=dist.get) == frozenset(likeliest)


def test_a_cheap_repair_of_a_less_likely_fault():
    best, dist = decide({"battery_light_red": True, "charging_slow": True})
    assert round(dist[frozenset({"charger_fault"})], 3) == 0.414
    assert dist[frozenset({"battery_worn"})] < dist[frozenset({"charger_fault"})]
    assert best == "replace_battery"


@pytest.mark.parametrize(
    "downtime, action",
    [(20, "wait"), (50, "wait"), (100, "replace_battery"), (200, "replace_battery"),
     (500, "full_service")],
)  # fmt: skip
def test_the_decision_depends_on_the_cost_of_downtime(downtime, action):
    assert decide({"robot_slow": True, "battery_light_red": True}, downtime)[0] == action


def test_the_worked_repair_example():
    example = repair_worked()
    assert example.distribution == pytest.approx(
        fault_distribution(robot_diagnostics(), FAULTS, {"battery_light_red": True})
    )
    assert list(example.utilities) == list(REPAIRS)
    assert best_action(example.distribution, example.utilities)[0] == "replace_battery"
