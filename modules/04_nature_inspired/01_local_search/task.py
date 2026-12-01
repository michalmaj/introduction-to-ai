"""Lesson 4.1: local search and simulated annealing.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: climb by hand on the exercise order and compute four acceptance probabilities.
Part B: implement two_opt, best_neighbour, hill_climbing, acceptance_probability and
simulated_annealing.

Check your work from the repository root:

    uv run pytest modules/04_nature_inspired/01_local_search
"""

import random
from collections.abc import Callable

from introai.optimize import TourProblem

# ---------------------------------------------------------------------------------------
# Part A: compute it by hand.
# The order, its distance table and the start tour [1, 2, 3, 4] are in the lesson,
# section "Your turn".
# ---------------------------------------------------------------------------------------

# The length of every 2-opt neighbour of the start tour, keyed by the move (i, j).
NEIGHBOUR_LENGTHS: dict[tuple[int, int], int | None] = {
    (0, 1): None,
    (0, 2): None,
    (0, 3): None,
    (1, 2): None,
    (1, 3): None,
    (2, 3): None,
}

# The move steepest-ascent hill climbing makes first, for example (0, 2).
BEST_MOVE: tuple[int, int] | None = None

# The length of the tour where the climb from the start tour stops.
LOCAL_OPTIMUM_LENGTH: int | None = None

# The probability of accepting a move for (Δ, T) = (4, 10), (4, 2), (12, 10), (−6, 2),
# rounded to four decimals.
ACCEPTANCE: list[float | None] = [None, None, None, None]


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a tour is a list of stop numbers 1…n; the dock (0) is left out;
#   - measure tours only with problem.tour_length(tour): the tests count these
#     measurements, so do not add up distances yourself;
#   - a 2-opt move (i, j), 0 <= i < j <= n - 1, reverses positions i…j inclusive.
#     Moves are listed with i ascending, then j ascending;
#   - every random choice uses the rng you are given, never the random module.
# ---------------------------------------------------------------------------------------


def two_opt(tour: list[int], i: int, j: int) -> list[int]:
    """A new tour with positions i…j (inclusive) reversed; ``tour`` stays unchanged."""
    raise NotImplementedError(
        "TODO: implement two_opt in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def best_neighbour(problem: TourProblem, tour: list[int]) -> tuple[int, int] | None:
    """The move (i, j) to the shortest 2-opt neighbour, or None at a local optimum.

    The neighbour must be strictly shorter than ``tour``. Of equal moves keep the
    first in move order.
    """
    raise NotImplementedError(
        "TODO: implement best_neighbour in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def hill_climbing(problem: TourProblem, tour: list[int]) -> list[int]:
    """Steepest-ascent hill climbing from ``tour``; return the local optimum reached."""
    raise NotImplementedError(
        "TODO: implement hill_climbing in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def acceptance_probability(delta: float, temperature: float) -> float:
    """The probability of accepting a tour longer by ``delta`` (1 when delta <= 0)."""
    raise NotImplementedError(
        "TODO: implement acceptance_probability in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def simulated_annealing(
    problem: TourProblem,
    tour: list[int],
    schedule: Callable[[int], float],
    rng: random.Random,
) -> list[int]:
    """Simulated annealing with random 2-opt moves; return the best tour seen.

    For t = 1, 2, …: T = schedule(t); when T == 0, stop. Otherwise draw a random move
    with ``rng`` and accept the new tour with acceptance_probability(Δ, T).
    """
    raise NotImplementedError(
        "TODO: implement simulated_annealing in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
