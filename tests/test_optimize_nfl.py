import random
from fractions import Fraction

import pytest

from introai.optimize.examples import OPTIMIZE_EXAMPLES, OPTIMIZE_EXERCISES
from introai.optimize.nfl import (
    all_functions,
    best_after,
    fixed_order,
    has_single_zero,
    is_closed_under_permutation,
    is_decreasing,
    is_increasing,
    is_smooth,
    left_to_right,
    local_search,
    mean_best,
    probes,
)

SHUFFLED = [0, 2, 3, 6, 5, 4, 1]  # random.Random(3).shuffle(list(range(7)))


def test_the_shuffled_order_comes_from_seed_3():
    order = list(range(7))
    random.Random(3).shuffle(order)
    assert order == SHUFFLED


def test_all_functions_are_listed_in_order():
    assert all_functions(3, 2) == [
        (0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1), (1, 0, 0), (1, 0, 1), (1, 1, 0), (1, 1, 1),
    ]  # fmt: skip
    assert len(all_functions(7, 4)) == 16384


def test_algorithms_probe_without_repeating():
    f = (3, 1, 0, 2, 2, 1, 3)
    assert probes(left_to_right, f, 4) == [0, 1, 2, 3]
    assert probes(fixed_order(SHUFFLED), f, 3) == [0, 2, 3]
    # local search: the middle (3), then the unvisited neighbours of the best point so far:
    # 2 (value 0), then 2's other neighbour 1, then 1's neighbour 0 (2 has none left)
    assert probes(local_search, f, 4) == [3, 2, 1, 0]
    assert best_after(local_search, f, 2) == 0


def test_a_repeating_algorithm_is_rejected():
    def stubborn(n, seen):
        return 0

    with pytest.raises(ValueError, match="repeat"):
        best_after(stubborn, (1, 2, 3), 2)


ALGORITHMS = [left_to_right, fixed_order(SHUFFLED), local_search]


def test_no_free_lunch_over_all_functions():
    functions = all_functions(7, 4)
    expected = [Fraction(3, 2), Fraction(7, 8), Fraction(9, 16), Fraction(49, 128)]
    for algorithm in ALGORITHMS:
        assert [mean_best(algorithm, functions, m) for m in (1, 2, 3, 4)] == expected


def test_on_smooth_functions_the_tie_breaks():
    smooth = [f for f in all_functions(7, 4) if is_smooth(f)]
    assert len(smooth) == 1220
    after3 = [mean_best(a, smooth, 3) for a in ALGORITHMS]
    after4 = [mean_best(a, smooth, 4) for a in ALGORITHMS]
    assert after3 == [Fraction(1), Fraction(1139, 1220), Fraction(287, 305)]
    assert after4 == [Fraction(105, 122), Fraction(873, 1220), Fraction(47, 61)]
    assert not is_closed_under_permutation(smooth)


def test_a_class_closed_under_permutation_keeps_the_tie():
    single = [f for f in all_functions(7, 4) if has_single_zero(f)]
    assert len(single) == 7 * 3**6
    assert is_closed_under_permutation(single)
    for m in (1, 2, 3):
        assert len({mean_best(a, single, m) for a in ALGORITHMS}) == 1


def test_increasing_and_decreasing():
    assert is_increasing((0, 0, 1)) and not is_increasing((0, 1, 0))
    assert is_decreasing((1, 0, 0)) and not is_decreasing((0, 1, 0))


def table(example, name):
    algorithm = fixed_order(example.algorithms[name])
    return [best_after(algorithm, f, example.m) for f in example.functions]


def class_mean(example, name):
    members = example.members()
    algorithm = fixed_order(example.algorithms[name])
    return mean_best(algorithm, members, example.m)


def test_worked_example_of_lesson_4_7():
    ex = OPTIMIZE_EXAMPLES["nfl_worked"]()
    assert ex.functions == all_functions(3, 2)
    assert list(ex.algorithms) == ["right"]
    assert ex.algorithms["right"] == [2, 1]
    assert table(ex, "right") == [0, 0, 0, 1, 0, 0, 0, 1]
    assert mean_best(fixed_order([2, 1]), ex.functions, 2) == Fraction(1, 4)
    assert ex.class_name == "increasing"
    assert ex.members() == [(0, 0, 0), (0, 0, 1), (0, 1, 1), (1, 1, 1)]
    assert class_mean(ex, "right") == Fraction(1, 2)


def test_part_a_numbers_of_lesson_4_7():
    ex = OPTIMIZE_EXAMPLES["nfl_exercise"]()
    assert "nfl_exercise" in OPTIMIZE_EXERCISES
    assert list(ex.algorithms) == ["left", "jump"]
    assert table(ex, "left") == [0, 0, 0, 0, 0, 0, 1, 1]
    assert table(ex, "jump") == [0, 0, 0, 0, 0, 1, 0, 1]
    assert [mean_best(fixed_order(ex.algorithms[a]), ex.functions, 2) for a in ex.algorithms] == [
        Fraction(1, 4),
        Fraction(1, 4),
    ]
    assert ex.class_name == "decreasing"
    assert ex.members() == [(0, 0, 0), (1, 0, 0), (1, 1, 0), (1, 1, 1)]
    assert [class_mean(ex, a) for a in ex.algorithms] == [Fraction(1, 2), Fraction(1, 4)]
