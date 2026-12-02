"""Self-check for lesson 4.4: particle swarm optimization.

Run from the repository root:

    uv run pytest modules/04_nature_inspired/04_particle_swarm

A particle's step gets its random numbers as arguments, so it is checked exactly.
The whole swarm is random, so it is checked with fixed seeds: the same seed must
give the same result, no particle may leave the bounds, the best cost may never get
worse, and the swarm must solve Rastrigin's function in two dimensions and place the
charging stations well in most seeds.
"""

import numbers
import random

import pytest

from introai.optimize.continuous import STATIONS_BEST, rastrigin_problem, stations_problem
from introai.optimize.examples import OPTIMIZE_EXAMPLES
from introai.optimize.reference import move as reference_move
from introai.optimize.reference import update_velocity as reference_update
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget
from introai.testing.optimize import results_under_global_seeds
from introai.trace import TraceLimitExceeded, record

LIMIT = 100_000  # positions measured with problem.cost during one call
STEP_BUDGET = 10_000_000  # lines executed in task.py during one call
PART_A_TOLERANCE = 0.005
GOOD_LAYOUT = 2.46  # the best layout (2.38) or the second one (2.453): no cluster left alone


def run(impl, name, *args):
    """Call impl.<name>(*args); return (result, trace). Crashes and endless loops become hints."""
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
            f"{name} measured more than {LIMIT:,} positions — does the loop run only "
            "`iterations` times, measuring each particle once per iteration?"
        )
    except RecursionError:
        failure = f"{name} recursed too deeply — does it stop?"
    except StepBudgetExceeded:
        failure = f"{name} ran for too long — is there a loop that never ends?"
    except ValueError as error:
        failure = (
            f"{name} raised ValueError: {error}. A position is a list with one number per "
            "dimension of the problem."
        )
    pytest.fail(failure, pytrace=False)


def vector(name, got, length):
    """``got`` as a list of floats, or a failure with a hint."""
    if not isinstance(got, list | tuple) or len(got) != length:
        pytest.fail(
            f"{name} returned {got!r}: it must return a list of {length} numbers", pytrace=False
        )
    if not all(isinstance(v, numbers.Real) and not isinstance(v, bool) for v in got):
        pytest.fail(f"{name} returned {got!r}: every element must be a number", pytrace=False)
    return [float(v) for v in got]


def swarm(impl, problem, particles, iterations, seed):
    result, trace = run(impl, "pso", problem, particles, iterations, random.Random(seed))
    if not (isinstance(result, tuple | list) and len(result) == 2):
        pytest.fail("pso must return a pair (best position, history)", pytrace=False)
    best, history = result
    best = vector("pso (the best position)", best, problem.dim)
    if not isinstance(history, list | tuple) or len(history) != iterations + 1:
        pytest.fail(
            f"history must have one value for the initial swarm and one per iteration, "
            f"{iterations + 1} in all; got "
            f"{len(history) if isinstance(history, list | tuple) else history!r}",
            pytrace=False,
        )
    measured = [(e.data["x"], e.data["value"]) for e in trace.of_kind("evaluate")]
    if not measured:
        pytest.fail(
            "pso measured no positions with problem.cost. Measure every position with it: the "
            "tests (and the experiments) count these measurements.",
            pytrace=False,
        )
    return best, [float(h) for h in history], measured


# --- Part A: one step by hand ------------------------------------------------------------


def exercise_step():
    ex = OPTIMIZE_EXAMPLES["pso_exercise"]()
    v = reference_update(ex.v, ex.x, ex.p, ex.g, ex.r1, ex.r2, ex.w, ex.c1, ex.c2)
    return v, reference_move(ex.x, v, ex.bounds)


@pytest.mark.parametrize("which", ["VELOCITY_AFTER", "POSITION_AFTER"])
def test_part_a_step(impl, which):
    # pytrace=False: no traceback, so pytest cannot print `expected`. Never reveal it.
    velocity, position = exercise_step()
    expected = velocity if which == "VELOCITY_AFTER" else position
    given = getattr(impl, which)
    if not isinstance(given, list | tuple) or len(given) != 2:
        pytest.fail(f"Part A: {which} must be a list of two numbers", pytrace=False)
    if any(g is None for g in given):
        pytest.fail(f"Part A: fill in both numbers of {which}", pytrace=False)
    if not all(isinstance(g, numbers.Real) and not isinstance(g, bool) for g in given):
        pytest.fail(f"Part A: {which} must hold numbers", pytrace=False)
    wrong = sum(abs(g - e) > PART_A_TOLERANCE for g, e in zip(given, expected))
    if wrong:
        hint = (
            "Add the three parts: w·v, c1·r1·(p − x) and c2·r2·(g − x), in each dimension."
            if which == "VELOCITY_AFTER"
            else "Add the new velocity to the position, then keep it inside the bounds."
        )
        pytest.fail(f"Part A: {wrong} of the 2 numbers in {which} are not right yet. {hint}",
                    pytrace=False)  # fmt: skip


# --- Part B: a particle's step -----------------------------------------------------------


def velocity_cases():
    worked = OPTIMIZE_EXAMPLES["pso_worked"]()
    cases = [(worked.v, worked.x, worked.p, worked.g, worked.r1, worked.r2, worked.w, worked.c1,
              worked.c2)]  # fmt: skip
    rng = random.Random(0)
    for dim, w in ((1, 0.7), (4, 0.0), (3, 0.9), (2, 0.5)):
        vectors = [[round(rng.uniform(-5, 5), 2) for _ in range(dim)] for _ in range(4)]
        draws = [[round(rng.random(), 2) for _ in range(dim)] for _ in range(2)]
        cases.append((*vectors, *draws, w, 1.2, 2.1))
    return cases


def test_update_velocity_examples(impl):
    for v, x, p, g, r1, r2, w, c1, c2 in velocity_cases():
        args = (list(v), list(x), list(p), list(g), list(r1), list(r2), w, c1, c2)
        got = vector("update_velocity", run(impl, "update_velocity", *args)[0], len(v))
        expected = reference_update(v, x, p, g, r1, r2, w, c1, c2)
        if any(abs(a - b) > 1e-9 for a, b in zip(got, expected)):
            pytest.fail(
                f"update_velocity(v={v}, x={x}, p={p}, g={g}, r1={r1}, r2={r2}, w={w}, c1={c1}, "
                f"c2={c2}) returned {got}, expected {[round(e, 6) for e in expected]}. In each "
                "dimension: w·v + c1·r1·(p − x) + c2·r2·(g − x); p is the particle's own best, "
                "g the swarm's best.",
                pytrace=False,
            )


def test_update_velocity_does_not_change_its_inputs(impl):
    v, x, p, g, r1, r2, w, c1, c2 = velocity_cases()[0]
    lists = [list(v), list(x), list(p), list(g), list(r1), list(r2)]
    copies = [list(item) for item in lists]
    run(impl, "update_velocity", *lists, w, c1, c2)
    if lists != copies:
        pytest.fail(
            "update_velocity changed one of its arguments; build and return a new list",
            pytrace=False,
        )


@pytest.mark.parametrize(
    "x, v, bounds, expected",
    [
        ([1.0, 5.0], [2.0, -1.0], [(0, 20), (0, 12)], [3.0, 4.0]),
        ([1.0, 5.0], [-3.0, 10.0], [(0, 4), (0, 12)], [0.0, 12.0]),
        ([2.0, 0.5], [-1.0, -1.5], [(0, 20), (0, 12)], [1.0, 0.0]),
    ],
)
def test_move_clips_to_the_bounds(impl, x, v, bounds, expected):
    original = list(x)
    got = vector("move", run(impl, "move", x, list(v), bounds)[0], len(x))
    if any(abs(a - b) > 1e-9 for a, b in zip(got, expected)):
        pytest.fail(
            f"move({original}, {v}, {bounds}) returned {got}, expected {expected}: add the "
            "velocity, then keep each coordinate between its low and high bound",
            pytrace=False,
        )
    if x != original:
        pytest.fail("move changed the position it was given; return a new list", pytrace=False)


# --- Part B: the swarm -------------------------------------------------------------------


def test_positions_stay_in_bounds(impl):
    problem = stations_problem()
    _, _, measured = swarm(impl, problem, 10, 30, 0)
    for x, _ in measured:
        for value, (low, high) in zip(x, problem.bounds):
            if not low <= value <= high:
                pytest.fail(
                    f"pso measured the position {list(x)}, outside the bounds {problem.bounds}. "
                    "Clip every new position to the bounds before measuring it.",
                    pytrace=False,
                )


def test_history_never_grows_and_ends_at_the_best(impl):
    problem = stations_problem()
    for seed in range(3):
        best, history, _ = swarm(impl, problem, 10, 30, seed)
        for k, (before, after) in enumerate(zip(history, history[1:]), start=1):
            if after > before + 1e-12:
                pytest.fail(
                    f"with seed {seed} the swarm's best cost went from {before:.4f} to "
                    f"{after:.4f} in iteration {k}. The swarm's best is the best position any "
                    "particle has ever had, not the best of the current positions.",
                    pytrace=False,
                )
        if abs(problem.cost(best) - history[-1]) > 1e-9:
            pytest.fail(
                f"the returned position costs {problem.cost(best):.4f}, but history ends with "
                f"{history[-1]:.4f}: return the swarm's best position",
                pytrace=False,
            )


def test_history_matches_the_measured_costs(impl):
    problem = stations_problem()
    _, history, measured = swarm(impl, problem, 10, 30, 1)
    values = [value for _, value in measured]
    if abs(history[0] - min(values[:10])) > 1e-12:
        pytest.fail(
            "history[0] must be the best cost of the initial swarm: measure all 10 starting "
            "positions first, then record the best of them",
            pytrace=False,
        )
    unknown = [h for h in history if all(abs(h - v) > 1e-12 for v in values)]
    if unknown:
        pytest.fail(
            f"history holds {unknown[0]:.4f}, a cost no measured position had. Record the costs "
            "that problem.cost returned.",
            pytrace=False,
        )


def test_pso_measures_each_move_once(impl):
    problem = stations_problem()
    _, _, measured = swarm(impl, problem, 10, 30, 2)
    if len(measured) != 10 * 31:
        pytest.fail(
            f"10 particles over 30 iterations measured {len(measured)} positions; the start and "
            "one measurement per move make 10 · 31 = 310. Measure each new position once and "
            "keep the costs of the particles' bests and of the swarm's best in variables: the "
            "measurements are the budget the experiments compare.",
            pytrace=False,
        )


class CountingRandom(random.Random):
    """A Random that counts calls of random() (uniform calls it too)."""

    def __init__(self, seed):
        super().__init__(seed)
        self.calls = 0

    def random(self):
        self.calls += 1
        return super().random()


def test_pso_draws_r1_and_r2_per_dimension(impl):
    problem = stations_problem()
    rng = CountingRandom(4)
    result, _ = run(impl, "pso", problem, 10, 5, rng)
    needed = 2 * problem.dim * 10 * 5
    if rng.calls < needed:
        pytest.fail(
            f"in 5 iterations of 10 particles in {problem.dim} dimensions pso drew {rng.calls} "
            f"random numbers; r1 and r2 need one rng.random() per dimension each, {needed} in all. "
            "One number for all dimensions moves a particle only along the line towards p or g.",
            pytrace=False,
        )


def test_pso_is_reproducible(impl):
    problem = stations_problem()
    first = swarm(impl, problem, 10, 20, 3)[:2]
    again = swarm(impl, problem, 10, 20, 3)[:2]
    if first != again:
        pytest.fail(
            "two runs with random.Random(3) gave different results: every random choice must "
            "use the rng that pso is given",
            pytrace=False,
        )


def test_pso_uses_only_the_given_rng(impl):
    problem = stations_problem()
    first, second = results_under_global_seeds(lambda: swarm(impl, problem, 10, 20, 3)[:2])
    if first != second:
        pytest.fail(
            "with the same rng pso gave different results after random.seed changed: it uses "
            "the random module somewhere. Use rng.uniform and rng.random.",
            pytrace=False,
        )


def test_pso_solves_rastrigin_in_two_dimensions(impl):
    problem = rastrigin_problem(2)
    results = [swarm(impl, problem, 30, 200, seed)[1][-1] for seed in range(10)]
    solved = sum(value <= 0.01 for value in results)
    if solved < 8:
        pytest.fail(
            f"pso (30 particles, 200 iterations) brought Rastrigin's function below 0.01 in "
            f"{solved} of 10 seeds (best costs {sorted(round(v, 3) for v in results)}); the "
            "course's version does in all 10. Do the particles remember their own best "
            "positions, and does the velocity keep the factor w?",
            pytrace=False,
        )


def test_pso_places_the_stations(impl):
    problem = stations_problem()
    results = [swarm(impl, problem, 30, 200, seed)[1][-1] for seed in range(10)]
    good = sum(value <= GOOD_LAYOUT for value in results)
    if good < 8:
        pytest.fail(
            f"pso placed the three stations with a mean distance of at most {GOOD_LAYOUT:.2f} "
            f"in {good} of 10 seeds (best costs {sorted(round(v, 3) for v in results)}); the "
            f"course's version does in all 10 (and reaches the best known, {STATIONS_BEST}, in "
            "9). Do the particles remember their own best positions?",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the swarm yourself instead of importing the "
        "course's reference version"
    )
