"""Self-check for lesson 6.5: the value of information.

Run from the repository root:

    uv run pytest modules/06_uncertainty/05_value_of_information

Part A answers are compared with the course's numbers, within ±0.002. Part B is
compared with the course's reference on hand-made two-state decisions and on the robot
diagnostics network with the repairs of lesson 6.3, and checked for properties every
correct implementation has: a VPI is never negative, it weighs each value by its
probability given the evidence, best_test subtracts costs and keeps the first of equal
tests, and the evidence is not changed.
"""

import copy
import random

import pytest

from introai.probability.decision import TESTS, repair_decider, two_state_problem
from introai.probability.examples import PROBABILITY_EXAMPLES, DecisionExample
from introai.probability.network import robot_diagnostics
from introai.probability.reference import best_action, enumeration_ask, prior_sample
from introai.probability.reference import best_test as course_best_test
from introai.probability.reference import value_of_information as course_vpi
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 200_000  # lines executed in task.py during one call
TOLERANCE = 1e-9
NET = robot_diagnostics()
DECIDE = repair_decider(NET)
LIGHT = {"battery_light_red": True}
CHARGING = {"battery_light_red": True, "charging_slow": True}
FOUR = {"battery_light_red": True, "charging_slow": True, "robot_slow": True, "motor_hot": True}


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
            f"{name} looked up the key {error}, which is not there. ask returns "
            "{True: p, False: 1 - p}; tests map a name to (variable, cost)."
        )
    except (TypeError, ValueError) as error:
        if "is also in the evidence" in str(error):
            failure = (
                f"{name} asked ask about a variable that is already known ({error}). Skip "
                "the tests whose variable is in the evidence: their result is known, so they "
                "are worth nothing."
            )
        else:
            failure = (
                f"{name} stopped with {type(error).__name__}: {error}. Check how you call ask "
                "and decide: ask(network, variable, evidence) gives {True: p, False: 1 - p}, "
                "and decide(evidence) gives (action, expected utility)."
            )
    except RecursionError:
        failure = f"{name} recursed too deeply. A loop is all it needs."
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). Is "
            "there a loop that never ends, or a loop over far more cases than it needs?"
        )
    pytest.fail(failure, pytrace=False)


def number(got, call):
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the value?", pytrace=False)
    if isinstance(got, bool) or not isinstance(got, int | float):
        pytest.fail(f"{call} returned {got!r}: it must return a number", pytrace=False)
    return got


def shown(value, other):
    """A number with 4 decimal places, or in full when that would hide a difference."""
    return value if round(value, 4) == round(other, 4) else round(value, 4)


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    ex = PROBABILITY_EXAMPLES["vpi_exercise"]()
    best, without = best_action(ex.distribution, ex.utilities)
    with_info = sum(p * max(table[s] for table in ex.utilities.values())
                    for s, p in ex.distribution.items())  # fmt: skip
    numbers = {"EU_WITHOUT": without, "EU_WITH": with_info, "VPI": with_info - without}
    wrong = 0
    for name, expected in numbers.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int | float):
            pytest.fail(f"Part A: {name} is a number such as -7.5", pytrace=False)
        wrong += abs(value - expected) > 0.002
    if impl.BEST_WITHOUT is None:
        pytest.fail("Part A: fill in BEST_WITHOUT", pytrace=False)
    if impl.BEST_WITHOUT not in ex.utilities:
        pytest.fail('Part A: BEST_WITHOUT is "ramp" or "lift"', pytrace=False)
    wrong += impl.BEST_WITHOUT != best
    if impl.CHECK_WORTH_6_MIN is None:
        pytest.fail("Part A: fill in CHECK_WORTH_6_MIN", pytrace=False)
    if not isinstance(impl.CHECK_WORTH_6_MIN, bool):
        pytest.fail("Part A: CHECK_WORTH_6_MIN is True or False", pytrace=False)
    wrong += impl.CHECK_WORTH_6_MIN != (with_info - without > 6)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 5 answers are not right yet. Without information, "
            "compare the expected utilities of the two actions. With perfect information, "
            "take the best action in each state and weigh it by that state's probability.",
            pytrace=False,
        )


# --- Part B: value_of_information --------------------------------------------------------


def detour(p_closed, through_open, through_closed, around):
    """A door that is closed with probability p_closed: go through it, or go around."""
    return DecisionExample(
        {"open": round(1 - p_closed, 10), "closed": p_closed},
        {
            "through": {"open": through_open, "closed": through_closed},
            "around": {"open": around, "closed": around},
        },
    )


def prior_weighted(network, evidence, variable, decide):
    prior = enumeration_ask(network, variable, {})
    return (
        sum(p * decide({**evidence, variable: x})[1] for x, p in prior.items())
        - decide(evidence)[1]
    )


def plain_average(network, evidence, variable, decide):
    later = [decide({**evidence, variable: x})[1] for x in (True, False)]
    return sum(later) / 2 - decide(evidence)[1]


def check_vpi(impl, network, evidence, variable, decide, what):
    call = f"value_of_information(…, evidence={evidence!r}, variable={variable!r}, …)"
    kept = copy.deepcopy(evidence)
    got = number(run(impl, "value_of_information", network, evidence, variable,
                     enumeration_ask, decide), call)  # fmt: skip
    if evidence != kept:
        pytest.fail(f"{call} changed the evidence into {evidence!r}", pytrace=False)
    expected = course_vpi(network, evidence, variable, enumeration_ask, decide)
    if abs(got - expected) <= TOLERANCE:
        return
    now = decide(evidence)[1]
    if abs(got - (expected + now)) <= TOLERANCE:
        why = (
            "This is the expected utility with the information. Subtract the expected "
            "utility of the best decision now: VPI is the gain."
        )
    elif abs(got - prior_weighted(network, evidence, variable, decide)) <= TOLERANCE:
        why = (
            "The values are weighted by P(variable) without the evidence. Ask for "
            "P(variable | evidence): what is already known changes how likely each value is."
        )
    elif abs(got - plain_average(network, evidence, variable, decide)) <= TOLERANCE:
        why = "Weigh each value by its probability P(variable = x | evidence), not equally."
    elif got < -TOLERANCE:
        why = "A VPI is never negative: knowing more cannot make the best decision worse."
    else:
        why = (
            "Sum P(variable = x | evidence) · EU(best decision | evidence, x) over both "
            "values x, then subtract EU(best decision | evidence)."
        )
    pytest.fail(
        f"{call} ({what}) returned {shown(got, expected)}, expected {shown(expected, got)}. {why}",
        pytrace=False,
    )


def test_value_of_information_examples(impl):
    network, decide = two_state_problem(detour(0.3, -2, -15, -8), "closed", "closed")
    check_vpi(impl, network, {}, "closed", decide, "a door that may be closed")
    network, decide = two_state_problem(detour(0.4, -1, -30, -13), "closed", "closed")
    check_vpi(impl, network, {}, "closed", decide, "a door that is often closed")
    network, decide = two_state_problem(detour(0.3, -9, -20, -8), "closed", "closed")
    check_vpi(impl, network, {}, "closed", decide, "going around is best either way: VPI 0")
    for evidence, variable in [
        (LIGHT, "charger_fault"),
        (LIGHT, "motor_hot"),
        (LIGHT, "robot_slow"),
        ({"robot_slow": True}, "motor_hot"),
        (FOUR, "battery_worn"),
        ({}, "battery_light_red"),
    ]:
        check_vpi(impl, NET, dict(evidence), variable, DECIDE, "the diagnostics network")


def test_value_of_information_is_never_negative(impl):
    rng = random.Random(8)
    for _ in range(25):
        known = rng.sample(NET.variables, rng.randint(0, 4))
        sample = prior_sample(NET, rng)
        evidence = {v: sample[v] for v in known}
        variable = rng.choice([v for v in NET.variables if v not in evidence])
        check_vpi(impl, NET, evidence, variable, DECIDE, "random evidence")


def test_value_of_information_weights_by_the_posterior(impl):
    # A charger fault has prior 0.02, but with a red light and slow charging it is common.
    check_vpi(impl, NET, dict(CHARGING), "charger_fault", DECIDE,
              "the evidence makes a charger fault far likelier than its prior")  # fmt: skip
    check_vpi(impl, NET, dict(CHARGING), "battery_worn", DECIDE,
              "the evidence makes a worn battery far likelier than its prior")  # fmt: skip
    check_vpi(impl, NET, {"robot_slow": True, "motor_hot": True}, "motor_overload", DECIDE,
              "a slow robot with a hot motor")  # fmt: skip


# --- Part B: best_test -------------------------------------------------------------------

VPI_PROBES = [(LIGHT, "charger_fault"), (CHARGING, "battery_worn"), (LIGHT, "robot_slow")]


def vpi_first(impl):
    """Point at value_of_information when it is wrong, instead of blaming best_test."""
    for evidence, variable in VPI_PROBES:
        got = number(run(impl, "value_of_information", NET, dict(evidence), variable,
                         enumeration_ask, DECIDE), "value_of_information")  # fmt: skip
        if abs(got - course_vpi(NET, evidence, variable, enumeration_ask, DECIDE)) > TOLERANCE:
            pytest.fail(
                "best_test needs your value_of_information, and value_of_information is "
                "wrong. Fix it first (test_value_of_information_examples).",
                pytrace=False,
            )


def check_best_test(impl, evidence, tests, what):
    call = f"best_test(…, evidence={evidence!r}, tests={'TESTS' if tests == TESTS else tests}, …)"
    got = run(impl, "best_test", NET, dict(evidence), dict(tests), enumeration_ask, DECIDE)
    expected = course_best_test(NET, evidence, tests, enumeration_ask, DECIDE)
    if expected is None:
        if got is None:
            return
        why = (
            "No test is worth its cost here (VPI − cost is 0 or less for each), so return "
            "None: deciding now is better than paying for a test."
        )
        pytest.fail(f"{call} ({what}) returned {got!r}, expected None. {why}", pytrace=False)
    if (
        not isinstance(got, tuple)
        or len(got) != 2
        or isinstance(got[1], bool)
        or not isinstance(got[1], int | float)
    ):
        pytest.fail(f"{call} ({what}) returned {got!r}: return (test name, VPI − cost) or "
                    "None", pytrace=False)  # fmt: skip
    name, net = got
    if name == expected[0] and abs(net - expected[1]) <= TOLERANCE:
        return
    variable, cost = tests[expected[0]]
    if name == expected[0] and abs(net - (expected[1] + cost)) <= TOLERANCE:
        why = "That is the VPI alone: subtract the test's cost."
    elif name in tests and tests[name][0] in evidence:
        why = f"The test {name!r} reveals {tests[name][0]!r}, which is already known: skip it."
    else:
        why = (
            "Compare VPI − cost over the tests whose variable is not known yet; on a tie, "
            "keep the first."
        )
    pytest.fail(
        f"{call} ({what}) returned {got!r}, expected ({expected[0]!r}, "
        f"{shown(expected[1], net)}). {why}",
        pytrace=False,
    )


def test_best_test_examples(impl):
    vpi_first(impl)
    check_best_test(impl, LIGHT, TESTS, "the most valuable test is not the cheapest")
    check_best_test(impl, {**LIGHT, "charger_fault": False}, TESTS, "a known variable")
    check_best_test(impl, CHARGING, TESTS, "a red light and slow charging")
    check_best_test(impl, FOUR, TESTS, "all four symptoms: no test pays off")
    motor = {"motor": ("motor_hot", 5)}
    check_best_test(impl, LIGHT, motor, "a test that costs more than it is worth")
    check_best_test(impl, LIGHT, {"motor": ("motor_hot", 4)}, "the same test, cheaper")
    check_best_test(impl, LIGHT, {}, "no tests at all")
    twins = {"first": ("charger_fault", 10), "second": ("charger_fault", 10)}
    check_best_test(impl, LIGHT, twins, "two equal tests: the first wins")
    twins = {"second": ("charger_fault", 10), "first": ("charger_fault", 10)}
    check_best_test(impl, LIGHT, twins, "two equal tests in the other order")


def test_functions_do_not_change_the_evidence(impl):
    evidence = dict(CHARGING)
    run(impl, "value_of_information", NET, evidence, "charger_fault", enumeration_ask, DECIDE)
    if evidence != CHARGING:
        pytest.fail(
            f"value_of_information changed the evidence into {evidence!r}. Build a new dict "
            "for each value, e.g. {**evidence, variable: x}: the caller still needs the "
            "evidence as it was.",
            pytrace=False,
        )
    evidence = dict(LIGHT)
    run(impl, "best_test", NET, evidence, dict(TESTS), enumeration_ask, DECIDE)
    if evidence != LIGHT:
        pytest.fail(f"best_test changed the evidence into {evidence!r}", pytrace=False)


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
