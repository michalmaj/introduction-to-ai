import itertools
import random

import pytest

from introai.probability.decision import FAULTS
from introai.probability.examples import nb_exercise, nb_worked
from introai.probability.reference import class_posterior, classify, train
from introai.probability.robots import (
    LABELS,
    ROBOTS_DIR,
    SYMPTOMS,
    read_repairs,
    repair_label,
    repairs_test,
    repairs_train,
    sample_repairs,
    write_repairs,
)


def robot(**faults):
    return {f: faults.get(f, False) for f in FAULTS}


def test_symptoms_and_labels():
    assert SYMPTOMS == ["battery_light_red", "charging_slow", "robot_slow", "motor_hot"]
    assert LABELS == ["wait", "replace_battery", "repair_charger", "reduce_load", "full_service"]


@pytest.mark.parametrize(
    "faults, label",
    [
        ({}, "wait"),
        ({"battery_worn": True}, "replace_battery"),
        ({"charger_fault": True}, "repair_charger"),
        ({"motor_overload": True}, "reduce_load"),
        ({"battery_worn": True, "motor_overload": True}, "full_service"),
        ({f: True for f in FAULTS}, "full_service"),
    ],
)
def test_repair_label_is_the_right_repair(faults, label):
    assert repair_label(robot(**faults)) == label


def test_sample_repairs():
    rows = sample_repairs(300, random.Random(1))
    assert len(rows) == 300
    assert rows == sample_repairs(300, random.Random(1))
    for symptoms, label in rows:
        assert list(symptoms) == SYMPTOMS
        assert all(isinstance(v, bool) for v in symptoms.values())
        assert label in LABELS
    labels = [label for _, label in rows]
    assert labels.count("wait") > 200  # most robots are healthy
    assert len(set(labels)) >= 3


def test_write_and_read_repairs(tmp_path):
    rows = sample_repairs(50, random.Random(2))
    path = tmp_path / "rows.csv"
    write_repairs(path, rows)
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "battery_light_red,charging_slow,robot_slow,motor_hot,repair"
    assert all(set(line.split(",")[:4]) <= {"0", "1"} for line in lines[1:])
    assert read_repairs(path) == rows


@pytest.mark.parametrize(
    "text, message",
    [
        ("a,b,repair\n", "header"),
        ("battery_light_red,charging_slow,robot_slow,motor_hot,repair\n1,0,0,2,wait\n", "line 2"),
        ("battery_light_red,charging_slow,robot_slow,motor_hot,repair\n1,0,0,wait\n", "line 2"),
        ("battery_light_red,charging_slow,robot_slow,motor_hot,repair\n1,0,0,0,fix\n", "line 2"),
    ],
)
def test_read_repairs_errors(tmp_path, text, message):
    path = tmp_path / "bad.csv"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        read_repairs(path)


def test_the_data_files_are_reproducible():
    assert (ROBOTS_DIR / "repairs_train.csv").exists()
    assert repairs_train() == sample_repairs(2000, random.Random(61))
    assert repairs_test() == sample_repairs(1000, random.Random(62))


# --- naive Bayes (lesson 6.6) ------------------------------------------------------------


def rows(*items):
    """(light, hot, label) triples as examples."""
    return [({"light": a, "hot": b}, label) for a, b, label in items]


EXERCISE = rows(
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


def test_train_counts_with_smoothing():
    priors, likelihoods = train(EXERCISE)
    assert list(priors) == ["replace_battery", "reduce_load", "wait"]
    assert priors == pytest.approx({"replace_battery": 0.3, "reduce_load": 0.3, "wait": 0.4})
    assert likelihoods["replace_battery"] == pytest.approx({"light": 0.8, "hot": 0.4})
    assert likelihoods["reduce_load"] == pytest.approx({"light": 0.2, "hot": 0.8})
    assert likelihoods["wait"] == pytest.approx({"light": 1 / 6, "hot": 1 / 3})
    _, raw = train(EXERCISE, alpha=0)
    assert raw["reduce_load"] == pytest.approx({"light": 0, "hot": 1})
    _, strong = train(EXERCISE, alpha=2)
    assert strong["replace_battery"] == pytest.approx({"light": 5 / 7, "hot": 3 / 7})


def test_train_needs_examples_and_keeps_them():
    with pytest.raises(ValueError, match="no examples"):
        train([])
    before = [(dict(s), label) for s, label in EXERCISE]
    train(EXERCISE)
    assert EXERCISE == before


def test_class_posterior():
    priors, likelihoods = train(EXERCISE)
    first = class_posterior(priors, likelihoods, {"light": True, "hot": True})
    assert first == pytest.approx(normalized({"replace_battery": 0.3 * 0.8 * 0.4,
                                              "reduce_load": 0.3 * 0.2 * 0.8,
                                              "wait": 0.4 / 6 / 3}))  # fmt: skip
    second = class_posterior(priors, likelihoods, {"light": False, "hot": True})
    assert second == pytest.approx(normalized({"replace_battery": 0.3 * 0.2 * 0.4,
                                               "reduce_load": 0.3 * 0.8 * 0.8,
                                               "wait": 0.4 * 5 / 6 / 3}))  # fmt: skip
    assert list(first) == list(priors)
    assert sum(second.values()) == pytest.approx(1)


def normalized(scores):
    total = sum(scores.values())
    return {k: v / total for k, v in scores.items()}


def test_class_posterior_with_many_symptoms():
    """600 symptoms: the plain products underflow to 0, the logarithms do not."""
    names = [f"s{k:03d}" for k in range(600)]
    priors = {"a": 0.4, "b": 0.6}
    likelihoods = {"a": {s: 0.2 for s in names}, "b": {s: 0.2 for s in names}}
    likelihoods["b"]["s000"] = 0.6
    symptoms = {s: True for s in names}
    assert 0.4 * 0.2**600 == 0  # the plain product underflows
    result = class_posterior(priors, likelihoods, symptoms)
    assert result == pytest.approx({"a": 0.08 / 0.44, "b": 0.36 / 0.44})


def test_class_posterior_with_impossible_labels():
    priors, likelihoods = train(EXERCISE, alpha=0)
    # reduce_load robots never had a light, so a light rules reduce_load out
    result = class_posterior(priors, likelihoods, {"light": True, "hot": True})
    assert result == pytest.approx({"replace_battery": 1.0, "reduce_load": 0.0, "wait": 0.0})
    with pytest.raises(ValueError, match="impossible"):
        class_posterior({"a": 0.5, "b": 0.5}, {"a": {"x": 0.0}, "b": {"x": 0.0}}, {"x": True})


def test_classify_and_ties():
    priors, likelihoods = train(EXERCISE)
    assert classify(priors, likelihoods, {"light": True, "hot": True}) == "replace_battery"
    assert classify(priors, likelihoods, {"light": False, "hot": True}) == "reduce_load"
    assert classify(priors, likelihoods, {"light": False, "hot": False}) == "wait"
    twins = {"x": 0.5, "y": 0.5}
    same = {"x": {"light": 0.5}, "y": {"light": 0.5}}
    assert classify(twins, same, {"light": True}) == "x"
    assert classify({"y": 0.5, "x": 0.5}, same, {"light": True}) == "y"


def test_the_naive_bayes_examples():
    worked, exercise = nb_worked(), nb_exercise()
    assert len(worked.examples) == 8
    priors, likelihoods = train(worked.examples)
    assert list(priors) == ["replace_battery", "reduce_load", "wait"]
    assert priors == pytest.approx({"replace_battery": 0.25, "reduce_load": 0.25, "wait": 0.5})
    assert likelihoods["replace_battery"] == pytest.approx({"light": 0.75, "slow": 0.5})
    assert likelihoods["reduce_load"] == pytest.approx({"light": 0.25, "slow": 0.75})
    assert likelihoods["wait"] == pytest.approx({"light": 1 / 6, "slow": 1 / 6})
    # the second query differs from the exercise's queries, so its label cannot be copied
    assert worked.queries == [{"light": True, "slow": True}, {"light": True, "slow": False}]
    answers = [class_posterior(priors, likelihoods, q) for q in worked.queries]
    assert [{k: round(v, 3) for k, v in a.items()} for a in answers] == [
        {"replace_battery": 0.607, "reduce_load": 0.303, "wait": 0.09},
        {"replace_battery": 0.524, "reduce_load": 0.087, "wait": 0.388},
    ]
    patterns = [tuple(q.values()) for q in exercise.queries]
    assert tuple(worked.queries[1].values()) not in patterns
    assert exercise.examples == EXERCISE
    assert exercise.queries == [{"light": True, "hot": True}, {"light": False, "hot": True}]


def test_naive_bayes_on_the_robot_data():
    """The story of lesson 6.6: better than always waiting, weak on broken robots."""
    priors, likelihoods = train(repairs_train())
    test = repairs_test()
    right = [classify(priors, likelihoods, s) == label for s, label in test]
    always_wait = sum(label == "wait" for _, label in test) / len(test)
    assert sum(right) / len(test) > always_wait
    broken = [ok for ok, (_, label) in zip(right, test) if label != "wait"]
    assert 0.2 < sum(broken) / len(broken) < 0.8


def test_robot_data_has_no_near_ties():
    """Every symptom combination has one clear most likely label, so any correct
    classifier labels the test robots the same way."""
    priors, likelihoods = train(repairs_train())
    for values in itertools.product((True, False), repeat=4):
        posterior = sorted(class_posterior(priors, likelihoods, dict(zip(SYMPTOMS, values)))
                           .values(), reverse=True)  # fmt: skip
        assert posterior[0] - posterior[1] > 1e-6
