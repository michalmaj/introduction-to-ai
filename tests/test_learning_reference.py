import copy
import math
import random

import pytest

from introai.learning.reference import (
    PerceptronStep,
    accuracy,
    choose_k,
    confusion_matrix,
    cross_validate,
    distance,
    epochs_used,
    feature_stats,
    forward,
    k_fold_splits,
    knn_classify,
    nearest,
    perceptron_output,
    perceptron_steps,
    standardize,
    train_perceptron,
)
from introai.learning.robots import LABELS, measurements_test, measurements_train


def step(z):
    return 1 if z > 0 else 0


# --- 7.1 ------------------------------------------------------------------------------


def test_distance():
    assert distance((0, 0), (3, 4)) == 5
    assert distance((1.0, 2.0, 3.0, 4.0), (1.0, 2.0, 3.0, 4.0)) == 0
    assert distance((1, 2, 3, 4), (2, 0, 3, 6)) == 3
    assert distance([1, 5], (4, 1)) == distance((4, 1), [1, 5])


def test_feature_stats():
    means, deviations = feature_stats([((1.0, 10.0, 5.0), "a"), ((3.0, 30.0, 5.0), "b")])
    assert means == [2.0, 20.0, 5.0]
    assert deviations == [1.0, 10.0, 0.0]
    with pytest.raises(ValueError):
        feature_stats([((1.0,), "a")])
    with pytest.raises(ValueError):
        feature_stats([])


def test_standardize():
    assert standardize((3.0, 25.0, 7.0), [2.0, 20.0, 5.0], [1.0, 10.0, 0.0]) == (1.0, 0.5, 0.0)
    assert standardize([2.0], [2.0], [4.0]) == (0.0,)


def test_nearest_order_and_ties():
    examples = [((0.0, 0.0), "a"), ((3.0, 0.0), "b"), ((1.0, 0.0), "c"), ((1.0, 0.0), "d")]
    assert nearest(examples, (1.1, 0.0), 1) == [((1.0, 0.0), "c")]
    assert nearest(examples, (1.0, 0.0), 2) == [((1.0, 0.0), "c"), ((1.0, 0.0), "d")]
    assert [label for _, label in nearest(examples, (0.4, 0.0), 4)] == ["a", "c", "d", "b"]
    for k in (0, 5):
        with pytest.raises(ValueError):
            nearest(examples, (0.0, 0.0), k)


def test_knn_classify_votes_and_ties():
    examples = [
        ((0.0,), "wait"),
        ((1.0,), "fix"),
        ((2.0,), "fix"),
        ((3.0,), "wait"),
        ((9.0,), "fix"),
    ]
    assert knn_classify(examples, (0.1,), 1) == "wait"
    assert knn_classify(examples, (0.1,), 3) == "fix"
    # 2 : 2 — the label of the closest neighbour wins
    assert knn_classify(examples, (0.4,), 4) == "wait"
    assert knn_classify(examples, (2.6,), 4) == "wait"
    assert knn_classify(examples, (1.4,), 4) == "fix"


def test_knn_does_not_change_its_inputs():
    examples = [((2.0, 1.0), "b"), ((0.0, 0.0), "a")]
    query = [1.0, 1.0]
    before = copy.deepcopy((examples, query))
    nearest(examples, query, 2)
    knn_classify(examples, query, 1)
    assert (examples, query) == before


def test_knn_on_the_service_log():
    train = measurements_train()
    test = measurements_test()
    means, deviations = feature_stats(train)
    scaled = [(standardize(f, means, deviations), label) for f, label in train]
    queries = [(standardize(f, means, deviations), label) for f, label in test[:200]]
    right = sum(knn_classify(scaled, f, 15) == label for f, label in queries)
    assert right / len(queries) > 0.88


# --- 7.2 ------------------------------------------------------------------------------


def test_accuracy():
    assert accuracy(["a", "b", "a"], ["a", "a", "a"]) == pytest.approx(2 / 3)
    assert accuracy(["a"], ["a"]) == 1.0
    assert accuracy(["b", "b"], ["a", "a"]) == 0.0
    with pytest.raises(ValueError):
        accuracy(["a"], ["a", "b"])
    with pytest.raises(ValueError):
        accuracy([], [])


def test_confusion_matrix():
    matrix = confusion_matrix(["a", "a", "b", "a"], ["a", "b", "b", "b"], ["b", "a", "c"])
    assert matrix == {
        "b": {"b": 1, "a": 2, "c": 0},
        "a": {"b": 0, "a": 1, "c": 0},
        "c": {"b": 0, "a": 0, "c": 0},
    }
    assert list(matrix) == ["b", "a", "c"] and list(matrix["b"]) == ["b", "a", "c"]
    with pytest.raises(ValueError):
        confusion_matrix(["x"], ["a"], ["a", "b"])
    with pytest.raises(ValueError):
        confusion_matrix(["a"], ["x"], ["a", "b"])


@pytest.mark.parametrize("n", range(10, 24))
@pytest.mark.parametrize("folds", range(2, 6))
def test_k_fold_splits_properties(n, folds):
    splits = k_fold_splits(n, folds)
    assert len(splits) == folds
    seen = []
    for training, validation in splits:
        assert validation == sorted(validation) and training == sorted(training)
        assert sorted(training + validation) == list(range(n))
        seen += validation
    assert sorted(seen) == list(range(n))
    sizes = [len(v) for _, v in splits]
    assert max(sizes) - min(sizes) <= 1


def test_k_fold_splits_are_contiguous_blocks():
    assert k_fold_splits(5, 2) == [([2, 3, 4], [0, 1]), ([0, 1], [2, 3, 4])]


def test_k_fold_splits_rejects_bad_folds():
    for n, folds in [(5, 1), (5, 6), (0, 2)]:
        with pytest.raises(ValueError):
            k_fold_splits(n, folds)


def test_cross_validate_and_choose_k():
    examples = [((float(i),), "a" if i % 3 else "b") for i in range(12)]
    splits = k_fold_splits(12, 3)
    expected = []
    for training, validation in splits:
        train = [examples[i] for i in training]
        guesses = [knn_classify(train, examples[i][0], 1) for i in validation]
        expected.append(accuracy(guesses, [examples[i][1] for i in validation]))
    assert cross_validate(examples, splits, 1, knn_classify) == pytest.approx(sum(expected) / 3)
    scores = {k: cross_validate(examples, splits, k, knn_classify) for k in (1, 3, 5)}
    best = max(scores.values())
    assert choose_k(examples, splits, [1, 3, 5], knn_classify) == next(
        k for k in (1, 3, 5) if scores[k] == best
    )


def test_cross_validate_trains_only_on_the_training_part():
    examples = [((float(i),), str(i % 2)) for i in range(9)]
    calls = []

    def spy(training, features, k):
        calls.append((list(training), features))
        return "0"

    cross_validate(examples, k_fold_splits(9, 3), 1, spy)
    assert len(calls) == 9
    for training, features in calls:
        assert all(f != features for f, _ in training)
        assert len(training) == 6
        assert training == sorted(training)  # the order of examples


def test_choose_k_breaks_ties_by_order():
    examples = [((float(i),), "a") for i in range(6)]

    def always_right(training, features, k):
        return "a"

    assert choose_k(examples, k_fold_splits(6, 2), [7, 3, 5], always_right) == 7


# --- 7.3 ------------------------------------------------------------------------------


def test_perceptron_output():
    assert perceptron_output([1.0, 1.0], -1.5, (1, 1)) == 1
    assert perceptron_output([1.0, 1.0], -1.5, (1, 0)) == 0
    assert perceptron_output([1.0, -1.0], 0.0, (1, 1)) == 0  # exactly 0 gives 0
    assert perceptron_output([0.5, 0.5, 0.5], 0.0, (1, 0, 0)) == 1


def test_perceptron_traces_of_the_lessons():
    worked = [((-2, -1), 0), ((1, -2), 1), ((0, -1), 0), ((1, 0), 1)]
    steps = perceptron_steps(worked, 10)
    assert steps[3].epoch == 1 and (steps[3].weights, steps[3].bias) == ((1.0, -1.0), 0.0)
    assert steps[7].total == 0 and steps[7].output == 0  # (1, 0) in epoch 2
    assert epochs_used(steps) == 3
    assert sum(s.updated for s in steps) == 4
    assert train_perceptron(worked, 10) == ([2.0, 0.0], 0.0)

    exercise = [((1, 1), 0), ((1, -1), 1), ((1, -2), 1), ((0, -1), 0)]
    steps = perceptron_steps(exercise, 10)
    assert (steps[3].weights, steps[3].bias) == ((1.0, 0.0), 0.0)
    assert steps[5].total == 0 and steps[5].output == 0  # (1, -1) in epoch 2
    assert epochs_used(steps) == 3
    assert sum(s.updated for s in steps) == 5
    assert train_perceptron(exercise, 10) == ([1.0, -1.0], -1.0)


def test_perceptron_steps_record_each_example():
    steps = perceptron_steps([((0, 1), 1)], 3)
    assert steps[0] == PerceptronStep(1, (0, 1), 1, 0.0, 0, (0.0, 1.0), 1.0, True)
    assert steps[1] == PerceptronStep(2, (0, 1), 1, 2.0, 1, (0.0, 1.0), 1.0, False)
    assert len(steps) == 2


@pytest.mark.parametrize(
    "gate, epochs",
    [
        (lambda a, b: a & b, 6),
        (lambda a, b: a | b, 4),
        (lambda a, b: 1 - (a & b), 6),
        (lambda a, b: a ^ b, None),
    ],
)
def test_perceptron_on_gates(gate, epochs):
    data = [((a, b), gate(a, b)) for a in (0, 1) for b in (0, 1)]
    assert epochs_used(perceptron_steps(data, 50)) == epochs
    weights, bias = train_perceptron(data, 50)
    if epochs is not None:
        assert all(perceptron_output(weights, bias, x) == y for x, y in data)


def test_train_perceptron_with_a_rate_and_a_limit():
    data = [((1, 1), 0), ((1, -1), 1), ((1, -2), 1), ((0, -1), 0)]
    assert train_perceptron(data, 1) == ([1.0, 0.0], 0.0)
    assert train_perceptron(data, 10, rate=0.5) == ([0.5, -0.5], -0.5)
    before = copy.deepcopy(data)
    train_perceptron(data, 10)
    assert data == before


def band():
    return [[((1.0,), -50.0), ((1.0,), -60.0)], [((1.0, -1.0), -0.5)]]


@pytest.mark.parametrize(
    "t, out", [(40, 0), (50, 0), (50.5, 1), (55, 1), (60, 1), (60.5, 0), (80, 0)]
)
def test_forward_band_network(t, out):
    assert forward(band(), (t,), step) == [out]


def test_forward_feeds_each_layer_the_previous_outputs():
    network = [[((1.0, 1.0), 0.0)], [((2.0,), 1.0), ((-1.0,), 0.0)], [((1.0, 1.0), 0.0)]]
    assert forward(network, (1.0, 2.0), lambda z: z) == [4.0]
    out = forward([[((0.0,), 0.0)]], (5.0,), lambda z: 1 / (1 + math.exp(-z)))
    assert out == [0.5]
    with pytest.raises(ValueError):
        forward([[((1.0, 1.0, 1.0), 0.0)]], (1.0, 2.0), step)
    with pytest.raises(ValueError):
        forward([[((1.0, 1.0), 0.0)], [((1.0, 1.0), 0.0)]], (1.0, 2.0), step)


def test_forward_does_not_change_its_inputs():
    network = band()
    before = copy.deepcopy(network)
    forward(network, [55.0], step)
    assert network == before


def test_labels_are_the_repairs():
    assert LABELS[0] == "wait"


def test_random_k_fold_against_cross_validate_spy_counts():
    rng = random.Random(0)
    examples = [((rng.random(),), "a") for _ in range(20)]
    calls = []
    cross_validate(examples, k_fold_splits(20, 4), 3, lambda t, f, k: calls.append(k) or "a")
    assert calls == [3] * 20
