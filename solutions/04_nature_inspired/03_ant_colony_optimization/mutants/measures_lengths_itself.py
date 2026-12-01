"""Mutant: the colony adds up the distances of each tour itself instead of measuring it.

Violated requirement: tours are measured only with problem.tour_length, which counts the
budget.
Common mistake in the lesson: "Lengths computed on the side".
"""

import random

from introai.optimize import TourProblem

CAUGHT_BY = ("test_ant_colony_measures_its_tours",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

TRANSITION_PROBABILITIES: dict[int, float | None] = {1: 0.1451, 2: 0.3790, 3: 0.1857, 4: 0.2902}

PHEROMONE_AFTER: dict[tuple[int, int], float | None] = {
    (0, 1): 0.5,
    (0, 2): 0.3,
    (0, 3): 1.05,
    (1, 2): 0.8,
    (1, 3): 0.55,
    (2, 3): 0.25,
}


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def transition_probabilities(
    problem: TourProblem,
    tau: list[list[float]],
    current: int,
    unvisited: list[int],
    alpha: float,
    beta: float,
) -> dict[int, float]:
    """The probability of each unvisited stop j being the ant's next stop."""
    weights = {}
    for j in unvisited:
        visibility = 1 / problem.distance(current, j)
        weights[j] = tau[current][j] ** alpha * visibility**beta
    total = sum(weights.values())
    return {j: weight / total for j, weight in weights.items()}


def construct_tour(
    problem: TourProblem, tau: list[list[float]], rng: random.Random, alpha: float, beta: float
) -> list[int]:
    """One ant's tour: from the dock, choose each next stop at random by the probabilities."""
    current = 0
    unvisited = list(range(1, problem.n + 1))
    tour = []
    while unvisited:
        probabilities = transition_probabilities(problem, tau, current, unvisited, alpha, beta)
        stops = list(probabilities)
        current = rng.choices(stops, weights=[probabilities[s] for s in stops])[0]
        tour.append(current)
        unvisited.remove(current)
    return tour


def update_pheromone(
    tau: list[list[float]], tours: list[list[int]], lengths: list[int], rho: float, q: float
) -> None:
    """Update tau in place: evaporation, then every ant's deposit."""
    for row in tau:
        for b in range(len(row)):
            row[b] *= 1 - rho
    for tour, length in zip(tours, lengths):
        stops = [0, *tour, 0]
        for a, b in zip(stops, stops[1:]):
            tau[a][b] += q / length
            tau[b][a] += q / length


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
    """Ant System; return (best tour found, history)."""
    size = problem.n + 1
    tau = [[tau0] * size for _ in range(size)]
    best, best_length = None, None
    history = []
    for _ in range(iterations):
        tours = [construct_tour(problem, tau, rng, alpha, beta) for _ in range(ants)]
        lengths = []
        for tour in tours:
            stops = [0, *tour, 0]
            lengths.append(sum(problem.distance(a, b) for a, b in zip(stops, stops[1:])))
        update_pheromone(tau, tours, lengths, rho, q)
        for tour, length in zip(tours, lengths):
            if best_length is None or length < best_length:
                best, best_length = tour, length
        history.append(best_length)
    return best, history
