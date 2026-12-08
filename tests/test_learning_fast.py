from introai.learning.fast import cv_curve, knn_curve
from introai.learning.reference import (
    cross_validate,
    feature_stats,
    k_fold_splits,
    knn_classify,
    standardize,
)
from introai.learning.robots import measurements_test, measurements_train


def scaled(rows, means, deviations):
    return [(standardize(f, means, deviations), label) for f, label in rows]


def test_knn_curve_equals_the_reference():
    train = measurements_train()[:300]
    means, deviations = feature_stats(train)
    examples = scaled(train, means, deviations)
    queries = [f for f, _ in scaled(measurements_test()[:150], means, deviations)]
    ks = [1, 2, 4, 7, 15, 300]
    curve = knn_curve(examples, queries, ks)
    assert list(curve) == ks
    for k in ks:
        assert curve[k] == [knn_classify(examples, q, k) for q in queries]


def test_knn_curve_keeps_the_tie_rules():
    examples = [((0.0,), "wait"), ((1.0,), "fix"), ((1.0,), "wait"), ((3.0,), "fix")]
    queries = [(1.0,), (0.5,), (2.0,)]
    curve = knn_curve(examples, queries, [1, 2, 4])
    for k in (1, 2, 4):
        assert curve[k] == [knn_classify(examples, q, k) for q in queries]


def test_cv_curve_equals_the_reference():
    train = measurements_train()[:240]
    means, deviations = feature_stats(train)
    examples = scaled(train, means, deviations)
    splits = k_fold_splits(len(examples), 4)
    curve = cv_curve(examples, splits, [1, 5, 15])
    for k in (1, 5, 15):
        assert curve[k] == cross_validate(examples, splits, k, knn_classify)
