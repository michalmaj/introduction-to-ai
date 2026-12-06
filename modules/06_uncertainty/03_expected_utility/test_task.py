"""Self-check for lesson 6.3: decisions under uncertainty.

Run from the repository root:

    uv run pytest modules/06_uncertainty/03_expected_utility

Part A answers are compared with the course's numbers, within ±0.002. Part B is
compared with the course's reference on hand-made decisions, and the repair decision
is checked end to end: the fault distribution of the diagnostics network, your
utilities and your choice of action.
"""

import pytest

from introai.probability.decision import (
    DOWNTIME,
    FAULTS,
    REPAIRS,
    Repair,
    fault_distribution,
    repair_table,
)
from introai.probability.examples import PROBABILITY_EXAMPLES
from introai.probability.network import robot_diagnostics
from introai.probability.reference import best_action as course_best
from introai.probability.reference import expected_utility as course_eu
from introai.probability.reference import repair_utility as course_repair_utility
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 200_000  # lines executed in task.py during one call
TOLERANCE = 1e-9

ROUTES = {"open": 0.7, "blocked": 0.3}
FAULT_STATES = [
    frozenset(),
    frozenset({"battery_worn"}),
    frozenset({"charger_fault"}),
    frozenset({"battery_worn", "charger_fault"}),
    frozenset({"battery_worn", "charger_fault", "motor_overload"}),
]


def run(impl, name, *args):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except KeyError as error:
        failure = (
            f"{name} looked up the state {error}, which is not there. Go over the states of "
            "the distribution and look each one up in the utility table."
        )
    except RecursionError:
        failure = f"{name} recursed too deeply. Does every recursive call get a smaller problem?"
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). Is "
            "there a loop that never ends, or a loop over far more cases than it needs?"
        )
    pytest.fail(failure, pytrace=False)


def a_number(got, call):
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the result?", pytrace=False)
    if isinstance(got, bool) or not isinstance(got, int | float):
        pytest.fail(f"{call} returned {got!r}: it must return a number", pytrace=False)
    return got


# --- Part A -----------------------------------------------------------------------------


def number(impl, name, low=None, high=None):
    value = getattr(impl, name)
    if value is None:
        pytest.fail(f"Part A: fill in {name}", pytrace=False)
    if isinstance(value, bool) or not isinstance(value, int | float):
        pytest.fail(f"Part A: {name} is a number", pytrace=False)
    if (low is not None and value < low) or (high is not None and value > high):
        pytest.fail(f"Part A: {name} must lie between {low} and {high}", pytrace=False)
    return value


def test_part_a_shortcut(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    ex = PROBABILITY_EXAMPLES["shortcut_exercise"]()
    for name in ("EU_SAFE", "EU_SHORTCUT"):
        if number(impl, name) > 0:
            pytest.fail(
                f"Part A: {name} is an expected utility, and the utilities are minus minutes, "
                "so it is negative",
                pytrace=False,
            )
    if impl.BEST is None:
        pytest.fail("Part A: fill in BEST", pytrace=False)
    if impl.BEST not in ex.utilities:
        pytest.fail(f"Part A: BEST is one of {sorted(ex.utilities)}", pytrace=False)
    given_even = number(impl, "BREAK_EVEN", 0, 1)
    safe = ex.utilities["safe"]["open"]
    fast, slow = ex.utilities["shortcut"]["open"], ex.utilities["shortcut"]["blocked"]
    expected = {
        "EU_SAFE": course_eu(ex.distribution, ex.utilities["safe"]),
        "EU_SHORTCUT": course_eu(ex.distribution, ex.utilities["shortcut"]),
        "BREAK_EVEN": (fast - safe) / (fast - slow),
    }
    given = {"EU_SAFE": impl.EU_SAFE, "EU_SHORTCUT": impl.EU_SHORTCUT, "BREAK_EVEN": given_even}
    wrong = sum(abs(given[n] - expected[n]) > 0.002 for n in expected)
    wrong += impl.BEST != course_best(ex.distribution, ex.utilities)[0]
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 4 answers are not right yet. Weight each route's time by "
            "the probability of each state; at the break-even probability both routes have "
            "the same expected utility.",
            pytrace=False,
        )


# --- Part B: expected_utility ------------------------------------------------------------


def check_eu(impl, distribution, utility, what):
    call = f"expected_utility({distribution!r}, {utility!r})"
    got = a_number(run(impl, "expected_utility", dict(distribution), dict(utility)), call)
    expected = course_eu(distribution, utility)
    if abs(got - expected) > TOLERANCE:
        average = sum(utility[s] for s in distribution) / len(distribution)
        if abs(got - average) <= TOLERANCE:
            why = "This is the plain average of the utilities: weight each by its probability."
        else:
            why = "Sum P(state) * utility[state] over the states of the distribution."
        pytest.fail(f"{call} ({what}) returned {got}, expected {expected}. {why}",
                    pytrace=False)  # fmt: skip


def test_expected_utility_examples(impl):
    check_eu(impl, ROUTES, {"open": -5, "blocked": -20}, "two states")
    check_eu(impl, {"a": 0.5, "b": 0.25, "c": 0.25}, {"a": 4, "b": -8, "c": 0}, "three states")
    check_eu(impl, {"open": 1.0, "blocked": 0.0}, {"open": -9, "blocked": -40},
             "a state with probability 1")  # fmt: skip
    check_eu(impl, ROUTES, {"open": -5, "blocked": -20, "flooded": -100},
             "the table lists a state the distribution does not have")  # fmt: skip
    worn = frozenset({"battery_worn"})
    check_eu(impl, {frozenset(): 0.6, worn: 0.4}, {frozenset(): 0, worn: -200},
             "states that are sets")  # fmt: skip


# --- Part B: best_action -----------------------------------------------------------------

EU_PROBES = [
    ({"a": 0.9, "b": 0.1}, {"a": 1, "b": 10}),
    ({"open": 0.5, "blocked": 0.5}, {"open": -4, "blocked": -6, "x": 3}),
]


def eu_first(impl, user):
    """Point at expected_utility when it is wrong, instead of blaming user."""
    for distribution, utility in EU_PROBES:
        call = f"expected_utility({distribution!r}, {utility!r})"
        got = a_number(run(impl, "expected_utility", dict(distribution), dict(utility)), call)
        if abs(got - course_eu(distribution, utility)) > TOLERANCE:
            pytest.fail(
                f"{user} uses expected utilities, and your {call} is wrong. Fix "
                "expected_utility first (test_expected_utility_examples).",
                pytrace=False,
            )


def choice(impl, distribution, utilities):
    call = f"best_action({distribution!r}, …)"
    got = run(impl, "best_action", dict(distribution), dict(utilities))
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the result?", pytrace=False)
    if not isinstance(got, tuple | list) or len(got) != 2:
        pytest.fail(f"{call} returned {got!r}: it must return a tuple (action, expected utility)",
                    pytrace=False)  # fmt: skip
    action, value = got
    if action not in utilities:
        pytest.fail(f"{call} returned the action {action!r}, which is not one of "
                    f"{list(utilities)}", pytrace=False)  # fmt: skip
    a_number(value, call)
    return action, value


def check_best(impl, distribution, utilities, what):
    action, value = choice(impl, distribution, utilities)
    expected, expected_value = course_best(distribution, utilities)
    if action == expected and abs(value - expected_value) <= TOLERANCE:
        return
    likeliest = max(distribution, key=distribution.get)
    best_there = max(utilities, key=lambda a: utilities[a][likeliest])
    if action != expected and action == best_there:
        why = (
            f"{action!r} is the best action for the most likely state {likeliest!r}, but the "
            "other states count too: choose the action with the highest expected utility."
        )
    elif action != expected:
        why = "Choose the action with the highest expected utility."
    else:
        why = "Return the chosen action's expected utility as the second element."
    pytest.fail(
        f"best_action ({what}) returned ({action!r}, {value}), expected ({expected!r}, "
        f"{expected_value}). {why}",
        pytrace=False,
    )


def test_best_action_examples(impl):
    eu_first(impl, "best_action")
    check_best(impl, ROUTES, {"safe": {"open": -9, "blocked": -9},
                              "shortcut": {"open": -5, "blocked": -20}},
               "the shortcut is blocked too often")  # fmt: skip
    check_best(impl, {"open": 0.9, "blocked": 0.1}, {"safe": {"open": -9, "blocked": -9},
                                                    "shortcut": {"open": -5, "blocked": -20}},
               "the shortcut is rarely blocked")  # fmt: skip
    risky = {"dry": 0.8, "wet": 0.2}
    check_best(impl, risky, {"enter": {"dry": 1, "wet": -20}, "stay": {"dry": 0, "wet": 0}},
               "the best action for the most likely state is worse")  # fmt: skip
    check_best(impl, {"x": 0.2, "y": 0.5, "z": 0.3},
               {"a": {"x": 5, "y": 1, "z": 0}, "b": {"x": 0, "y": 2, "z": 1},
                "c": {"x": 9, "y": 0, "z": 0}}, "three actions and three states")  # fmt: skip
    check_best(impl, ROUTES, {"only": {"open": -1, "blocked": -3}}, "a single action")


def test_best_action_breaks_ties_by_order(impl):
    eu_first(impl, "best_action")
    even = {"open": 0.5, "blocked": 0.5}
    for first, second in (("left", "right"), ("right", "left")):
        utilities = {first: {"open": 2, "blocked": 0}, second: {"open": 0, "blocked": 2}}
        action, _ = choice(impl, even, utilities)
        if action != first:
            pytest.fail(
                f"best_action returned {action!r} for two equally good actions listed as "
                f"{list(utilities)}. On a tie, return the action that comes first.",
                pytrace=False,
            )


# --- Part B: repair_utility --------------------------------------------------------------


def check_repair(impl, repair, faults, downtime, what):
    call = f"repair_utility({repair}, {set(faults) or '{}'}, {downtime})"
    got = a_number(run(impl, "repair_utility", repair, faults, downtime), call)
    expected = course_repair_utility(repair, faults, downtime)
    if abs(got - expected) > TOLERANCE:
        left = faults - repair.fixes
        if left and abs(got + repair.cost) <= TOLERANCE:
            why = f"{sorted(left)} remain after the repair, so the robot also loses the downtime."
        elif len(left) > 1 and abs(got - expected) > downtime / 2:
            why = "The downtime is lost once, however many faults remain."
        elif not left and faults:
            why = "The repair fixes every fault the robot has, so there is no downtime."
        else:
            why = "Minus the cost, and minus the downtime once if any fault remains."
        pytest.fail(f"{call} ({what}) returned {got}, expected {expected}. {why}",
                    pytrace=False)  # fmt: skip


def test_repair_utility_examples(impl):
    battery = REPAIRS["replace_battery"]
    check_repair(impl, battery, frozenset(), 200, "a healthy robot")
    check_repair(impl, battery, frozenset({"battery_worn"}), 200, "the repair fixes the fault")
    check_repair(impl, battery, frozenset({"charger_fault"}), 200, "a fault remains")
    check_repair(impl, battery, frozenset({"charger_fault", "motor_overload"}), 200,
                 "two faults remain")  # fmt: skip
    check_repair(impl, battery, frozenset({"battery_worn", "charger_fault"}), 100,
                 "one fixed, one remains")  # fmt: skip
    check_repair(impl, REPAIRS["full_service"], frozenset(FAULTS), 200, "a full service")
    check_repair(impl, REPAIRS["wait"], frozenset({"motor_overload"}), 50, "waiting")
    check_repair(impl, Repair(12, frozenset({"a", "b"})), frozenset({"a", "b"}), 7,
                 "a repair that fixes two faults")  # fmt: skip


# --- the repair decision -----------------------------------------------------------------

SYMPTOMS = [
    {"battery_light_red": True},
    {"battery_light_red": True, "charging_slow": True},
    {"robot_slow": True},
    {"robot_slow": True, "motor_hot": True},
    {"battery_light_red": True, "charging_slow": True, "robot_slow": True, "motor_hot": True},
]


def repair_utility_first(impl):
    for state in FAULT_STATES:
        for repair in REPAIRS.values():
            call = f"repair_utility({repair}, {set(state) or '{}'}, {DOWNTIME})"
            got = a_number(run(impl, "repair_utility", repair, state, DOWNTIME), call)
            if abs(got - course_repair_utility(repair, state, DOWNTIME)) > TOLERANCE:
                pytest.fail(
                    f"the repair decision uses your repair_utility, and {call} is wrong. Fix "
                    "repair_utility first (test_repair_utility_examples).",
                    pytrace=False,
                )


BEST_PROBES = [
    ({"open": 0.7, "blocked": 0.3}, {"safe": {"open": -9, "blocked": -9},
                                     "shortcut": {"open": -5, "blocked": -20}}),
    ({"dry": 0.8, "wet": 0.2}, {"stay": {"dry": 0, "wet": 0}, "enter": {"dry": 1, "wet": -20}}),
]  # fmt: skip


def best_action_first(impl):
    for distribution, utilities in BEST_PROBES:
        action, _ = choice(impl, distribution, utilities)
        if action != course_best(distribution, utilities)[0]:
            pytest.fail(
                "the repair decision uses your best_action, and it chooses the wrong action on "
                "a small example. Fix best_action first (test_best_action_examples).",
                pytrace=False,
            )


def test_repair_decisions(impl):
    eu_first(impl, "the repair decision")
    best_action_first(impl)
    repair_utility_first(impl)
    network = robot_diagnostics()
    for evidence in SYMPTOMS:
        dist = fault_distribution(network, FAULTS, evidence)
        utilities = {
            action: {s: run(impl, "repair_utility", r, s, DOWNTIME) for s in dist}
            for action, r in REPAIRS.items()
        }
        expected = course_best(dist, repair_table(REPAIRS, dist, DOWNTIME))
        action, value = choice(impl, dist, utilities)
        if action != expected[0] or abs(value - expected[1]) > 1e-6:
            pytest.fail(
                f"for a robot with {sorted(evidence)} your functions choose {action!r} with "
                f"EU {value:.2f}; the course chooses {expected[0]!r} with EU {expected[1]:.2f}",
                pytrace=False,
            )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
