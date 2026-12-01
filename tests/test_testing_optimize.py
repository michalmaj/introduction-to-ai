import random

from introai.optimize import DistanceTable
from introai.testing.optimize import evaluations, is_permutation, results_under_global_seeds
from introai.trace import record

ROWS = [[0, 2, 9], [2, 0, 4], [9, 4, 0]]


def test_evaluations_lists_tours_and_lengths():
    problem = DistanceTable(ROWS)
    with record(kinds={"evaluate"}) as trace:
        problem.tour_length([1, 2])
        problem.tour_length((2, 1))
    assert evaluations(trace) == [((1, 2), 15), ((2, 1), 15)]


def test_is_permutation():
    assert is_permutation([2, 1, 3], 3)
    assert is_permutation((1,), 1)
    assert not is_permutation([1, 1, 3], 3)
    assert not is_permutation([1, 2], 3)
    assert not is_permutation([0, 1, 2], 2)
    assert not is_permutation("12", 2)
    assert not is_permutation([1.0, 2.0], 2)
    assert not is_permutation(None, 2)


def test_results_under_global_seeds():
    assert (
        results_under_global_seeds(lambda: random.Random(4).random())
        == [random.Random(4).random()] * 2
    )
    first, second = results_under_global_seeds(random.random)
    assert first != second
