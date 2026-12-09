import copy
import math

import pytest

from introai.learning.examples import split_exercise, split_worked
from introai.learning.reference import (
    best_split,
    build_tree,
    entropy,
    information_gain,
    thresholds,
)
from introai.learning.robots import FEATURES, measurements_test, measurements_train
from introai.learning.technician import parse_technician, technician_label
from introai.learning.tree import (
    Leaf,
    Split,
    depth,
    fast_build_tree,
    leaves,
    predict,
    tree_text,
    tree_to_technician,
)


def test_entropy():
    assert entropy(["a", "a", "a"]) == 0.0
    assert entropy(["a", "b"]) == 1.0
    assert entropy(["a", "b", "c", "d"]) == 2.0
    assert entropy([]) == 0.0
    assert entropy(["a", "a", "b", "c"]) == 1.5


def test_information_gain_and_thresholds():
    examples = [((1.0,), "a"), ((2.0,), "a"), ((3.0,), "b"), ((4.0,), "b")]
    assert information_gain(examples, 0, 2.5) == 1.0
    assert information_gain(examples, 0, 10.0) == 0.0
    # exactly at the threshold goes left: {1} | {2, 3, 4}
    assert information_gain(examples, 0, 1.0) == pytest.approx(1 - 0.75 * entropy(["a", "b", "b"]))
    assert thresholds(examples, 0) == [1.5, 2.5, 3.5]
    assert thresholds([((1.0,), "a"), ((1.0,), "b"), ((3.0,), "a")], 0) == [2.0]


def test_best_split_and_its_ties():
    examples = [((1.0,), "a"), ((2.0,), "a"), ((3.0,), "b"), ((4.0,), "b")]
    assert best_split(examples) == (0, 2.5, 1.0)
    twins = [((v, v), label) for (v,), label in examples]  # two identical columns
    assert best_split(twins) == (0, 2.5, 1.0)
    mirrored = [((1.0,), "a"), ((2.0,), "b"), ((3.0,), "a")]  # 1.5 and 2.5: equal gains
    assert information_gain(mirrored, 0, 1.5) == information_gain(mirrored, 0, 2.5)
    assert best_split(mirrored)[:2] == (0, 1.5)
    assert best_split([((1.0,), "a"), ((2.0,), "a")]) is None
    assert best_split([((1.0,), "a"), ((1.0,), "b")]) is None


def test_build_tree():
    examples = [((1.0, 5.0), "a"), ((2.0, 5.0), "a"), ((3.0, 1.0), "b"), ((4.0, 9.0), "c")]
    assert build_tree(examples, 0) == Leaf("a")
    tree = build_tree(examples, 2)
    assert isinstance(tree, Split) and tree.feature == 0 and tree.threshold == 2.5
    assert tree.left == Leaf("a")
    assert predict(tree, (3.0, 1.0)) == "b" and predict(tree, (4.0, 9.0)) == "c"
    assert build_tree([((1.0,), "b"), ((1.0,), "a")], 3) == Leaf("b")  # tie: seen first
    assert build_tree([((1.0,), "a"), ((1.0,), "b")], 3) == Leaf("a")
    with pytest.raises(ValueError):
        build_tree([], 2)
    before = copy.deepcopy(examples)
    build_tree(examples, 3)
    assert examples == before


def test_fast_build_tree_equals_the_reference():
    rows = measurements_train()
    for n, depths in ((50, range(1, 7)), (300, range(1, 7)), (2000, (1, 2, 3, 4))):
        for d in depths:
            assert fast_build_tree(rows[:n], d) == build_tree(rows[:n], d), (n, d)


def test_tree_helpers():
    tree = Split(0, 2.5, Leaf("a"), Split(1, 3.0, Leaf("b"), Leaf("c")))
    assert depth(tree) == 2 and leaves(tree) == 3 and depth(Leaf("a")) == 0
    assert predict(tree, (2.5, 0.0)) == "a"  # exactly at the threshold: left
    assert tree_text(tree, ["x", "y"]) == [
        "x <= 2.5",
        "  -> a",
        "x > 2.5",
        "  y <= 3",
        "    -> b",
        "  y > 3",
        "    -> c",
    ]


def test_tree_as_the_technicians_rules():
    rows = measurements_train()
    tests = measurements_test()
    for d in (1, 3, 6):
        tree = fast_build_tree(rows, d)
        tech = parse_technician(tree_to_technician(tree, FEATURES))
        assert all(technician_label(tech, f) == predict(tree, f) for f, _ in tests)


def test_hand_examples():
    worked = split_worked()
    labels = [label for _, label in worked.examples]
    assert round(entropy(labels), 3) == 1.459
    assert worked.feature_names == ("speed", "charge_minutes")
    assert worked.candidates == ((0, 1.425), (1, 81.0))
    assert round(information_gain(list(worked.examples), 0, 1.425), 3) == 1.0
    assert round(information_gain(list(worked.examples), 1, 81.0), 3) == 0.918
    feature, threshold, gain = best_split(list(worked.examples))
    assert feature == 0 and threshold == pytest.approx(1.425) and math.isclose(gain, 1.0)

    exercise = split_exercise()
    labels = [label for _, label in exercise.examples]
    assert exercise.feature_names == ("motor_temp", "voltage")
    assert exercise.candidates == ((0, 56.0), (1, 24.5))
    assert entropy(labels) == 1.5  # ENTROPY_ROOT
    assert round(information_gain(list(exercise.examples), 0, 56.0), 3) == 0.549  # GAIN_TEMP
    gain_voltage = information_gain(list(exercise.examples), 1, 24.5)
    assert round(gain_voltage, 3) == 0.811  # GAIN_VOLTAGE, so BEST_FEATURE is "voltage"
    assert best_split(list(exercise.examples))[:2] == (1, 24.5)


def test_technician_rules_keep_the_exact_threshold():
    # (24.25 + 24.27) / 2 is 24.259999999999998: a robot at 24.26 goes right in predict,
    # so the written observation must not round the threshold to 24.26.
    tree = Split(0, (24.25 + 24.27) / 2, Leaf("replace_battery"), Leaf("wait"))
    tech = parse_technician(tree_to_technician(tree, FEATURES))
    robot = (24.26, 60.0, 1.5, 50.0)
    assert predict(tree, robot) == "wait"
    assert technician_label(tech, robot) == "wait"


def test_technician_rules_give_distinct_observations_for_close_thresholds():
    left = Split(0, 1.0000001, Leaf("replace_battery"), Leaf("wait"))
    tree = Split(0, 1.0000004, left, Leaf("reduce_load"))
    tech = parse_technician(tree_to_technician(tree, FEATURES))
    for value in (1.0, 1.0000002, 1.0000005):
        robot = (value, 60.0, 1.5, 50.0)
        assert technician_label(tech, robot) == predict(tree, robot)


def test_technician_rules_match_predict_on_deeper_trees():
    rows, tests = measurements_train(), measurements_test()
    for start, n, max_depth in ((0, 1000, 7), (100, 50, 5)):
        tree = fast_build_tree(rows[start : start + n], max_depth)
        tech = parse_technician(tree_to_technician(tree, FEATURES))
        for f, _ in [*tests, *rows[start : start + n]]:
            assert technician_label(tech, f) == predict(tree, f), f
