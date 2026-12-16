"""Self-check for lesson 4.3: ant colony optimization.

Run from the repository root:

    uv run pytest modules/04_nature_inspired/03_ant_colony_optimization

Transition probabilities and the pheromone update are checked exactly. An ant's
choices are random, so they are checked over many seeds: how often an ant goes to each
stop first must match the probabilities. The whole colony is checked with fixed seeds:
the same seed must give the same result, and on the 12-stop order the colony must find
the shortest tour in at least 8 of 10 seeds (the course's version finds it in all 10).
"""

import copy
import numbers
import random

import pytest

from introai.optimize import SMALL_ORDER_OPTIMUM, small_order
from introai.optimize.examples import OPTIMIZE_EXAMPLES
from introai.optimize.reference import transition_probabilities as reference_probabilities
from introai.optimize.reference import update_pheromone as reference_update
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget
from introai.testing.optimize import is_permutation, results_under_global_seeds
from introai.trace import TraceLimitExceeded, record

LIMIT = 50_000  # tours measured with problem.tour_length during one call
STEP_BUDGET = 10_000_000  # lines executed in task.py during one call
PART_A_TOLERANCE = 0.005
FREQUENCY_TOLERANCE = 0.03
SEEDS_FOR_FREQUENCIES = 2000


def run(impl, name, *args):
    """Call impl.<name>(*args); turn crashes and endless loops into hints."""
    return run_traced(impl, name, *args)[0]


def run_traced(impl, name, *args):
    """Like run, but also return the recorded "evaluate" events."""
    failure = None
    try:
        with (
            record(limit=LIMIT, kinds={"evaluate"}) as trace,
            step_budget(impl.__file__, STEP_BUDGET),
        ):
            return getattr(impl, name)(*args), trace
    except NotImplementedError:
        failure = f"{name} is not written yet"
    except TraceLimitExceeded:
        failure = (
            f"{name} measured more than {LIMIT:,} tours — does the loop run only "
            "`iterations` times, with `ants` tours in each?"
        )
    except RecursionError:
        failure = f"{name} recursed too deeply — does it stop?"
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long — is there a loop that never ends? An ant's tour ends "
            "when no stop is left to visit."
        )
    except ZeroDivisionError:
        failure = (
            f"{name} divided by zero. The visibility is 1/d(i, j): is the ant choosing among "
            "the unvisited stops only, never its current one?"
        )
    except ValueError as error:
        failure = (
            f"{name} raised ValueError: {error}. If a tour lists a stop twice, check that an "
            "ant never goes back to a stop it has visited."
        )
    pytest.fail(failure, pytrace=False)


def tour_of(name, got, n):
    if got is None or not is_permutation(list(got) if isinstance(got, tuple) else got, n):
        pytest.fail(f"{name} returned {got!r}, which is not a tour of stops 1…{n}", pytrace=False)
    return list(got)


def random_tau(size, rng):
    tau = [[1.0] * size for _ in range(size)]
    for a in range(size):
        for b in range(a + 1, size):
            tau[a][b] = tau[b][a] = round(rng.uniform(0.1, 3.0), 3)
    return tau


def skewed_tau(size):
    """The set-up of the frequency test: pheromone 4 on dock–3, 2 on dock–7, 1 elsewhere."""
    tau = [[1.0] * size for _ in range(size)]
    tau[0][3] = tau[3][0] = 4.0
    tau[0][7] = tau[7][0] = 2.0
    return tau


def ants(impl, problem, ants_count, iterations, seed):
    result = run(impl, "ant_colony", problem, ants_count, iterations, random.Random(seed))
    if not (isinstance(result, tuple | list) and len(result) == 2):
        pytest.fail("ant_colony must return a pair (best tour, history)", pytrace=False)
    best, history = result
    best = tour_of("ant_colony", best, problem.n)
    if not isinstance(history, list | tuple) or len(history) != iterations:
        pytest.fail(
            f"history must have one value per iteration ({iterations}); got "
            f"{len(history) if isinstance(history, list | tuple) else history!r}",
            pytrace=False,
        )
    if not all(isinstance(h, numbers.Real) and not isinstance(h, bool) for h in history):
        pytest.fail("every value in history must be a tour length (a number)", pytrace=False)
    return best, list(history)


# --- Part A: one ant step and one update by hand -----------------------------------------


def test_part_a_transition_probabilities(impl):
    # pytrace=False: no traceback, so pytest cannot print `expected`. Never reveal it.
    ex = OPTIMIZE_EXAMPLES["transition_exercise"]()
    expected = reference_probabilities(
        ex.problem, ex.tau, ex.current, ex.unvisited, ex.alpha, ex.beta
    )
    given = impl.TRANSITION_PROBABILITIES
    if not isinstance(given, dict):
        pytest.fail("Part A: TRANSITION_PROBABILITIES must be a dictionary", pytrace=False)
    missing = [str(stop) for stop in expected if given.get(stop) is None]
    if missing:
        pytest.fail(
            f"Part A: fill in TRANSITION_PROBABILITIES for stops {', '.join(missing)}",
            pytrace=False,
        )
    if not all(
        isinstance(given[s], numbers.Real) and not isinstance(given[s], bool) for s in expected
    ):
        pytest.fail("Part A: every probability must be a number", pytrace=False)
    wrong = sum(abs(given[s] - expected[s]) > PART_A_TOLERANCE for s in expected)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 4 values in TRANSITION_PROBABILITIES are not right yet. "
            "For each stop j multiply τ^α by (1/d)^β, then divide by the sum over all four "
            "stops.",
            pytrace=False,
        )


def test_part_a_pheromone(impl):
    ex = OPTIMIZE_EXAMPLES["pheromone_exercise"]()
    tau = copy.deepcopy(ex.tau)
    reference_update(tau, ex.tours, ex.lengths, ex.rho, ex.q)
    edges = [(a, b) for a in range(4) for b in range(a + 1, 4)]
    given = impl.PHEROMONE_AFTER
    if not isinstance(given, dict):
        pytest.fail("Part A: PHEROMONE_AFTER must be a dictionary", pytrace=False)
    missing = [f"({a}, {b})" for a, b in edges if given.get((a, b)) is None]
    if missing:
        pytest.fail(f"Part A: fill in PHEROMONE_AFTER for {', '.join(missing)}", pytrace=False)
    if not all(
        isinstance(given[e], numbers.Real) and not isinstance(given[e], bool) for e in edges
    ):
        pytest.fail("Part A: every value in PHEROMONE_AFTER must be a number", pytrace=False)
    wrong = sum(abs(given[(a, b)] - tau[a][b]) > PART_A_TOLERANCE for a, b in edges)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 6 values in PHEROMONE_AFTER are not right yet. First every "
            "edge loses the share ρ of its pheromone; then the ant adds q/L to each edge of its "
            "closed tour, which starts and ends at the dock (0).",
            pytrace=False,
        )


# --- Part B: transition probabilities and tours ------------------------------------------


def probability_cases():
    worked = OPTIMIZE_EXAMPLES["transition_worked"]()
    cases = [(worked.problem, worked.tau, worked.current, worked.unvisited, 1.0, 2.0)]
    problem = small_order()
    rng = random.Random(0)
    for _ in range(20):
        current = rng.randrange(problem.n + 1)
        others = [s for s in range(1, problem.n + 1) if s != current]
        unvisited = rng.sample(others, rng.randint(1, len(others)))
        alpha, beta = rng.choice([1.0, 2.0]), rng.choice([0.0, 2.0, 3.0])
        cases.append((problem, random_tau(problem.n + 1, rng), current, unvisited, alpha, beta))
    return cases


def test_transition_probabilities_examples(impl):
    for problem, tau, current, unvisited, alpha, beta in probability_cases():
        got = run(
            impl, "transition_probabilities", problem, tau, current, list(unvisited), alpha, beta
        )
        expected = reference_probabilities(problem, tau, current, unvisited, alpha, beta)
        if not isinstance(got, dict) or set(got) != set(expected):
            pytest.fail(
                f"transition_probabilities returned {got!r}: it must be a dictionary with one "
                f"probability per unvisited stop ({sorted(expected)})",
                pytrace=False,
            )
        for stop, value in expected.items():
            if not isinstance(got[stop], numbers.Real) or abs(got[stop] - value) > 1e-9:
                pytest.fail(
                    f"from stop {current} with α = {alpha}, β = {beta} the probability of stop "
                    f"{stop} is {got[stop]!r}, expected {value:.6f}. The weight of stop j is "
                    f"τ[{current}][j]^α · (1/d({current}, j))^β; the probability is the weight "
                    "divided by the sum of all weights.",
                    pytrace=False,
                )


def test_transition_probabilities_sum_to_one_over_the_unvisited_stops(impl):
    problem = small_order()
    tau = random_tau(problem.n + 1, random.Random(1))
    for unvisited in ([4], [2, 9], [1, 5, 6, 11, 12]):
        got = run(impl, "transition_probabilities", problem, tau, 3, list(unvisited), 1.0, 3.0)
        if not isinstance(got, dict) or set(got) != set(unvisited):
            pytest.fail(
                f"for the unvisited stops {unvisited} transition_probabilities returned {got!r}; "
                "it must give a probability to exactly these stops",
                pytrace=False,
            )
        if abs(sum(got.values()) - 1) > 1e-9:
            pytest.fail(f"the probabilities {got} sum to {sum(got.values())}, not 1", pytrace=False)


def test_construct_tour_is_a_permutation(impl):
    problem = small_order()
    tau = random_tau(problem.n + 1, random.Random(2))
    for seed in range(50):
        got = run(impl, "construct_tour", problem, tau, random.Random(seed), 1.0, 3.0)
        tour_of("construct_tour", got, problem.n)


def test_construct_tour_follows_the_probabilities(impl):
    problem = small_order()
    tau = skewed_tau(problem.n + 1)
    expected = reference_probabilities(problem, tau, 0, list(range(1, problem.n + 1)), 1.0, 3.0)
    counts = dict.fromkeys(expected, 0)
    for seed in range(SEEDS_FOR_FREQUENCIES):
        tour = tour_of(
            "construct_tour",
            run(impl, "construct_tour", problem, tau, random.Random(seed), 1.0, 3.0),
            problem.n,
        )
        counts[tour[0]] += 1
    worst = max(expected, key=lambda s: abs(counts[s] / SEEDS_FOR_FREQUENCIES - expected[s]))
    share = counts[worst] / SEEDS_FOR_FREQUENCIES
    if abs(share - expected[worst]) > FREQUENCY_TOLERANCE:
        pytest.fail(
            f"over {SEEDS_FOR_FREQUENCIES} seeds the first stop was {worst} in {share:.1%} of the "
            f"tours, but its probability is {expected[worst]:.1%}. Choose each next stop at "
            "random with the transition probabilities as weights, for example with "
            "rng.choices(stops, weights=...).",
            pytrace=False,
        )


def test_construct_tour_is_reproducible(impl):
    problem = small_order()
    tau = random_tau(problem.n + 1, random.Random(3))
    first = run(impl, "construct_tour", problem, tau, random.Random(7), 1.0, 3.0)
    again = run(impl, "construct_tour", problem, tau, random.Random(7), 1.0, 3.0)
    if list(first) != list(again):
        pytest.fail(
            "two ants with random.Random(7) built different tours: every random choice must "
            "use the rng that construct_tour is given",
            pytrace=False,
        )


def test_construct_tour_uses_only_the_given_rng(impl):
    problem = small_order()
    tau = random_tau(problem.n + 1, random.Random(3))
    first, second = results_under_global_seeds(
        lambda: list(run(impl, "construct_tour", problem, tau, random.Random(7), 1.0, 3.0))
    )
    if first != second:
        pytest.fail(
            "with the same rng construct_tour built different tours after random.seed changed: "
            "it uses the random module somewhere. Use rng.choices or rng.random.",
            pytrace=False,
        )


# --- Part B: pheromone -------------------------------------------------------------------


def update_cases():
    worked = OPTIMIZE_EXAMPLES["pheromone_worked"]()
    cases = [(worked.tau, worked.tours, worked.lengths, worked.rho, worked.q)]
    rng = random.Random(4)
    for _ in range(10):
        n = rng.randint(3, 7)
        tours = [rng.sample(range(1, n + 1), n) for _ in range(rng.randint(1, 4))]
        lengths = [rng.randint(10, 60) for _ in tours]
        cases.append((random_tau(n + 1, rng), tours, lengths, rng.choice([0.1, 0.5, 0.9]), 2.0))
    return cases


def test_update_pheromone_examples(impl):
    for tau, tours, lengths, rho, q in update_cases():
        expected = copy.deepcopy(tau)
        reference_update(expected, tours, lengths, rho, q)
        got = copy.deepcopy(tau)
        run(impl, "update_pheromone", got, tours, lengths, rho, q)
        for a in range(len(tau)):
            for b in range(len(tau)):
                if a != b and abs(got[a][b] - expected[a][b]) > 1e-9:
                    pytest.fail(
                        f"with ρ = {rho}, q = {q}, ants {tours} and lengths {lengths}, τ[{a}][{b}] "
                        f"went from {tau[a][b]} to {got[a][b]:.6g}; expected {expected[a][b]:.6g}. "
                        "First multiply every entry by (1 − ρ); then each ant adds q/L to τ[a][b] "
                        "and to τ[b][a] for every edge of its tour, from the dock and back to it.",
                        pytrace=False,
                    )


def test_update_pheromone_changes_tau_in_place(impl):
    ex = OPTIMIZE_EXAMPLES["pheromone_worked"]()
    before = copy.deepcopy(ex.tau)
    result = run(impl, "update_pheromone", ex.tau, ex.tours, ex.lengths, ex.rho, ex.q)
    if ex.tau == before:
        hint = " It returned a new table instead: write into tau itself." if result else ""
        pytest.fail(
            "update_pheromone left tau unchanged. It must update the table it is given, in "
            f"place, because the colony keeps using the same table.{hint}",
            pytrace=False,
        )


# --- Part B: the colony ------------------------------------------------------------------


def test_ant_colony_returns_a_tour_and_its_history(impl):
    problem = small_order()
    for seed in range(3):
        best, history = ants(impl, problem, 10, 30, seed)
        for k, (before, after) in enumerate(zip(history, history[1:]), start=1):
            if after > before:
                pytest.fail(
                    f"with seed {seed} history went from {before} to {after} after iteration "
                    f"{k}. history[k] is the best length found up to iteration k, so it never "
                    "grows: keep the best tour of all iterations, not only of the last one.",
                    pytrace=False,
                )
        if problem.tour_length(best) != history[-1]:
            pytest.fail(
                f"the returned tour has length {problem.tour_length(best)}, but history ends "
                f"with {history[-1]}: return the best tour found",
                pytrace=False,
            )


def test_ant_colony_measures_its_tours(impl):
    problem = small_order()
    result, trace = run_traced(impl, "ant_colony", problem, 10, 20, random.Random(0))
    measured = [event.data["length"] for event in trace.of_kind("evaluate")]
    if not measured:
        pytest.fail(
            "ant_colony measured no tours with problem.tour_length. Measure every ant's tour "
            "with it: the tests and the experiments count these measurements, and the notebook "
            "rebuilds the pheromone from them.",
            pytrace=False,
        )
    history = list(result[1]) if isinstance(result, tuple | list) and len(result) == 2 else []
    unknown = [h for h in history if h not in measured]
    if unknown:
        pytest.fail(
            f"history holds {unknown[0]}, a length no measured tour had. Record the lengths that "
            "problem.tour_length returned.",
            pytrace=False,
        )


def test_ant_colony_is_reproducible(impl):
    problem = small_order()
    first = ants(impl, problem, 10, 15, 3)
    again = ants(impl, problem, 10, 15, 3)
    if first != again:
        pytest.fail(
            "two colonies with random.Random(3) gave different results: every random choice "
            "must use the rng that ant_colony is given",
            pytrace=False,
        )


def test_ant_colony_uses_only_the_given_rng(impl):
    problem = small_order()
    first, second = results_under_global_seeds(lambda: ants(impl, problem, 10, 15, 3))
    if first != second:
        pytest.fail(
            "with the same rng ant_colony gave different results after random.seed changed: "
            "it uses the random module somewhere",
            pytrace=False,
        )


def test_ant_colony_finds_the_optimum_of_the_test_order(impl):
    problem = small_order()
    lengths = [ants(impl, problem, 20, 50, seed)[1][-1] for seed in range(10)]
    hits = lengths.count(SMALL_ORDER_OPTIMUM)
    if hits < 8:
        pytest.fail(
            f"ant_colony (20 ants, 50 iterations, the default parameters) found the shortest "
            f"tour ({SMALL_ORDER_OPTIMUM}) in {hits} of 10 seeds (lengths {sorted(lengths)}); the "
            "course's version finds it in all 10. Is the visibility 1/d rather than d? Is every "
            "row of tau its own list? [[tau0] * size] * size makes all rows one and the same.",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the colony yourself instead of importing the "
        "course's reference version"
    )
