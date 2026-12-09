import copy
import random

import pytest

from introai.learning.clustering import best_of, k_means_plus_plus, random_centroids
from introai.learning.examples import kmeans_exercise, kmeans_worked
from introai.learning.reference import (
    assign,
    feature_stats,
    k_means,
    kmeans_steps,
    sse,
    standardize,
    update_centroids,
)
from introai.learning.robots import measurements_train
from introai.learning.stations import picks


def test_assign_nearest_and_ties():
    centroids = [(0.0, 0.0), (4.0, 0.0), (0.0, 4.0)]
    assert assign([(1.0, 1.0), (3.0, 0.5), (0.5, 3.0)], centroids) == [0, 1, 2]
    assert assign([(2.0, 0.0)], centroids) == [0]  # equally far from 0 and 1
    assert assign([(2.0, 2.0)], centroids[1:]) == [0]  # equally far: the smaller index
    assert assign([], centroids) == []


def test_update_centroids_means_and_empty_clusters():
    points = [(0.0, 0.0), (2.0, 0.0), (4.0, 4.0)]
    assert update_centroids(points, [0, 0, 1], [(9.0, 9.0), (9.0, 9.0)]) == [(1.0, 0.0), (4.0, 4.0)]
    assert update_centroids(points, [0, 0, 0], [(5.0, 5.0), (7.0, 7.0)]) == [
        (2.0, 4 / 3),
        (7.0, 7.0),
    ]


def test_sse():
    points = [(0.0, 0.0), (2.0, 0.0), (4.0, 4.0)]
    assert sse(points, [(1.0, 0.0), (4.0, 4.0)], [0, 0, 1]) == 2.0
    assert sse(points, [(1.0, 0.0), (4.0, 4.0)], [0, 0, 0]) == 2.0 + 9 + 16


def test_k_means_worked_and_exercise():
    ex = kmeans_worked()
    centroids, labels, updates = k_means(list(ex.points), list(ex.centroids))
    assert updates == 2
    assert labels == [0, 0, 0, 1, 1, 1, 0, 0]
    assert centroids[0] == pytest.approx((1.4, 3.0))
    assert centroids[1] == pytest.approx((17 / 3, 5.0))
    assert round(sse(list(ex.points), centroids, labels), 3) == 19.867
    steps = kmeans_steps(list(ex.points), list(ex.centroids))
    assert [s.labels for s in steps] == [[0, 0, 0, 1, 1, 1, 0, 1], [0, 0, 0, 1, 1, 1, 0, 0]]
    assert steps[0].centroids == [(1.25, 2.5), (4.75, 5.0)]

    exercise = kmeans_exercise()
    centroids, labels, updates = k_means(list(exercise.points), list(exercise.centroids))
    assert updates == 1
    assert labels.count(0) == 3  # AT_FIRST_STATION
    assert [round(v, 3) for v in centroids[0]] == [1.333, 2.0]  # FIRST_STATION
    assert [round(v, 3) for v in centroids[1]] == [4.8, 5.4]  # SECOND_STATION
    assert round(sse(list(exercise.points), centroids, labels), 3) == 30.667  # SSE_AFTER
    first = assign(list(exercise.points), list(exercise.centroids))
    assert assign(list(exercise.points), centroids) == first  # ASSIGNMENT_CHANGES is False
    for p in exercise.points:
        distances = sorted(sum((a - b) ** 2 for a, b in zip(p, c)) for c in exercise.centroids)
        assert distances[0] != distances[1]  # no ties in the exercise


def test_k_means_stops_and_counts():
    points = [(0.0, 0.0), (2.0, 0.0), (10.0, 0.0), (12.0, 0.0)]
    # already at the means: the first assignment is always followed by one update,
    # which moves nothing, and the next assignment is unchanged
    assert k_means(points, [(1.0, 0.0), (11.0, 0.0)]) == (
        [(1.0, 0.0), (11.0, 0.0)],
        [0, 0, 1, 1],
        1,
    )
    assert k_means(points, [(0.0, 0.0), (2.0, 0.0)], max_iterations=1)[2] == 1
    centroids, labels, updates = k_means(points, [(0.0, 0.0), (2.0, 0.0)])
    assert labels == [0, 0, 1, 1] and updates == 2


def test_k_means_does_not_change_its_inputs():
    points = [(0.0, 0.0), (2.0, 0.0), (10.0, 0.0)]
    centroids = [(0.0, 0.0), (10.0, 0.0)]
    before = copy.deepcopy((points, centroids))
    k_means(points, centroids)
    assert (points, centroids) == before


def test_sse_never_rises_and_the_result_is_stable():
    rows = picks()
    for seed in range(20):
        start = random_centroids(rows, 4, random.Random(seed))
        steps = kmeans_steps(rows, start)
        values = [s.sse for s in steps]
        assert all(b <= a + 1e-9 for a, b in zip(values, values[1:]))
        centroids, labels, updates = k_means(rows, start)
        assert updates == len(steps) and labels == steps[-1].labels
        assert assign(rows, centroids) == labels


def test_initializations():
    rows = picks()
    start = random_centroids(rows, 5, random.Random(1))
    assert len(start) == 5 and all(c in rows for c in start)
    assert start == random_centroids(rows, 5, random.Random(1))
    plus = k_means_plus_plus(rows, 5, random.Random(1))
    assert len(plus) == 5 and all(c in rows for c in plus)
    assert len(set(plus)) == 5  # a point already chosen has weight 0
    same = [(1.0, 1.0)] * 4
    assert k_means_plus_plus(same, 2, random.Random(0)) == [(1.0, 1.0), (1.0, 1.0)]
    with pytest.raises(ValueError):
        random_centroids(rows[:3], 4, random.Random(0))


def test_best_of_keeps_the_smallest_sse():
    rows = picks()
    centroids, labels, updates, value = best_of(rows, 3, 5, random.Random(2))
    assert value == pytest.approx(sse(rows, centroids, labels))
    rng = random.Random(2)
    others = []
    for _ in range(5):
        c, lab, _ = k_means(rows, k_means_plus_plus(rows, 3, rng))
        others.append(sse(rows, c, lab))
    assert value == min(others)


def test_clusters_of_the_robot_log():
    rows = measurements_train()
    means, deviations = feature_stats(rows)
    points = [standardize(f, means, deviations) for f, _ in rows]
    centroids, labels, _, _ = best_of(points, 5, 3, random.Random(0))
    assert len(set(labels)) == 5
    assert sorted(labels.count(j) for j in range(5))[0] > 50
