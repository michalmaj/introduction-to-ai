"""Self-check for lesson 5.3: backward chaining and an expert system.

Run from the repository root:

    uv run pytest modules/05_knowledge_and_logic/03_backward_chaining

The tests play the user: they answer the questions and record them. The order of the
questions and the chains of goals are part of the task (they make "why?" possible), so
they are compared with the course's version. Proofs are checked against the rules, and
on random rule bases backward chaining must prove exactly what forward chaining derives.
"""

import random

import pytest

from introai.logic.examples import LOGIC_EXAMPLES
from introai.logic.proof import Proof
from introai.logic.reference import backward_chain as course_chain
from introai.logic.reference import explain as course_explain
from introai.logic.reference import forward_chain
from introai.logic.rules import Rule, observations, parse_rule, robot_diagnostics
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 1_000_000  # lines executed in task.py during one call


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
    except (RecursionError, StepBudgetExceeded):
        failure = (
            f"{name} did not stop. With rules such as a ⇒ b and b ⇒ a, proving a needs b and "
            "proving b needs a: a goal that is already being proved higher up must fail."
        )
    except TypeError as error:
        failure = f"{name} raised TypeError: {error}."
        if any(callee in str(error) for callee in ("__call__()", "<lambda>()", "ask()")):
            failure += (
                " Call ask(observation, chain), where chain is the list of goals above the "
                "observation."
            )
    pytest.fail(failure, pytrace=False)


class User:
    """Answers from a dict and records every question with its chain."""

    def __init__(self, answers, forbidden=()):
        self.answers = answers
        self.forbidden = set(forbidden)
        self.asked = []

    def __call__(self, observation, chain):
        if observation in self.forbidden:
            pytest.fail(
                f"backward_chain asked the user about {observation}, which a rule concludes. "
                "Ask only about observations (symbols that no rule concludes); prove the others "
                "from their rules.",
                pytrace=False,
            )
        self.asked.append((observation, list(chain)))
        return self.answers.get(observation, False)


def prove(impl, rules, goal, answers):
    user = User(answers, forbidden={r.conclusion for r in rules})
    proof = run(impl, "backward_chain", list(rules), goal, user)
    if proof is not None and not isinstance(proof, Proof):
        pytest.fail(
            f"backward_chain returned {proof!r}: return a Proof (or None when the goal cannot be "
            "proved)",
            pytrace=False,
        )
    return proof, user.asked


def check_proof(proof, rules, answers):
    """Every derived node uses a rule of the base; every leaf is an observation answered yes."""
    if proof.rule is None:
        if proof.premises or not answers.get(proof.fact):
            pytest.fail(
                f"the proof treats {proof.fact} as an observation answered yes, but it was not",
                pytrace=False,
            )
        return
    if proof.rule not in rules or proof.rule.conclusion != proof.fact:
        pytest.fail(f"the proof of {proof.fact} uses {proof.rule}, which is not a rule for it",
                    pytrace=False)  # fmt: skip
    if [p.fact for p in proof.premises] != list(proof.rule.premises):
        pytest.fail(
            f"the proof of {proof.fact} by the rule {proof.rule} has premise proofs for "
            f"{[p.fact for p in proof.premises]}; it needs one proof for each premise of the "
            "rule, in the rule's order",
            pytrace=False,
        )
    for premise in proof.premises:
        check_proof(premise, rules, answers)


# --- Part A -------------------------------------------------------------------------------


def exercise():
    ex = LOGIC_EXAMPLES["bc_exercise"]()
    asked = []

    def ask(observation, chain):
        asked.append((observation, list(chain)))
        return ex.answers[observation]

    proof = course_chain(ex.rules, ex.goal, ask)
    return asked, course_explain(proof)


def given_list(impl, name):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    given = getattr(impl, name)
    if given is None:
        pytest.fail(f"Part A: fill in {name}", pytrace=False)
    if not isinstance(given, list) or not all(isinstance(x, str) for x in given):
        pytest.fail(f"Part A: {name} must be a list of strings", pytrace=False)
    return given


def test_part_a_questions(impl):
    asked, _ = exercise()
    if given_list(impl, "QUESTIONS") != [o for o, _ in asked]:
        pytest.fail(
            "Part A: QUESTIONS is not right yet. Follow the rules in order and the premises "
            "from left to right; stop a rule at its first failing premise, and do not ask about "
            "an observation twice.",
            pytrace=False,
        )


def test_part_a_why(impl):
    asked, _ = exercise()
    expected = next(chain for o, chain in asked if o == "c")
    if given_list(impl, "WHY") != expected:
        pytest.fail(
            "Part A: WHY is not right yet. The chain starts with the top goal and ends with the "
            "goal whose rule needs c.",
            pytrace=False,
        )


def test_part_a_how(impl):
    _, lines = exercise()
    given = [line.rstrip() for line in given_list(impl, "HOW")]
    if given != lines:
        pytest.fail(
            "Part A: HOW is not right yet. Which rule proves g? Write one line per fact, two "
            "spaces deeper for each level, as in the worked example.",
            pytrace=False,
        )


# --- Part B: backward_chain ---------------------------------------------------------------

DIAGNOSTIC_CASES = [
    ("repair_charger", {"battery_light_red", "charging_slow", "charger_led_off"}),
    ("replace_battery", {"battery_light_red", "charging_slow", "charger_led_off"}),
    ("repair_motor", {"robot_slow", "motor_hot", "load_normal"}),
    ("inflate_tyre", {"drifts_sideways", "tyre_pressure_low"}),
    ("replace_radio", set()),
]


def test_backward_chain_examples(impl):
    worked = LOGIC_EXAMPLES["bc_worked"]()
    cases = [(worked.rules, worked.goal, worked.answers, "the worked example")]
    rules = robot_diagnostics()
    for goal, true in DIAGNOSTIC_CASES:
        answers = {o: o in true for o in observations(rules)}
        cases.append((rules, goal, answers, f"the diagnostics, goal {goal}"))
    for rules, goal, answers, label in cases:
        expected_asked = []
        expected = course_chain(
            rules, goal, lambda o, c: expected_asked.append((o, list(c))) or answers[o]
        )
        proof, asked = prove(impl, rules, goal, answers)
        if asked != expected_asked:
            first = next(
                (k for k, (a, b) in enumerate(zip(asked, expected_asked)) if a != b),
                min(len(asked), len(expected_asked)),
            )
            got = asked[first] if first < len(asked) else "nothing more"
            want = expected_asked[first] if first < len(expected_asked) else "nothing more"
            pytest.fail(
                f"for {label}, question {first + 1} was {got}, expected {want} (observation, "
                "chain). Try the rules for a goal in order, prove premises from left to right, "
                "stop a rule at its first failing premise, and pass the chain of goals from the "
                "top goal down.",
                pytrace=False,
            )
        if (proof is None) != (expected is None):
            pytest.fail(
                f"for {label} backward_chain returned {proof!r}, but the goal "
                f"{'cannot' if expected is None else 'can'} be proved: a rule succeeds only "
                "when all of its premises are proved",
                pytrace=False,
            )
        if proof is not None:
            check_proof(proof, rules, answers)


def test_never_asks_a_derivable_fact(impl):
    rules = rules_of("d => g\na => d\nb & c => d")
    proof, asked = prove(impl, rules, "g", {"a": True, "b": True, "c": True})
    if proof is None:
        pytest.fail("g follows from a (a ⇒ d, d ⇒ g), but backward_chain did not prove it",
                    pytrace=False)  # fmt: skip


def test_never_asks_twice(impl):
    rules = rules_of("c => g\nd => g\na & b => c\nb & e => d")
    proof, asked = prove(impl, rules, "g", {"a": True, "b": False, "e": True})
    names = [o for o, _ in asked]
    if len(names) != len(set(names)):
        pytest.fail(
            f"backward_chain asked {names}: b is needed by two rules, but the user should be "
            "asked about it once. Remember the answers.",
            pytrace=False,
        )


def test_cyclic_rules_terminate(impl):
    rules = rules_of("a => b\nb => a\nc => a")
    proof, asked = prove(impl, rules, "a", {"c": False})
    if proof is not None or asked != [("c", ["a"])]:
        pytest.fail(
            f"with the rules a ⇒ b, b ⇒ a, c ⇒ a and c answered no, backward_chain returned "
            f"{proof!r} after asking {asked}; expected no proof after asking only c (chain [a])",
            pytrace=False,
        )
    rules = rules_of("a & b => g\nb => a\no => a\na => b")
    proof, asked = prove(impl, rules, "g", {"o": True})
    if proof is None:
        pytest.fail(
            "with the rules a ∧ b ⇒ g, b ⇒ a, o ⇒ a, a ⇒ b and o answered yes, g follows, but "
            "backward_chain found no proof. While proving a, the goal b failed only because its "
            "proof came back to a; later, with a proved from o, b succeeds. Remember the answers "
            "to questions, not the goals that failed.",
            pytrace=False,
        )
    check_proof(proof, rules, {"o": True})


def test_the_proof_uses_rules_from_the_base(impl):
    rules = robot_diagnostics()
    true = {"battery_light_red", "charging_slow", "charger_led_on", "wifi_drops"}
    answers = {o: o in true for o in observations(rules)}
    proof, _ = prove(impl, rules, "replace_battery", answers)
    if proof is None:
        pytest.fail("replace_battery follows from the answers, but no proof was returned",
                    pytrace=False)  # fmt: skip
    check_proof(proof, rules, answers)


def test_backward_chain_finds_what_forward_chaining_derives(impl):
    rng = random.Random(3)
    names = [f"s{i}" for i in range(12)]
    for _ in range(100):
        rules = [Rule(tuple(rng.sample(names, rng.randint(1, 3))), rng.choice(names))
                 for _ in range(10)]  # fmt: skip
        rules = [r for r in rules if r.conclusion not in r.premises]
        true = {o for o in observations(rules) if rng.random() < 0.6}
        answers = {o: o in true for o in observations(rules)}
        goal = rng.choice(names)
        proof, _ = prove(impl, rules, goal, answers)
        derived = goal in forward_chain(rules, sorted(true))
        if (proof is not None) != derived:
            pytest.fail(
                f"with the rules {[str(r) for r in rules]} and the true observations "
                f"{sorted(true)}, backward_chain {'proved' if proof else 'did not prove'} "
                f"{goal}, but forward chaining {'derives' if derived else 'does not derive'} it",
                pytrace=False,
            )
        if proof is not None:
            check_proof(proof, rules, answers)


# --- Part B: explain ---------------------------------------------------------------------


def test_explain_examples(impl):
    worked = LOGIC_EXAMPLES["bc_worked"]()
    rules = robot_diagnostics()
    true = {"battery_light_red", "charging_slow", "charger_led_off"}
    proofs = [
        course_chain(worked.rules, worked.goal, lambda o, c: worked.answers[o]),
        course_chain(rules, "repair_charger", lambda o, c: o in true),
        Proof("battery_light_red"),
    ]
    for proof in proofs:
        expected = course_explain(proof)
        got = run(impl, "explain", proof)
        if not isinstance(got, list) or [str(line).rstrip() for line in got] != expected:
            pytest.fail(
                f"explain gave {got!r} for the proof of {proof.fact}, expected {expected}. A "
                "derived fact gives 'fact: from premise and premise', an observation "
                "'fact: observed', and each level deeper adds two spaces in front.",
                pytrace=False,
            )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write backward chaining yourself instead of importing the "
        "course's reference version"
    )
