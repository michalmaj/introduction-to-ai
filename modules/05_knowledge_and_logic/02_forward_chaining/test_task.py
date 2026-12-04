"""Self-check for lesson 5.2: rules and forward chaining.

Run from the repository root:

    uv run pytest modules/05_knowledge_and_logic/02_forward_chaining

forward_chain is checked by the set of facts it reaches: any correct order of work
gives the same set. Small rule bases check the details (all premises needed, a fact
reached twice, cycles), the robot diagnostics check longer chains, and the robot in the
flooded hall drives on your fc_entails.
"""

import random

import pytest

from introai.logic.examples import LOGIC_EXAMPLES
from introai.logic.hall import HALLS_DIR, FloodedHall
from introai.logic.reference import explore_with_rules, forward_chain_steps
from introai.logic.reference import fc_entails as course_entails
from introai.logic.reference import forward_chain as course_chain
from introai.logic.rules import Rule, observations, parse_rule, robot_diagnostics
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 2_000_000  # lines executed in task.py during one call


def rules_of(text):
    return [parse_rule(line) for line in text.strip().splitlines()]


def run(impl, name, *args):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except RecursionError:
        failure = f"{name} recursed too deeply — does it stop?"
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long. If the rules have a cycle (a ⇒ b, b ⇒ a), the same "
            "facts come back to the agenda: keep a set of known facts and skip a fact that "
            "is already known."
        )
    pytest.fail(failure, pytrace=False)


def chain(impl, rules, facts):
    got = run(impl, "forward_chain", list(rules), list(facts))
    if not isinstance(got, list) or not all(isinstance(f, str) for f in got):
        pytest.fail(
            f"forward_chain returned {got!r}: it must return a list of fact names", pytrace=False
        )
    if len(set(got)) != len(got):
        twice = sorted({f for f in got if got.count(f) > 1})
        pytest.fail(
            f"forward_chain listed {twice} more than once: list each fact once, when it is "
            "first taken from the agenda",
            pytrace=False,
        )
    return got


def compare(impl, rules, facts, label, hint=None):
    got = set(chain(impl, rules, facts))
    expected = set(course_chain(rules, facts))
    missing, extra = sorted(expected - got), sorted(got - expected)
    left_out = sorted(set(missing) & set(facts))
    if left_out:
        pytest.fail(
            f"forward_chain for {label} left out the initial facts {left_out}: "
            "the result lists every known fact, the initial ones too",
            pytrace=False,
        )
    if missing:
        pytest.fail(
            f"forward_chain for {label} did not reach {missing}. When a rule's count reaches 0, "
            "its conclusion goes to the end of the agenda, so it can fire further rules.",
            pytrace=False,
        )
    if extra:
        pytest.fail(
            f"forward_chain for {label} reached {extra}, which do not follow. "
            + (hint or "A rule fires only when all of its premises are known."),
            pytrace=False,
        )


def check_entails(impl, rules, facts, query, label, hint=None):
    expected = course_entails(rules, facts, query)
    got = run(impl, "fc_entails", list(rules), list(facts), query)
    if got is not expected:
        pytest.fail(
            f"fc_entails for {label}, query {query!r}, returned {got!r}, expected {expected}. "
            + (hint or "fc_entails follows the same agenda and counts as forward_chain."),
            pytrace=False,
        )


# --- Part A -------------------------------------------------------------------------------


def test_part_a_order(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    ex = LOGIC_EXAMPLES["fc_exercise"]()
    given = impl.ORDER
    if given is None:
        pytest.fail("Part A: fill in ORDER", pytrace=False)
    if not isinstance(given, list) or not all(isinstance(f, str) for f in given):
        pytest.fail("Part A: ORDER must be a list of fact names", pytrace=False)
    expected = course_chain(ex.rules, ex.facts)
    if given != expected:
        if set(given) == set(expected):
            hint = "The facts are right, but not their order: the agenda is first in, first out."
        else:
            hint = "Check which rules fire: a count must reach 0, and a known fact is skipped."
        pytest.fail(f"Part A: ORDER is not right yet. {hint}", pytrace=False)


def test_part_a_counts(impl):
    ex = LOGIC_EXAMPLES["fc_exercise"]()
    given = impl.COUNTS
    if given is None:
        pytest.fail("Part A: fill in COUNTS", pytrace=False)
    if not isinstance(given, list) or len(given) != len(ex.rules):
        pytest.fail(f"Part A: COUNTS must be a list of {len(ex.rules)} numbers", pytrace=False)
    expected = forward_chain_steps(ex.rules, ex.facts)[-1].counts
    wrong = sum(g != e for g, e in zip(given, expected))
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the {len(ex.rules)} counts are not right yet. A count starts at "
            "the number of premises and drops by one for each premise taken from the agenda "
            "(a fact that is already known is skipped).",
            pytrace=False,
        )


# --- Part B: forward_chain --------------------------------------------------------------


def test_forward_chain_examples(impl):
    rules = robot_diagnostics()
    cases = [
        (["battery_light_red", "charging_slow", "charger_led_off"], "a charger fault"),
        (["robot_slow", "motor_hot", "load_over_limit", "wifi_drops"], "an overloaded motor"),
        (["drifts_sideways", "wheel_noise", "tyre_pressure_low"], "worn wheels"),
        (["stops_without_obstacle"], "a single observation"),
        ([], "no observations"),
    ]
    for facts, label in cases:
        compare(impl, rules, facts, f"the robot diagnostics with {label}")
    worked = LOGIC_EXAMPLES["fc_worked"]()
    compare(impl, worked.rules, worked.facts, "the worked example")


def test_forward_chain_fires_a_rule_only_when_all_premises_hold(impl):
    rules = rules_of("a & b => c\nc & d => e\nb => f")
    compare(impl, rules, ["a"], "a & b => c with only a known")
    compare(impl, rules, ["a", "b"], "a & b => c with a and b known")
    compare(impl, rules, ["d", "b", "a"], "facts given in another order")


def test_a_fact_reached_twice_counts_once(impl):
    twice = (
        "A fact that comes from the agenda a second time is already known: skip it, so that "
        "it lowers each count only once."
    )
    rules = rules_of("a => c\nb => c\nc & d => e")
    compare(impl, rules, ["a", "b"], "c reached by two rules (c & d => e must not fire)", twice)
    compare(impl, rules_of("a & x => y"), ["a", "a"], "the fact a given twice", twice)
    check_entails(impl, rules, ["a", "b"], "e", "c reached by two rules", twice)
    check_entails(impl, rules_of("a & x => y"), ["a", "a"], "y", "the fact a given twice", twice)


def test_cyclic_rules_terminate(impl):
    rules = rules_of("a => b\nb => a\nb => c\nc & a => d")
    compare(impl, rules, ["a"], "rules with a cycle")
    check_entails(impl, rules, ["a"], "d", "rules with a cycle")
    check_entails(impl, rules, ["a"], "z", "rules with a cycle and a query they never reach")


def test_forward_chain_on_random_rule_bases(impl):
    rng = random.Random(0)
    names = [f"s{i}" for i in range(10)]
    for _ in range(100):
        rules = [Rule(tuple(rng.sample(names, rng.randint(1, 3))), rng.choice(names))
                 for _ in range(12)]  # fmt: skip
        facts = rng.sample(observations(rules) or names, 2) if len(observations(rules)) > 1 else []
        compare(impl, rules, facts, f"a random rule base {[str(r) for r in rules]} from {facts}")


# --- Part B: fc_entails -------------------------------------------------------------------


def test_fc_entails_examples(impl):
    rules = robot_diagnostics()
    cases = [
        (["battery_light_red", "charging_slow", "charger_led_off"], "repair_charger"),
        (["battery_light_red", "charging_slow", "charger_led_off"], "replace_battery"),
        (["robot_slow"], "robot_slow"),
        (["robot_slow"], "motor_overload"),
        ([], "power_fault"),
    ]
    for facts, query in cases:
        expected = course_entails(rules, facts, query)
        got = run(impl, "fc_entails", list(rules), list(facts), query)
        if got is not expected:
            pytest.fail(
                f"fc_entails(diagnostics, {facts}, {query!r}) returned {got!r}, expected "
                f"{expected}. A query is entailed when forward chaining reaches it; an initial "
                "fact is reached at once.",
                pytrace=False,
            )


def test_the_robot_moves_with_horn_rules(impl):
    hall = FloodedHall.from_file(HALLS_DIR / "flooded_4x4.txt")
    expected = explore_with_rules(hall, course_entails)
    run(impl, "fc_entails", [Rule(("a",), "b")], ["a"], "b")  # a short traced call first
    got = explore_with_rules(hall, impl.fc_entails)
    if got.stopped == "drove into water":
        pytest.fail(f"the robot drove into water at {got.visited[-1]}: fc_entails proved a wet "
                    "cell safe", pytrace=False)  # fmt: skip
    if set(got.visited) != set(expected.visited):
        pytest.fail(
            f"with your fc_entails the robot visited {sorted(got.visited)}; the course's robot "
            f"visits {sorted(expected.visited)}",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write forward chaining yourself instead of importing the "
        "course's reference version"
    )
