"""Lesson 4.2: genetic algorithms.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: do one order crossover, three tournaments and a roulette by hand.
Part B: implement order_crossover, tournament and genetic_algorithm.

Check your work from the repository root:

    uv run pytest modules/04_nature_inspired/02_genetic_algorithms
"""

import random

from introai.optimize import TourProblem

# ---------------------------------------------------------------------------------------
# Part A: compute it by hand.
# The parents, the population and the lengths are in the lesson, section "Your turn".
# ---------------------------------------------------------------------------------------

# The two children: OX(parent 1, parent 2) and OX(parent 2, parent 1), with i = 2, j = 4.
CROSSOVER_CHILDREN: list[list[int] | None] = [None, None]

# The winner of each of the three tournaments: an index into the population.
TOURNAMENT_WINNERS: list[int | None] = [None, None, None]

# The probability that roulette selection picks each of the four tours (fitness 1/L),
# rounded to four decimals.
ROULETTE: list[float | None] = [None, None, None, None]


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a tour is a list of stop numbers 1…n; the dock (0) is left out;
#   - measure tours only with problem.tour_length(tour): the tests count these
#     measurements;
#   - make a new population with problem.random_tour(rng);
#   - every random choice uses the rng you are given, never the random module:
#     rng.sample(range(k), m) draws m different indices, rng.random() a number in [0, 1);
#   - never change a tour that is already in the population: build new lists.
# ---------------------------------------------------------------------------------------


def reverse_segment(tour: list[int], i: int, j: int) -> list[int]:
    """A new tour with positions i…j reversed: the 2-opt move of lesson 4.1, used as mutation."""
    return tour[:i] + tour[i : j + 1][::-1] + tour[j + 1 :]


def order_crossover(p1: list[int], p2: list[int], i: int, j: int) -> list[int]:
    """Order crossover (OX): a child that keeps p1[i…j] in place.

    The other positions, from j + 1 on and wrapping around to 0, get p2's genes in
    p2's order, starting after position j and skipping genes the child already has.
    The parents stay unchanged.
    """
    raise NotImplementedError(
        "TODO: implement order_crossover in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def tournament(
    population: list[list[int]], lengths: list[int], contestants: list[int]
) -> list[int]:
    """The tour of the contestant with the shortest length; on ties the first contestant.

    ``contestants`` are indices into ``population``; ``lengths[k]`` is the length of
    ``population[k]``.
    """
    raise NotImplementedError(
        "TODO: implement tournament in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def genetic_algorithm(
    problem: TourProblem,
    population_size: int,
    generations: int,
    rng: random.Random,
    mutation_rate: float = 0.2,
    tournament_size: int = 3,
) -> tuple[list[int], list[int]]:
    """A genetic algorithm for the shortest tour; return (best tour, history).

    The first population is made of random tours. In every generation the best tour
    (the elite) is copied unchanged; every other child comes from two tournaments, an
    order crossover with random cut points and, with probability ``mutation_rate``, the
    reversal of a random segment. Every tour of a new population is measured, the elite
    too. ``history[g]`` is the best length in population g,
    for g = 0, …, generations. The tour returned is the best of the last population.
    """
    raise NotImplementedError(
        "TODO: implement genetic_algorithm in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
