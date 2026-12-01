"""Self-check for lesson 4.1: local search and simulated annealing.

Run from the repository root:

    uv run pytest modules/04_nature_inspired/01_local_search

Hill climbing is deterministic, so it is compared with the course's version move by
move. Simulated annealing is random, so it is checked with fixed seeds: the same seed
must give the same tour, and on the 12-stop order it must find the shortest tour in
at least 8 of 10 seeds (the course's version finds it in all 10).
"""

import math
import numbers
import random

import pytest

from introai.optimize import SMALL_ORDER_OPTIMUM, exponential_schedule, small_order
from introai.optimize.examples import OPTIMIZE_EXAMPLES
from introai.optimize.reference import best_neighbour as reference_best_neighbour
from introai.optimize.reference import hill_climbing as reference_hill_climbing
from introai.optimize.reference import two_opt as reference_two_opt
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget
from introai.testing.optimize import evaluations, is_permutation, results_under_global_seeds
from introai.trace import TraceLimitExceeded, record

LIMIT = 50_000  # tours measured with problem.tour_length during one call
STEP_BUDGET = 5_000_000  # lines executed in task.py during one call
PART_A_TOLERANCE = 0.005
ACCEPTANCE_PAIRS = [(4, 10), (4, 2), (12, 10), (-6, 2)]
NO_TOURS = (
    "{name} measured no tours with problem.tour_length. Measure every tour with it: the "
    "tests (and the experiments) count these measurements."
)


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
            f"{name} measured more than {limit:,} tours — does the loop stop? Hill climbing "
            "stops when no neighbour is shorter; annealing stops when schedule(t) is 0."
        )
    except RecursionError:
        failure = f"{name} recursed too deeply — does it stop?"
    except StepBudgetExceeded:
        failure = f"{name} ran for too long — is there a loop that never ends?"
    except OverflowError:
        failure = (
            f"{name} overflowed in math.exp. For Δ ≤ 0 return 1 without computing the "
            "exponential (e^(−Δ/T) is then huge when T is small). For Δ > 0 check the sign of "
            "the exponent: e^(−Δ/T) is never more than 1."
        )
    except ValueError as error:
        failure = f"{name} raised ValueError: {error}"
    pytest.fail(failure, pytrace=False)


def call(impl, name, *args, limit=LIMIT):
    return run(impl, name, *args, limit=limit)[0]


def example(name):
    return OPTIMIZE_EXAMPLES[name]()


def random_tours(problem, count, seed=0):
    rng = random.Random(seed)
    return [problem.random_tour(rng) for _ in range(count)]


def tour_of(name, got, n):
    """``got`` as a list, or a failure when it is not a tour of stops 1…n."""
    if got is None or not is_permutation(list(got) if isinstance(got, tuple) else got, n):
        pytest.fail(f"{name} returned {got!r}, which is not a tour of stops 1…{n}", pytrace=False)
    return list(got)


def describe(move):
    return "None" if move is None else f"({move[0]}, {move[1]})"


# --- Part A: a climb by hand -------------------------------------------------------------


def exercise_moves():
    ex = example("two_opt_exercise")
    n = len(ex.start)
    return ex, [(i, j) for i in range(n - 1) for j in range(i + 1, n)]


def test_part_a_neighbour_lengths(impl):
    # pytrace=False: no traceback, so pytest cannot print `expected`. Never reveal it.
    ex, moves = exercise_moves()
    expected = {m: ex.problem.tour_length(reference_two_opt(ex.start, *m)) for m in moves}
    given = impl.NEIGHBOUR_LENGTHS
    if not isinstance(given, dict):
        pytest.fail("Part A: NEIGHBOUR_LENGTHS must be a dictionary", pytrace=False)
    missing = [describe(m) for m in moves if given.get(m) is None]
    if missing:
        pytest.fail(f"Part A: fill in NEIGHBOUR_LENGTHS for {', '.join(missing)}", pytrace=False)
    if not all(
        isinstance(given[m], numbers.Real) and not isinstance(given[m], bool) for m in moves
    ):
        pytest.fail("Part A: every value in NEIGHBOUR_LENGTHS must be a number", pytrace=False)
    wrong = sum(given[m] != expected[m] for m in moves)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 6 lengths in NEIGHBOUR_LENGTHS are not right yet. Reverse "
            "positions i…j of the start tour, then add the five distances of the closed tour: "
            "dock, the four stops in the new order, dock.",
            pytrace=False,
        )


def test_part_a_best_move(impl):
    ex, _ = exercise_moves()
    given = impl.BEST_MOVE
    if given is None:
        pytest.fail("Part A: fill in BEST_MOVE in task.py", pytrace=False)
    if not (isinstance(given, tuple) and len(given) == 2):
        pytest.fail("Part A: BEST_MOVE must be a pair (i, j), like (0, 2)", pytrace=False)
    if given != reference_best_neighbour(ex.problem, ex.start):
        pytest.fail(
            "Part A: BEST_MOVE is not right yet. Steepest ascent takes the move to the shortest "
            "of the six neighbours, provided it is shorter than the start tour.",
            pytrace=False,
        )


def test_part_a_local_optimum_length(impl):
    ex, _ = exercise_moves()
    given = impl.LOCAL_OPTIMUM_LENGTH
    if given is None:
        pytest.fail("Part A: fill in LOCAL_OPTIMUM_LENGTH in task.py", pytrace=False)
    if not isinstance(given, numbers.Integral) or isinstance(given, bool):
        pytest.fail("Part A: LOCAL_OPTIMUM_LENGTH must be a whole number", pytrace=False)
    end = reference_hill_climbing(ex.problem, ex.start)
    if given != ex.problem.tour_length(end):
        pytest.fail(
            "Part A: LOCAL_OPTIMUM_LENGTH is not right yet. After the first move, list the six "
            "neighbours of the new tour and move again; stop when no neighbour is shorter.",
            pytrace=False,
        )


def test_part_a_acceptance(impl):
    given = impl.ACCEPTANCE
    if not isinstance(given, list | tuple) or len(given) != len(ACCEPTANCE_PAIRS):
        pytest.fail("Part A: ACCEPTANCE must be a list of four numbers", pytrace=False)
    if any(value is None for value in given):
        pytest.fail("Part A: fill in every value of ACCEPTANCE", pytrace=False)
    if not all(isinstance(v, numbers.Real) and not isinstance(v, bool) for v in given):
        pytest.fail("Part A: every value in ACCEPTANCE must be a number", pytrace=False)
    expected = [1.0 if d <= 0 else math.exp(-d / t) for d, t in ACCEPTANCE_PAIRS]
    wrong = sum(abs(g - e) > PART_A_TOLERANCE for g, e in zip(given, expected))
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 4 values in ACCEPTANCE are not right yet. A shorter or "
            "equal tour is always accepted; a tour longer by Δ with probability e^(−Δ/T).",
            pytrace=False,
        )


# --- Part B: 2-opt moves and hill climbing -----------------------------------------------


@pytest.mark.parametrize(
    "i, j, expected",
    [
        (0, 1, [2, 1, 3, 4, 5, 6]),
        (1, 3, [1, 4, 3, 2, 5, 6]),
        (0, 5, [6, 5, 4, 3, 2, 1]),
        (4, 5, [1, 2, 3, 4, 6, 5]),
    ],
)
def test_two_opt_reverses_the_segment(impl, i, j, expected):
    got = call(impl, "two_opt", [1, 2, 3, 4, 5, 6], i, j)
    if not isinstance(got, list | tuple):
        pytest.fail(f"two_opt returned {got!r}: it must return the new tour, a list", pytrace=False)
    if list(got) != expected:
        pytest.fail(
            f"two_opt([1, 2, 3, 4, 5, 6], {i}, {j}) returned {list(got)}, expected {expected}: "
            f"positions {i}…{j} reversed, both ends included",
            pytrace=False,
        )


def test_two_opt_does_not_change_its_input(impl):
    tour = [1, 2, 3, 4, 5, 6]
    call(impl, "two_opt", tour, 1, 4)
    if tour != [1, 2, 3, 4, 5, 6]:
        pytest.fail(
            f"two_opt changed the tour it was given into {tour}. Build a new list: the caller "
            "still needs the old tour (hill climbing compares it with all its neighbours).",
            pytrace=False,
        )


def test_best_neighbour_is_the_steepest_move(impl):
    worked = example("two_opt_worked")
    cases = [(worked.problem, worked.start)]
    problem = small_order()
    cases += [(problem, tour) for tour in random_tours(problem, 20)]
    for case_problem, tour in cases:
        got = call(impl, "best_neighbour", case_problem, list(tour))
        expected = reference_best_neighbour(case_problem, tour)
        if got is not None:
            got = tuple(got)
        if got != expected:
            pytest.fail(
                f"best_neighbour returned {describe(got)} for the tour {tour} (length "
                f"{case_problem.tour_length(tour)}), expected {describe(expected)}. Check all "
                "n(n − 1)/2 moves and take the one with the shortest tour, if it is shorter "
                "than the current one.",
                pytrace=False,
            )


def test_best_neighbour_keeps_the_first_of_equal_moves(impl):
    ties = example("ties_table")
    got = call(impl, "best_neighbour", ties.problem, list(ties.start))
    if got is None or tuple(got) != (0, 1):
        pytest.fail(
            f"best_neighbour returned {describe(got)}: moves (0, 1) and (1, 2) both give the "
            "shortest neighbour (29), and the rule keeps the first in move order, (0, 1). "
            "Replace the best move only when a neighbour is strictly shorter.",
            pytrace=False,
        )


def test_best_neighbour_returns_none_at_a_local_optimum(impl):
    worked = example("two_opt_worked")
    problem = small_order()
    for case_problem, tour in [
        (worked.problem, [2, 3, 1, 4]),
        (problem, reference_hill_climbing(problem, random_tours(problem, 1, seed=7)[0])),
    ]:
        got = call(impl, "best_neighbour", case_problem, tour)
        if got is not None:
            pytest.fail(
                f"best_neighbour returned {describe(got)} for {tour}, a local optimum: no "
                "neighbour is shorter, so it must return None. A neighbour of equal length "
                "(the full reversal always is one) is not an improvement.",
                pytrace=False,
            )


def test_hill_climbing_reaches_a_local_optimum(impl):
    problem = small_order()
    for start in random_tours(problem, 20, seed=1):
        end = tour_of("hill_climbing", call(impl, "hill_climbing", problem, list(start)), problem.n)
        move = reference_best_neighbour(problem, end)
        if move is not None:
            pytest.fail(
                f"hill_climbing stopped at {list(end)} (length {problem.tour_length(end)}), but "
                f"the move {describe(move)} still shortens it. Repeat best_neighbour until it "
                "returns None.",
                pytrace=False,
            )
        if problem.tour_length(end) > problem.tour_length(start):
            pytest.fail("hill_climbing returned a tour longer than the start", pytrace=False)


def test_hill_climbing_follows_the_steepest_moves(impl):
    problem = small_order()
    for start in random_tours(problem, 10, seed=2):
        got = tour_of("hill_climbing", call(impl, "hill_climbing", problem, list(start)), problem.n)
        expected = reference_hill_climbing(problem, start)
        if got != expected:
            pytest.fail(
                f"From {start} hill_climbing ended at {got} (length {problem.tour_length(got)}), "
                f"but steepest ascent with the lesson's tie rule ends at {expected} (length "
                f"{problem.tour_length(expected)}). Each step must take the move returned by "
                "best_neighbour, not the first move that helps.",
                pytrace=False,
            )


# --- Part B: simulated annealing ---------------------------------------------------------


def test_acceptance_probability(impl):
    cases = [(-3, 2, 1.0), (0, 2, 1.0), (4, 10, math.exp(-0.4)), (12, 10, math.exp(-1.2))]
    cases += [(1000, 0.001, 0.0), (-1000, 0.001, 1.0)]
    for delta, temperature, expected in cases:
        got = call(impl, "acceptance_probability", delta, temperature)
        if not isinstance(got, numbers.Real) or abs(got - expected) > 1e-9:
            pytest.fail(
                f"acceptance_probability({delta}, {temperature}) returned {got}, expected "
                f"{expected:.6g}. For Δ ≤ 0 it is 1; otherwise e^(−Δ/T).",
                pytrace=False,
            )


def annealing(impl, problem, start, schedule, seed):
    got, trace = run(
        impl, "simulated_annealing", problem, list(start), schedule, random.Random(seed)
    )
    return tour_of("simulated_annealing", got, problem.n), trace


def test_annealing_stops_when_the_temperature_reaches_zero(impl):
    problem = small_order()
    start = random_tours(problem, 1, seed=3)[0]
    got, _ = annealing(impl, problem, start, exponential_schedule(5, 0, 1), 0)
    if got != start:
        pytest.fail(
            "simulated_annealing with schedule(1) == 0 must return the start tour: at t = 1 the "
            "temperature is already 0, so it stops before any move.",
            pytrace=False,
        )
    asked = []
    base = exponential_schedule(5, 0.01, 50)

    def schedule(t):
        asked.append(t)
        return base(t)

    annealing(impl, problem, start, schedule, 0)
    if not asked or asked[0] != 1:
        pytest.fail(
            f"simulated_annealing first asked for schedule({asked[0] if asked else '…'}); the "
            "steps are t = 1, 2, 3, …",
            pytrace=False,
        )
    if max(asked) > 50:
        pytest.fail(
            "schedule(50) returned 0, but simulated_annealing kept going and asked for "
            f"schedule({max(asked)}). Stop as soon as the temperature is 0.",
            pytrace=False,
        )
    if 50 not in asked:
        pytest.fail(
            f"simulated_annealing stopped after schedule({max(asked)}), before the temperature "
            "reached 0 (at t = 50). Keep going while schedule(t) is above 0.",
            pytrace=False,
        )


def test_annealing_measures_each_new_tour_once(impl):
    problem = small_order()
    start = random_tours(problem, 1, seed=3)[0]
    _, trace = annealing(impl, problem, start, exponential_schedule(5, 0.01, 50), 0)
    measured = len(evaluations(trace))
    if measured == 0:
        pytest.fail(NO_TOURS.format(name="simulated_annealing"), pytrace=False)
    if measured > 51:
        pytest.fail(
            f"in 49 steps simulated_annealing measured {measured} tours; the start and one new "
            "tour per step make 50. Measure each new tour once with problem.tour_length and keep "
            "the lengths of the current and the best tour in variables: the measurements are "
            "the budget that the experiments compare.",
            pytrace=False,
        )


def test_annealing_returns_the_best_tour_it_saw(impl):
    problem = small_order()
    start = random_tours(problem, 1, seed=4)[0]
    hot = exponential_schedule(50, 0, 200)
    got, trace = annealing(impl, problem, start, hot, 1)
    lengths = [length for _, length in evaluations(trace)]
    if not lengths:
        pytest.fail(NO_TOURS.format(name="simulated_annealing"), pytrace=False)
    if problem.tour_length(got) != min(lengths):
        pytest.fail(
            f"at a high temperature simulated_annealing returned a tour of length "
            f"{problem.tour_length(got)}, but it measured one of length {min(lengths)}. Keep the "
            "best tour seen and return it, not the last current tour.",
            pytrace=False,
        )


def test_annealing_returns_a_permutation_no_longer_than_the_start(impl):
    problem = small_order()
    for seed, start in enumerate(random_tours(problem, 5, seed=5)):
        got, _ = annealing(impl, problem, start, exponential_schedule(10, 0.01, 300), seed)
        if problem.tour_length(got) > problem.tour_length(start):
            pytest.fail(
                "simulated_annealing returned a tour longer than the start; the best tour seen "
                "is never longer than the start, which it has also seen",
                pytrace=False,
            )


def test_annealing_is_reproducible(impl):
    problem = small_order()
    start = random_tours(problem, 1, seed=6)[0]
    schedule = exponential_schedule(10, 0.01, 300)
    first, _ = annealing(impl, problem, start, schedule, 3)
    again, _ = annealing(impl, problem, start, schedule, 3)
    if first != again:
        pytest.fail(
            "two runs with random.Random(3) returned different tours: every random choice must "
            "use the rng that simulated_annealing is given",
            pytrace=False,
        )


def test_annealing_uses_only_the_given_rng(impl):
    problem = small_order()
    start = random_tours(problem, 1, seed=6)[0]
    schedule = exponential_schedule(10, 0.01, 300)
    first, second = results_under_global_seeds(
        lambda: annealing(impl, problem, start, schedule, 3)[0]
    )
    if first != second:
        pytest.fail(
            "with the same rng simulated_annealing returned different tours after random.seed "
            "changed: it uses the random module somewhere. Use rng.sample and rng.random.",
            pytrace=False,
        )


def test_annealing_escapes_a_local_optimum(impl):
    trap = example("annealing_trap")
    schedule = exponential_schedule(10, 0.01, 500)
    hits = 0
    for seed in range(10):
        got, _ = annealing(impl, trap.problem, trap.start, schedule, seed)
        hits += trap.problem.tour_length(got) == 16
    if hits < 8:
        pytest.fail(
            f"simulated_annealing found the shortest tour (16) of the trap table in {hits} of 10 "
            "seeds; the course's version finds it in all 10. Every neighbour of the start (18) "
            "is longer except its reversal, so the search must sometimes accept a longer tour.",
            pytrace=False,
        )


def test_annealing_finds_the_optimum_of_the_test_order(impl):
    problem = small_order()
    schedule = exponential_schedule(10, 0.002, 3000)
    lengths = []
    for seed in range(10):
        start = problem.random_tour(random.Random(seed))
        got, _ = annealing(impl, problem, start, schedule, seed)
        lengths.append(problem.tour_length(got))
    hits = lengths.count(SMALL_ORDER_OPTIMUM)
    if hits < 8:
        pytest.fail(
            f"simulated_annealing found the shortest tour ({SMALL_ORDER_OPTIMUM}) in {hits} of 10 "
            f"seeds (lengths {sorted(lengths)}); the course's version finds it in all 10. Does "
            "the temperature fall with t, and does a longer tour get accepted with probability "
            "e^(−Δ/T)?",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the search yourself instead of importing the "
        "course's reference version"
    )
