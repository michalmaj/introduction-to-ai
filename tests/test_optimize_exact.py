import random

import pytest

from introai.optimize import DistanceTable, picking_order, small_order
from introai.optimize.exact import brute_force, held_karp


def test_held_karp_equals_brute_force_on_small_orders():
    for seed in range(10):
        problem = picking_order(7, 100 + seed)
        assert held_karp(problem) == brute_force(problem)


def test_held_karp_on_an_abstract_table():
    rng = random.Random(4)
    rows = [[0] * 7 for _ in range(7)]
    for a in range(7):
        for b in range(a + 1, 7):
            rows[a][b] = rows[b][a] = rng.randint(1, 20)
    problem = DistanceTable(rows)
    assert held_karp(problem) == brute_force(problem)


def test_held_karp_finds_the_small_order_optimum():
    assert held_karp(small_order()) == 124


def test_one_stop():
    problem = DistanceTable([[0, 5], [5, 0]])
    assert held_karp(problem) == brute_force(problem) == 10


def test_brute_force_refuses_large_orders():
    with pytest.raises(ValueError, match="at most 8"):
        brute_force(picking_order(9, 0))
