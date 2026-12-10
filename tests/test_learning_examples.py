import pytest

from introai.learning.examples import (
    LEARNING_EXAMPLES,
    LEARNING_EXERCISES,
    band_worked,
    cv_exercise,
    cv_worked,
    evaluation_exercise,
    evaluation_worked,
    knn_exercise,
    knn_worked,
    perceptron_exercise,
    perceptron_worked,
)
from introai.learning.reference import (
    accuracy,
    distance,
    epochs_used,
    forward,
    knn_classify,
    nearest,
    perceptron_steps,
    standardize,
    train_perceptron,
)


def step(z):
    return 1 if z > 0 else 0


def distances(ex):
    raw = [round(distance(f, ex.query), 3) for f, _ in ex.robots]
    q = standardize(ex.query, ex.means, ex.deviations)
    scaled = [round(distance(standardize(f, ex.means, ex.deviations), q), 3) for f, _ in ex.robots]
    return raw, scaled


def scaled(ex):
    robots = [(standardize(f, ex.means, ex.deviations), label) for f, label in ex.robots]
    return robots, standardize(ex.query, ex.means, ex.deviations)


def number_of(ex, robot):
    return [f for f, _ in ex.robots].index(robot[0]) + 1


def test_knn_worked():
    ex = knn_worked()
    assert ex.feature_names == ("motor_temp", "speed")
    assert ex.query == (58.0, 1.30) and ex.means == (47.0, 1.47) and ex.deviations == (8.0, 0.12)
    raw, sc = distances(ex)
    assert raw == [1.024, 3.5, 14.001, 3.0, 2.016, 11.0]
    assert sc == [1.838, 0.445, 2.36, 0.41, 2.098, 1.398]
    assert knn_classify(list(ex.robots), ex.query, 1) == "wait"
    assert knn_classify(list(ex.robots), ex.query, 3) == "wait"
    robots, q = scaled(ex)
    order = [sc.index(d) + 1 for d in sorted(sc)]
    assert order[:3] == [4, 2, 6]
    assert knn_classify(robots, q, 1) == "reduce_load"
    assert knn_classify(robots, q, 3) == "reduce_load"


def test_knn_exercise_answers():
    ex = knn_exercise()
    assert ex.feature_names == ("voltage", "charge_minutes")
    assert ex.query == (24.30, 66.0) and ex.means == (25.0, 61.0) and ex.deviations == (0.5, 10.0)
    raw, sc = distances(ex)
    assert raw == [2.154, 22.0, 5.002, 1.414, 32.006, 9.027]
    assert sc == [1.612, 2.209, 0.583, 2.002, 3.418, 1.664]
    assert number_of(ex, nearest(list(ex.robots), ex.query, 1)[0]) == 4  # NEAREST_RAW
    robots, q = scaled(ex)
    assert sc.index(min(sc)) + 1 == 3  # NEAREST_SCALED
    assert round(sc[2], 3) == 0.583  # SCALED_DISTANCE_TO_3
    assert knn_classify(robots, q, 1) == "replace_battery"  # LABEL_1NN
    assert knn_classify(robots, q, 3) == "wait"  # LABEL_3NN
    # the 3rd and 4th standardized neighbours are far enough apart for hand rounding
    assert sorted(sc)[3] - sorted(sc)[2] > 0.3


def broken_stats(ex):
    pairs = list(zip(ex.predicted, ex.actual))
    broken = [(p, a) for p, a in pairs if a != "wait"]
    return (
        accuracy(list(ex.predicted), list(ex.actual)),
        sum(p == a for p, a in broken) / len(broken),
        sum(p == "wait" for p, _ in broken),
        accuracy(["wait"] * len(ex.actual), list(ex.actual)),
    )


def test_evaluation_examples():
    worked = evaluation_worked()
    assert len(worked.actual) == len(worked.predicted) == 10
    assert broken_stats(worked) == (0.7, 0.5, 2, 0.6)
    exercise = evaluation_exercise()
    assert len(exercise.actual) == len(exercise.predicted) == 12
    acc, on_broken, missed, always = broken_stats(exercise)
    assert round(acc, 3) == 0.667  # ACCURACY
    assert round(on_broken, 3) == 0.4  # ACCURACY_ON_BROKEN
    assert missed == 3  # MISSED_BROKEN
    assert round(always, 3) == 0.583  # ALWAYS_WAIT


def test_cv_examples():
    worked = cv_worked()
    assert worked.ks == (1, 5, 15, 51)
    assert [round(m, 3) for m in worked.means()] == [0.87, 0.9, 0.91, 0.89]
    assert worked.best() == (15, pytest.approx(0.91))
    exercise = cv_exercise()
    assert exercise.ks == (1, 3, 9, 25)
    k, mean = exercise.best()
    assert k == 9 and round(mean, 3) == 0.913  # BEST_K, BEST_MEAN
    means = sorted(exercise.means())
    assert means[-1] - means[-2] > 0.002  # no tie at the rounding of the answers


def test_perceptron_examples():
    worked = perceptron_worked()
    assert worked.rate == 1.0
    assert worked.examples == (((-2, -1), 0), ((1, -2), 1), ((0, -1), 0), ((1, 0), 1))
    exercise = perceptron_exercise()
    assert exercise.examples == (((1, 1), 0), ((1, -1), 1), ((1, -2), 1), ((0, -1), 0))
    steps = perceptron_steps(list(exercise.examples), 20, exercise.rate)
    assert (*steps[3].weights, steps[3].bias) == (1.0, 0.0, 0.0)  # AFTER_EPOCH_1
    weights, bias = train_perceptron(list(exercise.examples), 20, exercise.rate)
    assert (*weights, bias) == (1.0, -1.0, -1.0)  # FINAL
    assert epochs_used(steps) == 3  # EPOCHS


def test_band_worked():
    network = band_worked()
    assert [forward(network, (t,), step) for t in (49, 50, 51, 60, 61)] == [[0], [0], [1], [1], [0]]


def test_registries():
    assert set(LEARNING_EXERCISES) == {
        "knn_exercise",
        "evaluation_exercise",
        "cv_exercise",
        "perceptron_exercise",
        "kmeans_exercise",
        "split_exercise",
        "regression_exercise",
        "genome_exercise",
        "minutes_exercise",
    }
    assert set(LEARNING_EXERCISES) < set(LEARNING_EXAMPLES)
    assert {
        "knn_worked",
        "evaluation_worked",
        "cv_worked",
        "perceptron_worked",
        "kmeans_worked",
        "split_worked",
        "regression_worked",
        "genome_worked",
        "minutes_worked",
    } < set(LEARNING_EXAMPLES)
    for make in LEARNING_EXAMPLES.values():
        assert make() == make()
