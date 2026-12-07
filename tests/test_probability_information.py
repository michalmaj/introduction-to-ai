import itertools
import random

import pytest

from introai.probability.decision import (
    DOWNTIME,
    FAULTS,
    REPAIRS,
    TESTS,
    Consultation,
    consult,
    fault_distribution,
    repair_decider,
    repair_table,
    two_state_problem,
)
from introai.probability.examples import shortcut_worked, vpi_exercise, vpi_worked
from introai.probability.network import robot_diagnostics
from introai.probability.reference import (
    best_action,
    best_test,
    enumeration_ask,
    joint_probability,
    prior_sample,
    value_of_information,
)

SYMPTOMS = ["battery_light_red", "charging_slow", "robot_slow", "motor_hot"]
NET = robot_diagnostics()
DECIDE = repair_decider(NET)


def joint_sum(evidence):
    hidden = [v for v in NET.variables if v not in evidence]
    return sum(
        joint_probability(NET, {**evidence, **dict(zip(hidden, values))})
        for values in itertools.product((True, False), repeat=len(hidden))
    )


def best_eu(evidence):
    """max over repairs of the expected utility, by summing the joint."""
    weights = {}
    hidden = [v for v in NET.variables if v not in evidence]
    for values in itertools.product((True, False), repeat=len(hidden)):
        a = {**evidence, **dict(zip(hidden, values))}
        state = frozenset(f for f in FAULTS if a[f])
        weights[state] = weights.get(state, 0.0) + joint_probability(NET, a)
    total = sum(weights.values())
    dist = {s: w / total for s, w in weights.items()}
    return best_action(dist, repair_table(REPAIRS, dist, DOWNTIME))[1]


def vpi_by_summing(evidence, variable):
    p = joint_sum({**evidence, variable: True}) / joint_sum(evidence)
    return (
        p * best_eu({**evidence, variable: True})
        + (1 - p) * best_eu({**evidence, variable: False})
        - best_eu(evidence)
    )


def test_the_tests():
    assert TESTS == {
        "measure_motor": ("motor_hot", 2),
        "test_drive": ("robot_slow", 5),
        "test_battery": ("battery_worn", 10),
        "test_charger": ("charger_fault", 10),
        "test_charging": ("charging_slow", 15),
    }


def test_repair_decider_picks_the_best_repair():
    for evidence in [{}, {"battery_light_red": True}, {s: True for s in SYMPTOMS}]:
        dist = fault_distribution(NET, FAULTS, evidence)
        assert DECIDE(evidence) == pytest.approx(
            best_action(dist, repair_table(REPAIRS, dist, DOWNTIME))
        )
    assert DECIDE({})[0] == "reduce_load"  # overloads are common: 10% of robots
    assert DECIDE({s: False for s in SYMPTOMS})[0] == "wait"
    assert DECIDE({"battery_light_red": True, "charging_slow": True})[0] == "replace_battery"
    cheap = repair_decider(NET, downtime=20)
    assert cheap({"battery_light_red": True})[0] == "wait"


def test_repair_decider_remembers_its_answers():
    calls = []

    def ask(network, query, evidence):
        calls.append(query)
        return enumeration_ask(network, query, evidence)

    decide = repair_decider(NET, ask=ask)
    evidence = {"battery_light_red": True, "robot_slow": False}
    first = decide(evidence)
    n = len(calls)
    assert n > 0
    assert decide({"robot_slow": False, "battery_light_red": True}) == first
    assert len(calls) == n
    assert evidence == {"battery_light_red": True, "robot_slow": False}


def test_two_state_problems():
    for example, variable, state, vpi in [
        (vpi_worked(), "blocked", "blocked", 2.2),
        (vpi_exercise(), "slippery", "slippery", 5.4),
    ]:
        network, decide = two_state_problem(example, variable, state)
        assert network.variables == [variable]
        assert decide({}) == pytest.approx(best_action(example.distribution, example.utilities))
        for value in (True, False):
            known = {s: float((s == state) == value) for s in example.distribution}
            assert decide({variable: value}) == pytest.approx(best_action(known, example.utilities))
        assert value_of_information(network, {}, variable, enumeration_ask, decide) == (
            pytest.approx(vpi)
        )


def test_the_vpi_examples():
    worked = vpi_worked()
    assert worked == shortcut_worked()
    ramp = vpi_exercise()
    assert ramp.distribution == {"dry": 0.7, "slippery": 0.3}
    assert ramp.utilities == {
        "ramp": {"dry": -4, "slippery": -30},
        "lift": {"dry": -12, "slippery": -12},
    }
    action, eu = best_action(ramp.distribution, ramp.utilities)
    assert (action, round(eu, 1)) == ("ramp", -11.8)
    with_info = sum(p * max(t[s] for t in ramp.utilities.values())
                    for s, p in ramp.distribution.items())  # fmt: skip
    assert round(with_info, 1) == -6.4


def test_value_of_information_on_the_diagnostics_network():
    for evidence in [
        {},
        {"battery_light_red": True},
        {"battery_light_red": True, "charging_slow": True},
        {s: True for s in SYMPTOMS},
        {"robot_slow": True, "motor_hot": False},
    ]:
        for variable in NET.variables:
            if variable in evidence:
                continue
            value = value_of_information(NET, evidence, variable, enumeration_ask, DECIDE)
            assert value == pytest.approx(vpi_by_summing(evidence, variable), abs=1e-9)


def test_value_of_information_numbers_of_lesson_6_5():
    def vpis(evidence, variables):
        return {
            v: round(value_of_information(NET, evidence, v, enumeration_ask, DECIDE), 1)
            for v in variables
        }

    light = {"battery_light_red": True}
    assert vpis(light, ["charger_fault", "battery_worn", "motor_hot", "robot_slow"]) == {
        "charger_fault": 22.6,
        "battery_worn": 21.7,
        "motor_hot": 4.5,
        "robot_slow": 0.0,
    }
    charging = {"battery_light_red": True, "charging_slow": True}
    assert vpis(charging, ["charger_fault", "battery_worn", "motor_hot", "robot_slow"]) == {
        "charger_fault": 68.0,
        "battery_worn": 66.9,
        "motor_hot": 4.6,
        "robot_slow": 0.0,
    }
    four = {s: True for s in SYMPTOMS}
    assert vpis(four, ["battery_worn", "charger_fault", "motor_overload"]) == {
        "battery_worn": 0.0,
        "charger_fault": 0.0,
        "motor_overload": 5.3,
    }


def test_value_of_information_is_never_negative_and_keeps_the_evidence():
    rng = random.Random(8)
    for _ in range(40):
        known = rng.sample(NET.variables, rng.randint(0, 4))
        sample = prior_sample(NET, rng)
        evidence = {v: sample[v] for v in known}
        before = dict(evidence)
        variable = rng.choice([v for v in NET.variables if v not in evidence])
        assert value_of_information(NET, evidence, variable, enumeration_ask, DECIDE) >= -1e-9
        assert evidence == before


def test_best_test():
    light = {"battery_light_red": True}
    name, net = best_test(NET, light, TESTS, enumeration_ask, DECIDE)
    assert name == "test_charger"  # not the cheapest
    assert net == pytest.approx(
        value_of_information(NET, light, "charger_fault", enumeration_ask, DECIDE) - 10
    )
    known = {**light, "charger_fault": False}
    assert best_test(NET, known, TESTS, enumeration_ask, DECIDE)[0] != "test_charger"
    assert best_test(NET, {s: True for s in SYMPTOMS}, TESTS, enumeration_ask, DECIDE) is None
    # worth 4.5 minutes, costs 5
    assert best_test(NET, light, {"motor": ("motor_hot", 5)}, enumeration_ask, DECIDE) is None
    assert best_test(NET, light, {"motor": ("motor_hot", 4)}, enumeration_ask, DECIDE)[0] == (
        "motor"
    )
    twins = {"a": ("charger_fault", 10), "b": ("charger_fault", 10)}
    assert best_test(NET, light, twins, enumeration_ask, DECIDE)[0] == "a"
    twins = {"b": ("charger_fault", 10), "a": ("charger_fault", 10)}
    assert best_test(NET, light, twins, enumeration_ask, DECIDE)[0] == "b"
    assert best_test(NET, light, {}, enumeration_ask, DECIDE) is None
    assert light == {"battery_light_red": True}


FREE = ["battery_light_red", "robot_slow"]


def a_robot(**values):
    robot = {v: False for v in NET.variables}
    robot.update(values)
    return robot


def test_consult_without_tests():
    robot = a_robot(battery_worn=True, power_fault=True, battery_light_red=True)
    result = consult(robot, FREE, "none", network=NET, decide=DECIDE)
    assert isinstance(result, Consultation)
    action = DECIDE({"battery_light_red": True, "robot_slow": False})[0]
    assert result.tests == [] and result.test_minutes == 0 and result.action == action
    left = frozenset({"battery_worn"}) - REPAIRS[action].fixes
    assert result.minutes_lost == REPAIRS[action].cost + (DOWNTIME if left else 0)


def test_consult_with_every_test():
    robot = a_robot(charger_fault=True, power_fault=True, battery_light_red=True,
                    charging_slow=True, robot_slow=True)  # fmt: skip
    result = consult(robot, FREE, "all", network=NET, decide=DECIDE)
    assert result.tests == ["measure_motor", "test_battery", "test_charger", "test_charging"]
    assert result.test_minutes == 37
    assert result.action == "repair_charger"  # every fault is known
    assert result.minutes_lost == 37 + 60


def test_consult_testing_while_it_pays():
    robot = a_robot(battery_worn=True, power_fault=True, battery_light_red=True)
    chosen = []

    def choose(network, evidence, tests, ask, decide):
        found = best_test(network, evidence, tests, ask, decide)
        chosen.append((dict(evidence), found))
        return found

    result = consult(robot, FREE, "myopic", network=NET, decide=DECIDE, choose=choose)
    assert chosen[-1][1] is None
    assert result.tests == [found[0] for _, found in chosen[:-1]]
    assert result.tests  # a red light alone is worth a test
    assert result.test_minutes == sum(TESTS[t][1] for t in result.tests)
    assert result.action == "replace_battery"
    assert result.minutes_lost == result.test_minutes + 30
    for evidence, _ in chosen:
        assert all(evidence[v] == robot[v] for v in evidence)


def test_consult_rejects_an_unknown_policy():
    with pytest.raises(ValueError, match="policy"):
        consult(a_robot(), FREE, "guess", network=NET, decide=DECIDE)


def test_testing_while_it_pays_loses_the_fewest_minutes():
    """The story of lesson 6.5, on a smaller sample than the notebook's."""
    rng = random.Random(4)
    robots = [r for r in (prior_sample(NET, rng) for _ in range(600))
              if r["battery_light_red"] or r["robot_slow"]]  # fmt: skip
    mean = {
        policy: sum(
            consult(r, FREE, policy, network=NET, decide=DECIDE).minutes_lost for r in robots
        )
        / len(robots)  # fmt: skip
        for policy in ("none", "myopic", "all")
    }
    assert mean["myopic"] < mean["none"] < mean["all"]
