"""Lesson 4.3: ant colony optimization.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: compute one ant's step and one pheromone update by hand.
Part B: implement transition_probabilities, construct_tour, update_pheromone and
ant_colony.

Check your work from the repository root:

    uv run pytest modules/04_nature_inspired/03_ant_colony_optimization
"""

import random

from introai.optimize import TourProblem

# ---------------------------------------------------------------------------------------
# Part A: compute it by hand.
# The tables are in the lesson, section "Your turn".
# ---------------------------------------------------------------------------------------

# The probability that the ant at the dock goes to each stop first, keyed by the stop,
# rounded to four decimals.
TRANSITION_PROBABILITIES: dict[int, float | None] = {1: None, 2: None, 3: None, 4: None}

# The pheromone on every edge after evaporation and the ant's deposit, keyed by the
# edge (a, b) with a < b, rounded to four decimals.
PHEROMONE_AFTER: dict[tuple[int, int], float | None] = {
    (0, 1): None,
    (0, 2): None,
    (0, 3): None,
    (1, 2): None,
    (1, 3): None,
    (2, 3): None,
}


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a tour is a list of stop numbers 1…n; the dock (0) is left out;
#   - tau is the pheromone table: a list of n + 1 lists of n + 1 numbers, and
#     tau[a][b] is the pheromone on the edge between a and b (0 is the dock);
#   - problem.distance(a, b) is the distance between two stops;
#   - measure tours only with problem.tour_length(tour): the tests count these
#     measurements;
#   - every random choice uses the rng you are given, never the random module.
# ---------------------------------------------------------------------------------------


def transition_probabilities(
    problem: TourProblem,
    tau: list[list[float]],
    current: int,
    unvisited: list[int],
    alpha: float,
    beta: float,
) -> dict[int, float]:
    """The probability of each unvisited stop j being the ant's next stop.

    p(j) is proportional to tau[current][j]**alpha * (1 / d(current, j))**beta.
    """
    raise NotImplementedError(
        "TODO: implement transition_probabilities in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def construct_tour(
    problem: TourProblem, tau: list[list[float]], rng: random.Random, alpha: float, beta: float
) -> list[int]:
    """One ant's tour: from the dock, choose each next stop at random by the probabilities."""
    raise NotImplementedError(
        "TODO: implement construct_tour in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def update_pheromone(
    tau: list[list[float]], tours: list[list[int]], lengths: list[int], rho: float, q: float
) -> None:
    """Update tau in place: evaporation, then every ant's deposit.

    First every entry is multiplied by (1 - rho). Then every ant adds q / L (L: the
    length of its tour) to tau[a][b] and tau[b][a] for each edge of its closed tour,
    dock → tour[0] → … → tour[-1] → dock.
    """
    raise NotImplementedError(
        "TODO: implement update_pheromone in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def ant_colony(
    problem: TourProblem,
    ants: int,
    iterations: int,
    rng: random.Random,
    alpha: float = 1.0,
    beta: float = 3.0,
    rho: float = 0.2,
    q: float = 1.0,
    tau0: float = 1.0,
) -> tuple[list[int], list[int]]:
    """Ant System; return (best tour found, history).

    The pheromone table starts with tau0 everywhere. In every iteration each ant
    builds a tour, every tour is measured, and the pheromone is updated with all of
    them. history[k] is the best length found up to iteration k.
    """
    raise NotImplementedError(
        "TODO: implement ant_colony in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
