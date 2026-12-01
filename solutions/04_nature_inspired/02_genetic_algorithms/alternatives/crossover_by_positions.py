"""Alternative: OX written as a loop over the free positions instead of slices."""

import random

from introai.optimize import TourProblem

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

CROSSOVER_CHILDREN: list[list[int] | None] = [
    [6, 5, 1, 8, 2, 4, 7, 3],
    [7, 1, 5, 2, 8, 6, 4, 3],
]

TOURNAMENT_WINNERS: list[int | None] = [5, 3, 2]

ROULETTE: list[float | None] = [0.3704, 0.2963, 0.1852, 0.1481]


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def reverse_segment(tour: list[int], i: int, j: int) -> list[int]:
    """A new tour with positions i…j reversed: the 2-opt move of lesson 4.1, used as mutation."""
    return tour[:i] + tour[i : j + 1][::-1] + tour[j + 1 :]


def order_crossover(p1: list[int], p2: list[int], i: int, j: int) -> list[int]:
    """Order crossover (OX): a child that keeps p1[i…j] in place."""
    n = len(p1)
    child = [None] * n
    for k in range(i, j + 1):
        child[k] = p1[k]
    used = set(child[i : j + 1])
    source = (j + 1) % n
    for step in range(n):
        position = (j + 1 + step) % n
        if child[position] is not None:
            continue
        while p2[source] in used:
            source = (source + 1) % n
        child[position] = p2[source]
        used.add(p2[source])
    return child


def tournament(
    population: list[list[int]], lengths: list[int], contestants: list[int]
) -> list[int]:
    """The tour of the contestant with the shortest length; on ties the first contestant."""
    winner = contestants[0]
    for k in contestants[1:]:
        if lengths[k] < lengths[winner]:
            winner = k
    return population[winner]


def genetic_algorithm(
    problem: TourProblem,
    population_size: int,
    generations: int,
    rng: random.Random,
    mutation_rate: float = 0.2,
    tournament_size: int = 3,
) -> tuple[list[int], list[int]]:
    """A genetic algorithm for the shortest tour; return (best tour, history)."""
    n = problem.n
    population = [problem.random_tour(rng) for _ in range(population_size)]
    lengths = [problem.tour_length(tour) for tour in population]
    history = [min(lengths)]
    for _ in range(generations):
        elite = population[lengths.index(min(lengths))]
        children = [elite]
        while len(children) < population_size:
            a = tournament(population, lengths, rng.sample(range(population_size), tournament_size))
            b = tournament(population, lengths, rng.sample(range(population_size), tournament_size))
            i, j = sorted(rng.sample(range(n), 2))
            child = order_crossover(a, b, i, j)
            if rng.random() < mutation_rate:
                i, j = sorted(rng.sample(range(n), 2))
                child = reverse_segment(child, i, j)
            children.append(child)
        population = children
        lengths = [problem.tour_length(tour) for tour in population]
        history.append(min(lengths))
    return population[lengths.index(min(lengths))], history
