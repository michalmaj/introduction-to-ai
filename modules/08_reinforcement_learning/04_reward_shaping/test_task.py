"""Self-check for lesson 8.4: Reward shaping and unintended behaviour.

Run from the repository root:

    uv run pytest modules/08_reinforcement_learning/04_reward_shaping

Part A answers are compared with the course's results: the numbers within ±0.002, the
letters exactly. Your reward is tested by behaviour, not by its numbers: the tests build
the hall with your reward, compute its best policy with the package's value iteration
(γ = 1, no slip, ties N, E, S, W) and drive that policy from every cell, on the lesson's
map and on maps the lesson does not show. Any reward that gives the right behaviour
passes. Potential shaping is compared with hand-computed values and checked to keep the
best policy: the shaped values equal V − Φ.
"""

import math
import random

import pytest

from introai.reinforcement.examples import designs_exercise, loop_exercise
from introai.reinforcement.hall import Hall, HallMap, load_hall
from introai.reinforcement.planning import NotConverged, value_iteration
from introai.reinforcement.rewards import (
    RewardedHall,
    Shaped,
    best_policy,
    ending,
    fastest_times,
    follow,
    manhattan_potential,
    route_time,
)
from introai.testing.ast_checks import find_imports, find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 5_000_000  # lines executed in task.py during one check

# A long corridor: the puddle is 2 moves from R, the dock 121.
CORRIDOR = "#" * 126 + "\n#W.R" + "." * 120 + "D#\n" + "#" * 126 + "\n"

# The route with the fewest moves crosses the slow zone; the fastest goes around it.
SLOW = """\
############
#R..~~~~..D#
#.########.#
#..........#
############
"""

# A corridor of slow zones: the fastest drive from R takes 73, with only 27 cells.
SLOW_CORRIDOR = "#" * 30 + "\n#W.R" + "~" * 24 + "D#\n" + "#" * 30 + "\n"

# Puddles in the middle of the hall, slow zones on both rows.
MIXED = """\
############
#R.....~~..#
#.WWWW.##..#
#......~~.D#
############
"""


def guarded(impl, name, thunk):
    """Run thunk() (which calls impl.<name>). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return thunk()
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except (IndexError, KeyError, TypeError, ValueError, AttributeError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}) on an ordinary case. The hall "
            "has hall.map.puddles and hall.map.slow (sets of cells), hall.dock (a cell) and "
            "hall.states (a list of cells); a cell is (row, col)."
        )
    except StepBudgetExceeded:
        failure = f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py)"
    pytest.fail(failure, pytrace=False)


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    loop, designs = loop_exercise(), designs_exercise()
    wrong = 0
    for name, expected in (("LOOP_NAIVE", loop.naive_total()),
                           ("LOOP_POTENTIAL", loop.potential_total())):  # fmt: skip
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int | float):
            pytest.fail(f"Part A: {name} is a number such as -1.234", pytrace=False)
        wrong += abs(value - expected) > 0.002
    names = {d.name for d in designs.designs}
    into = impl.INTO_PUDDLE
    if into is None:
        pytest.fail("Part A: fill in INTO_PUDDLE", pytrace=False)
    if into not in names:
        pytest.fail(
            f"Part A: INTO_PUDDLE is one letter of {', '.join(sorted(names))}", pytrace=False
        )
    wrong += into != next(d.name for d in designs.designs if designs.outcome(d.name) == "puddle")
    never = impl.NEVER_ARRIVES
    if never is None:
        pytest.fail("Part A: fill in NEVER_ARRIVES", pytrace=False)
    if not isinstance(never, tuple | list) or any(n not in names for n in never):
        pytest.fail(
            "Part A: NEVER_ARRIVES is a tuple of the letters of the designs, in quotes",
            pytrace=False,
        )
    expected = {d.name for d in designs.designs if designs.outcome(d.name) == "never"}
    wrong += set(never) != expected or len(never) != len(set(never))
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 4 answers are not right yet. The return of the loop is "
            "the reward of the first step plus γ times the reward of the second, the naive "
            "bonus or the shaping term included. For each design compare the returns of "
            "driving to the puddle and to the dock: the robot takes the better one, unless "
            "the values grow without limit, or a bump is worth as much as a move towards the "
            "dock, so that a tie (decided by N, E, S, W) lets it put off arriving forever.",
            pytrace=False,
        )


# --- Part B: reward -----------------------------------------------------------------------


def rewarded(impl, hall, where):
    """The hall with the student's reward, after a check that the reward gives numbers."""

    def check():
        for s in hall.states:
            if hall.is_terminal(s):
                continue
            for o in hall.outcomes(s, "N") + hall.outcomes(s, "E"):
                value = impl.reward(hall, s, o.next_state)
                if isinstance(value, bool) or not isinstance(value, int | float):
                    return f"reward(hall, {s}, {o.next_state}) returned {value!r}: return a number"
                if math.isnan(value):
                    return f"reward(hall, {s}, {o.next_state}) returned nan: return a number"
        return None

    problem = guarded(impl, "reward", check)
    if problem:
        pytest.fail(f"on {where}: {problem}", pytrace=False)
    return RewardedHall(hall, lambda s, t: impl.reward(hall, s, t))


def drive(impl, hall, where):
    """The route of the best policy for the student's reward from every non-terminal cell."""
    model = rewarded(impl, hall, where)

    def plan(cap):
        try:
            return best_policy(model, max_iterations=cap)
        except NotConverged as error:
            return error

    def rising(error):
        return any(error.values[s] > error.previous[s] for s in hall.states)

    cap = 20 * len(hall.states)
    policy = guarded(impl, "reward", lambda: plan(cap))
    if isinstance(policy, NotConverged) and not rising(policy):
        # The values are still falling: bumps much cheaper than moves settle slowly.
        cap = 20_000
        policy = guarded(impl, "reward", lambda: plan(cap))
    if isinstance(policy, NotConverged):
        if rising(policy):
            why = (
                "a loop pays. With γ = 1 a loop whose rewards add up to more than 0 can be "
                "driven forever, so the values grow without limit. Make every move and every "
                "bump cost something."
            )
        else:
            why = (
                "the values keep falling, slowly. This happens when a bump into a wall costs "
                "far less than a move: bumping looks cheap for a very long time. A bump takes "
                "as much time as a move."
            )
        pytest.fail(
            f"on {where} the values of your reward did not settle in {cap} sweeps of value "
            f"iteration: {why}",
            pytrace=False,
        )
    cells = [s for s in hall.states if not hall.is_terminal(s)]
    return {s: follow(model, policy, s, max_steps=len(hall.states) + 1) for s in cells}


def check_arrival(hall, routes, where):
    for cell, route in routes.items():
        end = ending(hall, route)
        if end == "puddle":
            pytest.fail(
                f"on {where} the best policy for your reward drives from {cell} into the "
                f"puddle at {route[-1]}: driving into a puddle must be worse than the longest "
                "drive to the dock, measured in time, on any hall, not only on the lesson's map",
                pytrace=False,
            )
        if end == "never":
            pytest.fail(
                f"on {where} the best policy for your reward never reaches the dock from "
                f"{cell}: nothing makes the robot hurry. With γ = 1, if moves and bumps cost "
                "nothing, staying in place is as good as arriving; every move and every bump "
                "must cost something.",
                pytrace=False,
            )


def check_times(hall, routes, where):
    fastest = fastest_times(hall)
    for cell, route in routes.items():
        took = route_time(hall, route)
        if took != fastest[cell]:
            pytest.fail(
                f"on {where} the best policy for your reward drives from {cell} to the dock "
                f"in {took} units of time; the fastest way takes {fastest[cell]}. Entering a "
                "slow zone takes 3 units of time and any other move or bump 1: the reward "
                "must make the faster route the better one.",
                pytrace=False,
            )


def test_reward_reaches_the_dock(impl):
    hall = load_hall("depot_puddles")
    routes = drive(impl, hall, "the map depot_puddles")
    check_arrival(hall, routes, "the map depot_puddles")


def test_reward_is_the_fastest(impl):
    hall = Hall(HallMap.from_text(SLOW))
    fewest_moves_time = 3 * 4 + 5  # straight through the slow zone: 4 slow cells, 5 others
    assert fastest_times(hall)[hall.start] < fewest_moves_time  # the map is what it claims
    for where, hall in (("the map depot_puddles", load_hall("depot_puddles")),
                        ("a hall with a slow zone across the short way", hall)):  # fmt: skip
        routes = drive(impl, hall, where)
        check_arrival(hall, routes, where)
        check_times(hall, routes, where)


def test_reward_works_on_other_maps(impl):
    for where, text in (("a long corridor with a puddle near R", CORRIDOR),
                        ("a corridor of slow zones with a puddle near R", SLOW_CORRIDOR),
                        ("a hall with puddles in the middle", MIXED)):  # fmt: skip
        hall = Hall(HallMap.from_text(text))
        routes = drive(impl, hall, where)
        check_arrival(hall, routes, where)
        check_times(hall, routes, where)


# --- Part B: potential_shaping --------------------------------------------------------------


def check_shaping(impl, potential, state, next_state, done, gamma, expected, why):
    got = guarded(
        impl,
        "potential_shaping",
        lambda: impl.potential_shaping(potential, state, next_state, done, gamma),
    )
    if isinstance(got, bool) or not isinstance(got, int | float):
        pytest.fail(f"potential_shaping returned {got!r}: return a number", pytrace=False)
    if abs(got - expected) > 1e-9:
        pytest.fail(
            f"potential_shaping(Φ, {state!r}, {next_state!r}, done={done}, gamma={gamma}) "
            f"returned {round(got, 9)!r}, expected {round(expected, 9)!r}: {why}",
            pytrace=False,
        )


def test_potential_shaping_examples(impl):
    phi = {"a": -6.0, "b": -2.5, "c": 4.0, "end": 7.0}.__getitem__
    check_shaping(
        impl, phi, "a", "b", False, 1.0, 3.5,
        "F = γ · Φ(next_state) − Φ(state) = 1 · (−2.5) − (−6)",
    )  # fmt: skip
    check_shaping(
        impl, phi, "a", "b", False, 0.9, 0.9 * -2.5 + 6.0,
        "γ multiplies Φ(next_state) only: F = 0.9 · (−2.5) − (−6)",
    )  # fmt: skip
    check_shaping(
        impl, phi, "c", "a", False, 0.5, 0.5 * -6.0 - 4.0,
        "use the potential you are given, whatever its values",
    )  # fmt: skip
    check_shaping(
        impl, phi, "b", "b", False, 0.9, 0.9 * -2.5 + 2.5,
        "a bump into a wall: next_state is state, and with γ < 1 F is not 0",
    )  # fmt: skip
    check_shaping(
        impl, phi, "c", "end", True, 0.9, -4.0,
        "when the episode ends Φ(next_state) counts as 0, whatever the potential says "
        "there: F = −Φ(state)",
    )  # fmt: skip


def shaped_values(impl, hall, potential, gamma, where):
    shaped = Shaped(hall, lambda s, t, d: impl.potential_shaping(potential, s, t, d, gamma))

    def plan():
        try:
            return value_iteration(shaped, gamma=gamma, max_iterations=10_000)[0]
        except NotConverged:
            return None

    values = guarded(impl, "potential_shaping", plan)
    if values is None:
        pytest.fail(
            f"in {where}, with your shaping the values did not settle in 10,000 sweeps: "
            "the shaping makes a loop pay without limit. With γ = 1, γ · Φ(next_state) − "
            "Φ(state) adds exactly 0 over every loop.",
            pytrace=False,
        )
    return values


def test_potential_shaping_keeps_the_best_policy(impl):
    test_potential_shaping_examples(impl)
    rng = random.Random(4)
    strip = load_hall("strip", slip=0.1)
    bumpy = {s: rng.uniform(-20.0, 5.0) for s in strip.states}
    cases = [
        ("the strip hall, slip 0.1, γ = 0.99, Φ = −distance", strip,
         manhattan_potential(strip), 0.99),
        ("the strip hall, slip 0.1, γ = 0.99, Φ with random values", strip, bumpy.__getitem__,
         0.99),
        ("the depot hall, γ = 1, Φ = −distance", load_hall("depot"),
         manhattan_potential(load_hall("depot")), 1.0),
    ]  # fmt: skip
    for where, hall, potential, gamma in cases:
        plain, _ = value_iteration(hall, gamma=gamma)
        shaped = shaped_values(impl, hall, potential, gamma, where)
        for s in hall.states:
            if hall.is_terminal(s):
                continue
            if abs(shaped[s] - (plain[s] - potential(s))) > 1e-6:
                pytest.fail(
                    f"in {where}, with your shaping the best value of {s} is "
                    f"{shaped[s]:.4f}, but it should be V − Φ = {plain[s] - potential(s):.4f}: "
                    "potential-based shaping changes every value by −Φ(s) and keeps the best "
                    "policy. Check γ and the end of an episode.",
                    pytrace=False,
                )


def test_task_does_not_import_the_course_solution(impl_path):
    found = find_reference_imports(impl_path) + find_imports(
        impl_path, ["introai.reinforcement.rewards", "introai.reinforcement.planning"]
    )
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's versions"
    )
