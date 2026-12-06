"""Self-check for lesson 6.2: probabilistic inference and Bayesian networks.

Run from the repository root:

    uv run pytest modules/06_uncertainty/02_bayesian_networks

Part A answers are compared with the course's numbers: ±2% for the product of eight
factors, ±0.002 for the rest. Part B is compared with the course's reference on the
diagnostics network and on random networks whose topological order is not alphabetical.
Any exact method passes, for example summing the joint over every completion.
"""

import copy
import itertools
import random

import pytest

from introai.probability.examples import PROBABILITY_EXAMPLES
from introai.probability.network import random_network, robot_diagnostics
from introai.probability.reference import enumeration_ask as course_ask
from introai.probability.reference import joint_probability as course_joint
from introai.probability.reference import probability as course_probability
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 3_000_000  # lines executed in task.py during one call
TOLERANCE = 1e-9


def run(impl, name, *args):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except KeyError as error:
        if name == "enumeration_ask":
            failure = (
                f"enumeration_ask looked up {error}, which had no value yet. A variable's table "
                "needs the values of its parents, so visit the variables in network.variables "
                "order: every parent comes before its children."
            )
        else:
            failure = (
                f"{name} looked up {error}, which is not there. Look up the table row with the "
                "values of the node's parents, in the order of node.parents."
            )
    except RecursionError:
        failure = f"{name} recursed too deeply — does the recursion end with no variables left?"
    except ZeroDivisionError:
        failure = (
            f"{name} divided by zero on evidence that is possible: the two sums you normalize "
            "add up to more than 0 here. Check the factors of the evidence variables."
        )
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


def show(assignment):
    return "{" + ", ".join(f"{k}: {'T' if v else 'F'}" for k, v in assignment.items()) + "}"


# --- Part A -----------------------------------------------------------------------------


def number(impl, name):
    value = getattr(impl, name)
    if value is None:
        pytest.fail(f"Part A: fill in {name}", pytrace=False)
    if isinstance(value, bool) or not isinstance(value, int | float):
        pytest.fail(f"Part A: {name} is a number such as 0.5", pytrace=False)
    if not 0 <= value <= 1:
        pytest.fail(f"Part A: {name} is a probability, so it lies between 0 and 1",
                    pytrace=False)  # fmt: skip
    return value


def test_part_a_joint(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    given = number(impl, "JOINT")
    ex = PROBABILITY_EXAMPLES["joint_exercise_assignment"]()
    expected = course_joint(ex.network, ex.assignment)
    if abs(given - expected) > 0.02 * expected:
        pytest.fail(
            "Part A: JOINT is not right yet. Multiply one factor per variable: P(value | the "
            "parents' values). For a variable that is False, use 1 minus the table entry.",
            pytrace=False,
        )


def test_part_a_common_effect(impl):
    ex = PROBABILITY_EXAMPLES["battery_exercise"]()
    names = ["P_BATTERY_GIVEN_LIGHT", "P_BATTERY_GIVEN_LIGHT_AND_CHARGER"]
    given = {name: number(impl, name) for name in names}
    expected = {n: course_ask(ex.network, ex.query, e)[True] for n, e in zip(names, ex.evidence)}
    wrong = sum(abs(given[n] - expected[n]) > 0.002 for n in names)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 2 values are not right yet. For each value of "
            "battery_worn, sum the product of the three tables over the variables that are "
            "not given, then normalize.",
            pytrace=False,
        )


# --- Part B: probability -----------------------------------------------------------------


def check_probability(impl, network, variable, value, assignment, what):
    call = f"probability(network, {variable!r}, {value}, {show(assignment)})"
    kept = dict(assignment)
    got = a_number(run(impl, "probability", network, variable, value, assignment), call)
    if assignment != kept:
        pytest.fail(f"{call} changed the assignment passed to it", pytrace=False)
    expected = course_probability(network, variable, value, assignment)
    if abs(got - expected) <= TOLERANCE:
        return
    node = network[variable]
    flipped = course_probability(network, variable, not value, assignment)
    if not value and abs(got - flipped) <= TOLERANCE:
        why = "The table stores P(True); for False use 1 minus the table entry."
    elif (
        node.parents != tuple(sorted(node.parents))
        and abs(got - _sorted_lookup(node, value, assignment)) <= TOLERANCE
    ):
        why = (
            f"The parents of {variable} are {node.parents}, in this order, and the table row "
            "lists their values in the same order: not alphabetically and not in the order "
            "of the assignment."
        )
    else:
        why = "Look up the row with the parents' values, in the order of node.parents."
    pytest.fail(f"{call} ({what}) returned {got}, expected {expected}. {why}", pytrace=False)


def _sorted_lookup(node, value, assignment):
    row = tuple(assignment[p] for p in sorted(node.parents))
    p = node.cpt[row]
    return p if value else 1 - p


def test_probability_examples(impl):
    net = robot_diagnostics()
    full = dict.fromkeys(net.variables, False)
    check_probability(impl, net, "battery_worn", True, {}, "a node without parents")
    check_probability(impl, net, "battery_worn", False, {}, "False of a node without parents")
    check_probability(impl, net, "battery_light_red", True, {"power_fault": True},
                      "one parent")  # fmt: skip
    check_probability(impl, net, "battery_light_red", False, {"power_fault": False},
                      "False with one parent")  # fmt: skip
    for pf, mo in itertools.product((True, False), repeat=2):
        for value in (True, False):
            check_probability(
                impl, net, "robot_slow", value, {"power_fault": pf, "motor_overload": mo},
                "parents in the order power_fault, motor_overload, which is not alphabetical",
            )  # fmt: skip
    check_probability(impl, net, "robot_slow", True,
                      {**full, "power_fault": False, "motor_overload": True},
                      "other variables in the assignment must be ignored")  # fmt: skip
    check_probability(impl, net, "charging_slow", False,
                      {**full, "battery_worn": True, "charger_fault": False},
                      "two parents and other variables")  # fmt: skip


# --- Part B: joint_probability -----------------------------------------------------------

FULL = {"battery_worn": False, "charger_fault": False, "motor_overload": True,
        "power_fault": False, "battery_light_red": False, "charging_slow": False,
        "robot_slow": False, "motor_hot": False}  # fmt: skip
PROBES = [
    ("battery_worn", True, {}),
    ("battery_worn", False, {}),
    ("robot_slow", True, {"power_fault": False, "motor_overload": True}),
    ("robot_slow", False, {"power_fault": True, "motor_overload": False}),
    ("robot_slow", True, FULL),
]


def probability_first(impl, user):
    """Point at probability when it is wrong, instead of blaming the function that uses it."""
    net = robot_diagnostics()
    for variable, value, assignment in PROBES:
        call = f"probability(network, {variable!r}, {value}, {show(assignment)})"
        got = a_number(run(impl, "probability", net, variable, value, dict(assignment)), call)
        if abs(got - course_probability(net, variable, value, assignment)) > TOLERANCE:
            pytest.fail(
                f"{user} uses your probability, and {call} is wrong. Fix probability first "
                "(test_probability_examples).",
                pytrace=False,
            )


def check_joint(impl, network, assignment, what):
    call = f"joint_probability(network, {show(assignment)})"
    got = a_number(run(impl, "joint_probability", network, dict(assignment)), call)
    expected = course_joint(network, assignment)
    if abs(got - expected) > TOLERANCE:
        pytest.fail(
            f"{call} ({what}) returned {got}, expected {expected}. Multiply one factor per "
            "variable of the network: P(its value | its parents' values).",
            pytrace=False,
        )
    return got


def test_joint_probability_examples(impl):
    probability_first(impl, "joint_probability")
    net = robot_diagnostics()
    check_joint(impl, net, dict.fromkeys(net.variables, False), "a robot with nothing wrong")
    check_joint(impl, net, dict.fromkeys(net.variables, True), "everything true")
    mixed = {"battery_worn": False, "charger_fault": True, "motor_overload": True,
             "power_fault": True, "battery_light_red": False, "charging_slow": True,
             "robot_slow": True, "motor_hot": True}  # fmt: skip
    check_joint(impl, net, mixed, "a charger fault and an overloaded motor")
    worked = PROBABILITY_EXAMPLES["overload_worked"]().network
    check_joint(impl, worked, {"motor_overload": True, "motor_hot": False, "robot_slow": True},
                "the worked network")  # fmt: skip
    total = 0.0
    for values in itertools.product((True, False), repeat=len(net.variables)):
        total += a_number(
            run(impl, "joint_probability", net, dict(zip(net.variables, values))),
            "joint_probability",
        )
    if abs(total - 1) > 1e-9:
        pytest.fail(
            f"joint_probability summed over all 256 assignments gives {total}, not 1",
            pytrace=False,
        )


# --- Part B: enumeration_ask -------------------------------------------------------------


def check_ask(impl, network, query, evidence, what):
    call = f"enumeration_ask(network, {query!r}, {show(evidence)})"
    got = run(impl, "enumeration_ask", network, query, dict(evidence))
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the dict?", pytrace=False)
    if not isinstance(got, dict) or set(got) != {True, False}:
        pytest.fail(
            f"{call} returned {got!r}: it must return a dict {{True: p, False: 1 - p}}",
            pytrace=False,
        )
    a_number(got[True], call)
    a_number(got[False], call)
    expected = course_ask(network, query, evidence)
    if all(abs(got[v] - expected[v]) <= TOLERANCE for v in (True, False)):
        return
    if abs(got[True] + got[False] - 1) > TOLERANCE:
        why = "The two values do not sum to 1: normalize them."
    elif any(not v for v in evidence.values()):
        why = (
            "The evidence has a variable that is False: its factor is P(False | parents), "
            "1 minus the table entry. Every evidence variable contributes a factor."
        )
    else:
        why = (
            "Every variable contributes a factor: the hidden ones inside the sum, and the "
            "query and the evidence with their given values."
        )
    pytest.fail(
        f"{call} ({what}) returned {{True: {got[True]:.4f}, False: {got[False]:.4f}}}, expected "
        f"{{True: {expected[True]:.4f}, False: {expected[False]:.4f}}}. {why}",
        pytrace=False,
    )


def test_enumeration_ask_examples(impl):
    probability_first(impl, "enumeration_ask")
    net = robot_diagnostics()
    cases = [
        ("battery_worn", {}, "no evidence: the prior"),
        ("power_fault", {}, "no evidence, a node with parents"),
        ("battery_worn", {"battery_light_red": True}, "one symptom"),
        ("charger_fault", {"power_fault": True}, "explaining away, before"),
        ("charger_fault", {"power_fault": True, "battery_worn": True},
         "explaining away: the battery explains the fault"),
        ("motor_overload", {"robot_slow": True}, "explaining away, before"),
        ("motor_overload", {"robot_slow": True, "battery_light_red": True},
         "explaining away through the power supply"),
        ("battery_worn", {"battery_light_red": True, "charging_slow": False},
         "evidence with the value False"),
        ("motor_hot", {"robot_slow": False, "power_fault": False}, "evidence False only"),
        ("robot_slow", {"motor_hot": True, "battery_light_red": True, "charging_slow": True},
         "a query below the evidence"),
    ]  # fmt: skip
    for query, evidence, what in cases:
        check_ask(impl, net, query, evidence, what)
    worked = PROBABILITY_EXAMPLES["overload_worked"]()
    for evidence in worked.evidence:
        check_ask(impl, worked.network, worked.query, evidence, "the worked network")


def test_enumeration_ask_on_random_networks(impl):
    probability_first(impl, "enumeration_ask")
    rng = random.Random(62)
    for _ in range(30):
        net = random_network(rng.randint(4, 8), 3, rng)
        query = rng.choice(net.variables)
        others = [v for v in net.variables if v != query]
        chosen = rng.sample(others, rng.randint(0, min(3, len(others))))
        evidence = {v: rng.random() < 0.5 for v in chosen}
        check_ask(impl, net, query, evidence,
                  f"a random network with the variables {net.variables}")  # fmt: skip


def test_enumeration_ask_does_not_change_the_evidence(impl):
    net = robot_diagnostics()
    evidence = {"battery_light_red": True, "robot_slow": False}
    kept = copy.deepcopy(evidence)
    run(impl, "enumeration_ask", net, "battery_worn", evidence)
    if evidence != kept:
        pytest.fail(
            f"enumeration_ask changed the evidence it was given into {show(evidence)}. Extend "
            "a copy ({**evidence, query: value}) instead, so the caller can ask again.",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
