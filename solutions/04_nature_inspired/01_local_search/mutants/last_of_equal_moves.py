"""Mutant: of two equally short neighbours best_neighbour keeps the later move.

Violated requirement: of equal moves the first in move order is kept.
Common mistake in the lesson: "The tie rule turned around".
"""

import math
import random
from collections.abc import Callable

from introai.optimize import TourProblem

CAUGHT_BY = ("test_best_neighbour_keeps_the_first_of_equal_moves",)

# ---------------------------------------------------------------------------------------
# Part A: answers for the exercise order.
# ---------------------------------------------------------------------------------------

NEIGHBOUR_LENGTHS: dict[tuple[int, int], int | None] = {
    (0, 1): 56,
    (0, 2): 52,
    (0, 3): 62,
    (1, 2): 62,
    (1, 3): 48,
    (2, 3): 56,
}

BEST_MOVE: tuple[int, int] | None = (1, 3)

LOCAL_OPTIMUM_LENGTH: int | None = 44

ACCEPTANCE: list[float | None] = [0.6703, 0.1353, 0.3012, 1.0]


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def two_opt(tour: list[int], i: int, j: int) -> list[int]:
    """A new tour with positions i…j (inclusive) reversed; ``tour`` stays unchanged."""
    return tour[:i] + tour[i : j + 1][::-1] + tour[j + 1 :]


def best_neighbour(problem: TourProblem, tour: list[int]) -> tuple[int, int] | None:
    """The move (i, j) to the shortest 2-opt neighbour, or None at a local optimum."""
    current_length = problem.tour_length(tour)
    best_length, best_move = None, None
    n = len(tour)
    for i in range(n - 1):
        for j in range(i + 1, n):
            length = problem.tour_length(two_opt(tour, i, j))
            if best_length is None or length <= best_length:
                best_length, best_move = length, (i, j)
    return best_move if best_length < current_length else None


def hill_climbing(problem: TourProblem, tour: list[int]) -> list[int]:
    """Steepest-ascent hill climbing from ``tour``; return the local optimum reached."""
    move = best_neighbour(problem, tour)
    while move is not None:
        tour = two_opt(tour, *move)
        move = best_neighbour(problem, tour)
    return tour


def acceptance_probability(delta: float, temperature: float) -> float:
    """The probability of accepting a tour longer by ``delta`` (1 when delta <= 0)."""
    if delta <= 0:
        return 1.0
    return math.exp(-delta / temperature)


def simulated_annealing(
    problem: TourProblem,
    tour: list[int],
    schedule: Callable[[int], float],
    rng: random.Random,
) -> list[int]:
    """Simulated annealing with random 2-opt moves; return the best tour seen."""
    current, current_length = tour, problem.tour_length(tour)
    best, best_length = current, current_length
    t = 1
    while True:
        temperature = schedule(t)
        if temperature == 0:
            return best
        i, j = sorted(rng.sample(range(len(current)), 2))
        candidate = two_opt(current, i, j)
        length = problem.tour_length(candidate)
        delta = length - current_length
        if delta <= 0 or rng.random() < acceptance_probability(delta, temperature):
            current, current_length = candidate, length
            if length < best_length:
                best, best_length = candidate, length
        t += 1
