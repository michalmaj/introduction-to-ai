import itertools
import random

import pytest

from introai.probability.decision import Repair
from introai.probability.examples import (
    NETWORKS,
    PROBABILITY_EXAMPLES,
    PROBABILITY_EXERCISES,
    alarm_exercise,
    alarm_worked,
    battery_exercise,
    joint_exercise,
    joint_exercise_assignment,
    joint_worked,
    overload_worked,
    shortcut_exercise,
    shortcut_worked,
)
from introai.probability.network import BayesNet, Node, random_network, robot_diagnostics
from introai.probability.reference import (
    best_action,
    enumeration_ask,
    expected_utility,
    joint_probability,
    likelihood_weighting,
    normalize,
    posterior,
    prior_sample,
    probability,
    rejection_sampling,
    repair_utility,
    update_all,
)

SENSOR = {
    "fault": {"alarm": 0.95, "silence": 0.05},
    "healthy": {"alarm": 0.05, "silence": 0.95},
}


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol


def completions(network, fixed):
    hidden = [v for v in network.variables if v not in fixed]
    for values in itertools.product((True, False), repeat=len(hidden)):
        yield {**fixed, **dict(zip(hidden, values))}


def by_summing(network, query, evidence):
    q = {
        v: sum(joint_probability(network, a) for a in completions(network, {**evidence, query: v}))
        for v in (True, False)
    }
    total = q[True] + q[False]
    return {v: q[v] / total for v in q}


# --- 6.1 --------------------------------------------------------------------------------


def test_normalize():
    assert normalize({"a": 1, "b": 3}) == {"a": 0.25, "b": 0.75}
    assert normalize({"a": 0.0, "b": 2.0, "c": 2.0}) == {"a": 0.0, "b": 0.5, "c": 0.5}
    dist = {"a": 0.2, "b": 0.6}
    assert normalize(dist) == pytest.approx({"a": 0.25, "b": 0.75})
    assert dist == {"a": 0.2, "b": 0.6}
    with pytest.raises(ValueError, match="0"):
        normalize({"a": 0.0, "b": 0.0})


def test_posterior_and_the_base_rate():
    after = posterior({"fault": 0.01, "healthy": 0.99}, SENSOR, "alarm")
    assert after["fault"] == pytest.approx(0.0095 / 0.059)
    assert round(after["fault"], 3) == 0.161
    assert round(posterior({"fault": 0.05, "healthy": 0.95}, SENSOR, "alarm")["fault"], 3) == 0.5
    with pytest.raises(ValueError):
        posterior({"fault": 0.5, "healthy": 0.5}, {"fault": {"x": 0}, "healthy": {"x": 0}}, "x")


def test_update_all_in_any_order_and_back_to_the_base_rate():
    prior = {"fault": 0.1, "healthy": 0.9}
    assert update_all(prior, SENSOR, []) == prior
    readings = ["alarm", "alarm", "silence", "alarm"]
    results = {
        round(update_all(prior, SENSOR, list(p))["fault"], 12)
        for p in itertools.permutations(readings)
    }
    assert len(results) == 1
    assert update_all(prior, SENSOR, ["alarm", "silence"])["fault"] == pytest.approx(0.1)


def readings_to_reach(prior, hit, false_alarm, target=0.99):
    likelihood = {
        "fault": {"alarm": hit, "silence": 1 - hit},
        "healthy": {"alarm": false_alarm, "silence": 1 - false_alarm},
    }
    belief, n = {"fault": prior, "healthy": 1 - prior}, 0
    while belief["fault"] < target:
        belief, n = posterior(belief, likelihood, "alarm"), n + 1
    return n


def test_readings_needed_for_0_99():
    assert readings_to_reach(0.01, 0.95, 0.05) == 4
    assert readings_to_reach(0.01, 0.99, 0.01) == 2
    assert readings_to_reach(0.2, 0.7, 0.3) == 8


def marginals(example):
    t = example.table
    a = t[(True, True)] + t[(True, False)]
    b = t[(True, True)] + t[(False, True)]
    return a, b, t[(True, True)] / b, t[(True, False)] / (1 - b)


def test_the_joint_tables():
    worked = joint_worked()
    assert close(sum(worked.table.values()), 1)
    a, b, a_given_b, a_given_not_b = marginals(worked)
    assert (round(a, 3), round(b, 3), round(a_given_b, 3), round(a_given_not_b, 3)) == (
        0.15,
        0.25,
        0.4,
        0.067,
    )
    assert not close(a * b, worked.table[(True, True)])
    exercise = joint_exercise()
    assert close(sum(exercise.table.values()), 1)
    assert tuple(round(x, 3) for x in marginals(exercise)) == (0.2, 0.26, 0.692, 0.027)


def test_the_sensor_examples():
    worked = alarm_worked()
    assert worked.readings == ["alarm", "alarm"]
    assert round(update_all(worked.prior, worked.likelihood, ["alarm"])["fault"], 3) == 0.161
    assert round(update_all(worked.prior, worked.likelihood, worked.readings)["fault"], 3) == 0.785
    exercise = alarm_exercise()
    after = [
        update_all(exercise.prior, exercise.likelihood, r)["fault"]
        for r in (["alarm"], ["alarm", "alarm"], ["alarm", "silence"])
    ]
    assert [round(x, 3) for x in after] == [0.308, 0.64, 0.1]


# --- 6.2 --------------------------------------------------------------------------------


def test_probability_reads_the_table():
    net = robot_diagnostics()
    assert probability(net, "battery_worn", True, {}) == 0.05
    assert probability(net, "battery_worn", False, {"motor_hot": True}) == pytest.approx(0.95)
    a = {"power_fault": False, "motor_overload": True, "battery_worn": True}
    assert probability(net, "robot_slow", True, a) == 0.80
    assert probability(net, "robot_slow", False, a) == pytest.approx(0.20)


def test_the_joint_sums_to_one_and_the_exercise_assignment():
    net = robot_diagnostics()
    assert close(sum(joint_probability(net, a) for a in completions(net, {})), 1)
    example = joint_exercise_assignment()
    assert set(example.assignment) == set(net.variables)
    assert round(joint_probability(example.network, example.assignment), 4) == 0.0166


def test_enumeration_on_the_diagnostics_network():
    net = robot_diagnostics()

    def ask(query, **evidence):
        result = enumeration_ask(net, query, evidence)
        assert close(result[True] + result[False], 1)
        return round(result[True], 3)

    assert ask("battery_worn", battery_light_red=True) == 0.45
    assert ask("charger_fault", power_fault=True) == 0.233
    assert ask("charger_fault", power_fault=True, battery_worn=True) == 0.022
    assert ask("motor_overload", robot_slow=True) == 0.486
    assert ask("motor_overload", robot_slow=True, battery_light_red=True) == 0.167
    assert ask("battery_worn") == 0.05
    assert ask("power_fault", battery_light_red=False) < ask("power_fault")


def test_the_worked_and_exercise_networks():
    worked = overload_worked()
    answers = [enumeration_ask(worked.network, worked.query, e)[True] for e in worked.evidence]
    assert [round(x, 3) for x in answers] == [0.609, 0.926]
    exercise = battery_exercise()
    answers = [
        enumeration_ask(exercise.network, exercise.query, e)[True] for e in exercise.evidence
    ]
    assert [round(x, 3) for x in answers] == [0.63, 0.117]


def test_enumeration_matches_summing_the_joint_on_random_networks():
    rng = random.Random(0)
    for _ in range(50):
        net = random_network(rng.randint(3, 7), 3, rng)
        query = rng.choice(net.variables)
        others = [v for v in net.variables if v != query]
        evidence = {
            v: rng.random() < 0.5 for v in rng.sample(others, rng.randint(0, min(3, len(others))))
        }
        expected = by_summing(net, query, evidence)
        result = enumeration_ask(net, query, evidence)
        assert close(result[True], expected[True], 1e-12)


def test_enumeration_rejects_bad_queries_and_keeps_the_evidence():
    net = robot_diagnostics()
    evidence = {"battery_light_red": True}
    enumeration_ask(net, "battery_worn", evidence)
    assert evidence == {"battery_light_red": True}
    with pytest.raises(ValueError, match="evidence"):
        enumeration_ask(net, "battery_worn", {"battery_worn": True})
    with pytest.raises(ValueError, match="unknown"):
        enumeration_ask(net, "battery_worn", {"no_such_thing": True})
    impossible = BayesNet([Node("a", (), {(): 0.0}), Node("b", ("a",), {(True,): 1, (False,): 0})])
    with pytest.raises(ValueError, match="probability 0"):
        enumeration_ask(impossible, "a", {"b": True})


def test_sampling_approaches_the_exact_answer():
    net = robot_diagnostics()
    sample = prior_sample(net, random.Random(0))
    assert set(sample) == set(net.variables)
    evidence = {"battery_light_red": True, "charging_slow": True}
    exact = enumeration_ask(net, "charger_fault", evidence)[True]
    rejected = rejection_sampling(net, "charger_fault", evidence, 20_000, random.Random(1))
    weighted = likelihood_weighting(net, "charger_fault", evidence, 20_000, random.Random(2))
    assert 0 < rejected.used < 20_000 and weighted.used == 20_000
    assert abs(rejected.distribution[True] - exact) < 0.05
    assert abs(weighted.distribution[True] - exact) < 0.03
    assert close(weighted.distribution[True] + weighted.distribution[False], 1)
    none = rejection_sampling(net, "charger_fault", evidence, 1, random.Random(5))
    assert none.used == 0 and none.distribution is None


# --- 6.3 --------------------------------------------------------------------------------


def test_expected_utility_and_best_action():
    dist = {"open": 0.8, "blocked": 0.2}
    assert expected_utility(dist, {"open": -5, "blocked": -20, "flooded": -100}) == pytest.approx(
        -8
    )
    tables = {"a": {"open": 1, "blocked": 1}, "b": {"open": 2, "blocked": -3}}
    assert best_action(dist, tables) == ("a", pytest.approx(1.0))
    assert (
        best_action(dist, {"x": {"open": 1, "blocked": 0}, "y": {"open": 0, "blocked": 4}})[0]
        == "x"
    )
    with pytest.raises(ValueError):
        best_action(dist, {})


def test_the_shortcut_examples():
    for example, eus, best, even in [
        (shortcut_worked(), {"safe": -9, "shortcut": -8}, "shortcut", 0.267),
        (shortcut_exercise(), {"safe": -10, "shortcut": -10.3}, "safe", 0.429),
    ]:
        for action, value in eus.items():
            assert expected_utility(example.distribution, example.utilities[action]) == (
                pytest.approx(value)
            )
        assert best_action(example.distribution, example.utilities)[0] == best
        safe = example.utilities["safe"]["open"]
        fast, slow = example.utilities["shortcut"]["open"], example.utilities["shortcut"]["blocked"]
        assert round((fast - safe) / (fast - slow), 3) == even


def test_repair_utility():
    battery = Repair(30, frozenset({"battery_worn"}))
    assert repair_utility(battery, frozenset(), 200) == -30
    assert repair_utility(battery, frozenset({"battery_worn"}), 200) == -30
    assert repair_utility(battery, frozenset({"charger_fault"}), 200) == -230
    assert repair_utility(battery, frozenset({"charger_fault", "motor_overload"}), 200) == -230


def test_registries():
    assert PROBABILITY_EXERCISES <= set(PROBABILITY_EXAMPLES)
    for factory in PROBABILITY_EXAMPLES.values():
        assert factory() is not factory()
    for name, factory in NETWORKS.items():
        assert isinstance(factory(), BayesNet), name
