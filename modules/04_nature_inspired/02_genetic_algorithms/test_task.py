"""Self-check for lesson 4.2: genetic algorithms.

Run from the repository root:

    uv run pytest modules/04_nature_inspired/02_genetic_algorithms

Crossover and tournaments get their cut points and contestants as arguments, so they
are checked exactly. The whole algorithm is random, so it is checked with fixed seeds:
the best length must never get worse from one generation to the next (elitism), the
same seed must give the same result, and on the 12-stop order the tour must be within
5% of the shortest one in at least 8 of 10 seeds (the course's version: all 10).
"""

import numbers
import random

import pytest

from introai.optimize import SMALL_ORDER_OPTIMUM, small_order
from introai.optimize.examples import OPTIMIZE_EXAMPLES
from introai.optimize.reference import order_crossover as reference_order_crossover
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget
from introai.testing.optimize import evaluations, is_permutation, results_under_global_seeds
from introai.trace import TraceLimitExceeded, record

LIMIT = 50_000  # tours measured with problem.tour_length during one call
STEP_BUDGET = 10_000_000  # lines executed in task.py during one call
PART_A_TOLERANCE = 0.005
GOOD = 130  # within 5% of the shortest tour of the 12-stop order (124)


def run(impl, name, *args, limit=LIMIT):
    """Call impl.<name>(*args); return (result, trace). Crashes and endless loops become hints."""
    failure = None
    try:
        with (
            record(limit=limit, kinds={"evaluate"}) as trace,
            step_budget(impl.__file__, STEP_BUDGET),
        ):
            return getattr(impl, name)(*args), trace
    except NotImplementedError:
        failure = f"{name} is not written yet"
    except TraceLimitExceeded:
        failure = (
            f"{name} measured more than {limit:,} tours — does the loop run only "
            "`generations` times, with `population_size` tours in each generation?"
        )
    except RecursionError:
        failure = f"{name} recursed too deeply — does it stop?"
    except StepBudgetExceeded:
        failure = f"{name} ran for too long — is there a loop that never ends?"
    except ValueError as error:
        failure = (
            f"{name} raised ValueError: {error}. If a tour lists a stop twice, check the "
            "crossover: every child must hold each stop exactly once."
        )
    pytest.fail(failure, pytrace=False)


def call(impl, name, *args):
    return run(impl, name, *args)[0]


def tour_of(name, got, n):
    if got is None or not is_permutation(list(got) if isinstance(got, tuple) else got, n):
        pytest.fail(f"{name} returned {got!r}, which is not a tour of stops 1…{n}", pytrace=False)
    return list(got)


def child_of(got):
    """The child returned by order_crossover as a list, or a failure with a hint."""
    if not isinstance(got, list | tuple):
        pytest.fail(
            f"order_crossover returned {got!r}: it must return the child, a new list",
            pytrace=False,
        )
    return list(got)


def evolve(impl, problem, population_size, generations, seed, mutation_rate=0.2):
    """Run the student's GA; check the shape of what it returns."""
    child_of(call(impl, "order_crossover", [1, 2, 3, 4, 5], [5, 4, 3, 2, 1], 1, 2))
    result, trace = run(
        impl,
        "genetic_algorithm",
        problem,
        population_size,
        generations,
        random.Random(seed),
        mutation_rate,
    )
    if not (isinstance(result, tuple | list) and len(result) == 2):
        pytest.fail("genetic_algorithm must return a pair (best tour, history)", pytrace=False)
    best, history = result
    best = tour_of("genetic_algorithm", best, problem.n)
    if not isinstance(history, list | tuple) or len(history) != generations + 1:
        pytest.fail(
            f"history must be a list with one best length per population: the first one and "
            f"{generations} generations, {generations + 1} in all; got "
            f"{len(history) if isinstance(history, list | tuple) else history!r}",
            pytrace=False,
        )
    if not all(isinstance(h, numbers.Real) and not isinstance(h, bool) for h in history):
        pytest.fail("every value in history must be a tour length (a number)", pytrace=False)
    return best, list(history), trace


# --- Part A: crossover and selection by hand ---------------------------------------------


def test_part_a_crossover_children(impl):
    # pytrace=False: no traceback, so pytest cannot print `expected`. Never reveal it.
    ex = OPTIMIZE_EXAMPLES["ox_exercise"]()
    expected = [
        reference_order_crossover(ex.p1, ex.p2, ex.i, ex.j),
        reference_order_crossover(ex.p2, ex.p1, ex.i, ex.j),
    ]
    given = impl.CROSSOVER_CHILDREN
    if not isinstance(given, list | tuple) or len(given) != 2:
        pytest.fail("Part A: CROSSOVER_CHILDREN must be a list of two children", pytrace=False)
    if any(child is None for child in given):
        pytest.fail("Part A: fill in both children in CROSSOVER_CHILDREN", pytrace=False)
    if not all(isinstance(child, list | tuple) and len(child) == 8 for child in given):
        pytest.fail("Part A: each child is a list of 8 genes", pytrace=False)
    wrong = sum(g != e for child, exp in zip(given, expected) for g, e in zip(child, exp))
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 16 genes in CROSSOVER_CHILDREN are not right yet. The "
            "child keeps the first parent's genes at positions i…j; the other positions, from "
            "j + 1 on and wrapping around, take the second parent's genes in its order, "
            "starting after position j and skipping genes the child already has.",
            pytrace=False,
        )


def test_part_a_tournament_winners(impl):
    ex = OPTIMIZE_EXAMPLES["tournament_exercise"]()
    expected = []
    for group in ex.contestants:
        winner = group[0]
        for k in group[1:]:
            if ex.lengths[k] < ex.lengths[winner]:
                winner = k
        expected.append(winner)
    given = impl.TOURNAMENT_WINNERS
    if not isinstance(given, list | tuple) or len(given) != len(expected):
        pytest.fail("Part A: TOURNAMENT_WINNERS must be a list of three indices", pytrace=False)
    if any(g is None for g in given):
        pytest.fail("Part A: fill in every winner in TOURNAMENT_WINNERS", pytrace=False)
    wrong = sum(g != e for g, e in zip(given, expected))
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 3 winners in TOURNAMENT_WINNERS are not right yet. The "
            "winner is the contestant with the shortest tour; of equal tours, the one listed "
            "first among the contestants. Write indices, not lengths.",
            pytrace=False,
        )


def test_part_a_roulette(impl):
    lengths = OPTIMIZE_EXAMPLES["roulette_exercise"]().lengths
    weights = [1 / length for length in lengths]
    expected = [w / sum(weights) for w in weights]
    given = impl.ROULETTE
    if not isinstance(given, list | tuple) or len(given) != len(expected):
        pytest.fail("Part A: ROULETTE must be a list of four numbers", pytrace=False)
    if any(g is None for g in given):
        pytest.fail("Part A: fill in every value of ROULETTE", pytrace=False)
    if not all(isinstance(g, numbers.Real) and not isinstance(g, bool) for g in given):
        pytest.fail("Part A: every value in ROULETTE must be a number", pytrace=False)
    wrong = sum(abs(g - e) > PART_A_TOLERANCE for g, e in zip(given, expected))
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 4 values in ROULETTE are not right yet. The fitness of a "
            "tour is 1/L; each probability is a fitness divided by the sum of all four.",
            pytrace=False,
        )


# --- Part B: crossover and tournaments ---------------------------------------------------


CROSSOVER_CASES = [
    ([1, 2, 3, 4, 5, 6, 7, 8], [8, 6, 4, 2, 7, 5, 3, 1], 3, 5),  # the lesson's example
    ([2, 5, 1, 4, 3, 6], [6, 1, 3, 5, 2, 4], 0, 5),  # the whole first parent
    ([2, 5, 1, 4, 3, 6], [6, 1, 3, 5, 2, 4], 3, 5),  # j at the end: the fill wraps to 0
    ([2, 5, 1, 4, 3, 6], [6, 1, 3, 5, 2, 4], 0, 1),  # i at the start
    ([4, 1, 7, 3, 6, 2, 5], [1, 2, 3, 4, 5, 6, 7], 2, 3),  # adjacent cut points
]


@pytest.mark.parametrize("p1, p2, i, j", CROSSOVER_CASES)
def test_order_crossover_examples(impl, p1, p2, i, j):
    got = child_of(call(impl, "order_crossover", list(p1), list(p2), i, j))
    expected = reference_order_crossover(p1, p2, i, j)
    if got != expected:
        pytest.fail(
            f"order_crossover({p1}, {p2}, {i}, {j}) returned {list(got)}, expected {expected}. "
            f"Keep p1[{i}…{j}] in place; fill the other positions from {(j + 1) % len(p1)} on, "
            f"wrapping around, with p2's genes in p2's order, starting after position {j}.",
            pytrace=False,
        )


def test_order_crossover_gives_a_permutation(impl):
    rng = random.Random(0)
    for _ in range(200):
        n = rng.randint(4, 12)
        p1, p2 = rng.sample(range(1, n + 1), n), rng.sample(range(1, n + 1), n)
        i, j = sorted(rng.sample(range(n), 2))
        got = child_of(call(impl, "order_crossover", p1, p2, i, j))
        if not is_permutation(got, n):
            pytest.fail(
                f"order_crossover({p1}, {p2}, {i}, {j}) returned {list(got)}, which does not "
                f"hold each of 1…{n} exactly once. A child that repeats a stop is not a tour.",
                pytrace=False,
            )


def test_order_crossover_does_not_change_the_parents(impl):
    p1, p2 = [1, 2, 3, 4, 5, 6, 7, 8], [8, 6, 4, 2, 7, 5, 3, 1]
    call(impl, "order_crossover", p1, p2, 2, 5)
    if p1 != [1, 2, 3, 4, 5, 6, 7, 8] or p2 != [8, 6, 4, 2, 7, 5, 3, 1]:
        pytest.fail(
            f"order_crossover changed a parent (now {p1} and {p2}). Build the child in a new "
            "list: the parents stay in the population and may be chosen again.",
            pytrace=False,
        )


def test_tournament_picks_the_shortest(impl):
    population = [[k + 1] for k in range(7)]
    lengths = [30, 21, 47, 21, 35, 18, 21]
    cases = [([0, 2, 4], 0), ([2, 1, 6], 1), ([6, 3, 1], 6), ([0, 5, 2], 5), ([4], 4)]
    for contestants, winner in cases:
        got = call(impl, "tournament", population, lengths, list(contestants))
        if not isinstance(got, list | tuple):
            pytest.fail(
                f"tournament returned {got!r}: return the winner's tour, population[k], not its "
                "index k (Part A asks for indices, Part B for tours)",
                pytrace=False,
            )
        if list(got) != population[winner]:
            pytest.fail(
                f"tournament with lengths {lengths} and contestants {contestants} returned "
                f"{got}, expected the tour of individual {winner}, {population[winner]}. The "
                "shortest tour wins; of equal tours, the contestant listed first.",
                pytrace=False,
            )


# --- Part B: the whole algorithm ---------------------------------------------------------


def test_genetic_algorithm_returns_a_tour_and_its_history(impl):
    problem = small_order()
    best, history, trace = evolve(impl, problem, 20, 10, 0)
    if not evaluations(trace):
        pytest.fail(
            "genetic_algorithm measured no tours with problem.tour_length. Measure every tour "
            "with it: the tests count these measurements.",
            pytrace=False,
        )
    if problem.tour_length(best) != history[-1]:
        pytest.fail(
            f"the returned tour has length {problem.tour_length(best)}, but history ends with "
            f"{history[-1]}: return the best tour of the last population",
            pytrace=False,
        )


def test_history_never_gets_worse(impl):
    problem = small_order()
    for seed in range(5):
        _, history, _ = evolve(impl, problem, 30, 40, seed, 0.5)
        for generation, (before, after) in enumerate(zip(history, history[1:]), start=1):
            if after > before:
                pytest.fail(
                    f"with seed {seed} the best length went from {before} to {after} in "
                    f"generation {generation}. With elitism the best tour of a population is "
                    "copied unchanged into the next one, so the best length never gets worse.",
                    pytrace=False,
                )


def test_history_matches_the_tours(impl):
    problem = small_order()
    for seed in range(5):
        best, history, trace = evolve(impl, problem, 60, 150, seed, 0.5)
        measured = {length for _, length in evaluations(trace)}
        unknown = [h for h in history if h not in measured]
        if unknown:
            pytest.fail(
                f"history holds {unknown[0]}, a length no measured tour had. Record the lengths "
                "that problem.tour_length returned for the population.",
                pytrace=False,
            )
        length = problem.tour_length(best)
        if not (min(history) == history[-1] == length):
            pytest.fail(
                f"with seed {seed} history ends with {history[-1]} and its minimum is "
                f"{min(history)}, but the returned tour now has length {length}. Is a tour "
                "changed in place after it was measured? The elite and the parents must stay "
                "as they were; mutate only a new child.",
                pytrace=False,
            )


def test_genetic_algorithm_is_reproducible(impl):
    problem = small_order()
    first = evolve(impl, problem, 20, 15, 3, 0.5)[:2]
    again = evolve(impl, problem, 20, 15, 3, 0.5)[:2]
    if first != again:
        pytest.fail(
            "two runs with random.Random(3) gave different results: every random choice must "
            "use the rng that genetic_algorithm is given",
            pytrace=False,
        )


def test_genetic_algorithm_uses_only_the_given_rng(impl):
    problem = small_order()
    first, second = results_under_global_seeds(lambda: evolve(impl, problem, 20, 15, 3, 0.5)[:2])
    if first != second:
        pytest.fail(
            "with the same rng genetic_algorithm gave different results after random.seed "
            "changed: it uses the random module somewhere. Use rng.sample and rng.random.",
            pytrace=False,
        )


def test_genetic_algorithm_finds_a_good_tour(impl):
    problem = small_order()
    lengths = [evolve(impl, problem, 60, 150, seed, 0.5)[1][-1] for seed in range(10)]
    good = sum(length <= GOOD for length in lengths)
    if good < 8:
        pytest.fail(
            f"genetic_algorithm (population 60, 150 generations, mutation 0.5) came within 5% "
            f"of the shortest tour ({SMALL_ORDER_OPTIMUM}, so at most {GOOD}) in {good} of 10 "
            f"seeds (lengths {sorted(lengths)}); the course's version does in all 10. Do the "
            "tournaments pick the shortest tours, and does the elite survive?",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the algorithm yourself instead of importing the "
        "course's reference version"
    )
