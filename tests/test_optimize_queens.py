import random

from introai.optimize.queens import hill_climbing_queens, min_conflicts_queens


def test_steepest_hill_climbing_on_eight_queens_rarely_succeeds():
    results = [hill_climbing_queens(random.Random(seed)) for seed in range(200)]
    solved = sum(ok for ok, _ in results)
    assert 16 <= solved <= 40  # 8–20 %
    assert all(steps >= 0 for _, steps in results)


def test_sideways_moves_make_it_succeed_mostly():
    results = [hill_climbing_queens(random.Random(seed), sideways=100) for seed in range(200)]
    assert sum(ok for ok, _ in results) > 170  # > 85 %


def test_min_conflicts_solves_many_queens():
    for n in (8, 100):
        steps = min_conflicts_queens(n, random.Random(0))
        assert steps is not None and steps >= 0
    assert min_conflicts_queens(3, random.Random(0), max_steps=200) is None  # no solution
