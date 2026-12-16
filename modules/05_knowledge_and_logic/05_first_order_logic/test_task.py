"""Self-check for lesson 5.5: an introduction to first-order logic.

Run from the repository root:

    uv run pytest modules/05_knowledge_and_logic/05_first_order_logic

A unifier is accepted in any correct form: a variable may be bound to another bound
variable, and the variables of the result may be named differently. What counts is
that it unifies the pair and is most general, that is, the common instance it gives is
the course's one up to the names of variables. Finally the course's first-order forward
chaining runs on the warehouse with your unify.
"""

import random
import re

import pytest

from introai.logic.examples import LOGIC_EXAMPLES
from introai.logic.fol import (
    WAREHOUSE,
    Compound,
    Const,
    Var,
    fol_forward_chain,
    parse_term,
    random_term,
    read_fol_rules,
    same_up_to_renaming,
    subst,
)
from introai.logic.reference import occurs as course_occurs
from introai.logic.reference import unify as course_unify
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 3_000_000  # lines executed in task.py during one call
T = parse_term
OCCURS_HINT = (
    "Before binding a variable to a term, check that the variable does not occur in the "
    "term (the occurs check); otherwise x is bound to something like F(x) and never ends."
)


def run(impl, name, *args, budget=STEP_BUDGET):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, budget):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except RecursionError:
        failure = f"{name} recursed too deeply. {OCCURS_HINT}"
    except StepBudgetExceeded:
        failure = f"{name} ran for too long. Is there a loop that never ends?"
    pytest.fail(failure, pytrace=False)


def is_term(t) -> bool:
    if isinstance(t, (Var, Const)):
        return True
    return isinstance(t, Compound) and all(is_term(a) for a in t.args)


def apply(theta, term, who):
    try:
        return subst(theta, term)
    except ValueError:
        pass
    pytest.fail(f"{who} returned {show(theta)}, which binds a variable to a term that "
                f"contains it. {OCCURS_HINT}", pytrace=False)  # fmt: skip


def show(theta) -> str:
    if not isinstance(theta, dict):
        return repr(theta)
    return "{" + ", ".join(f"{k}/{v}" for k, v in theta.items()) + "}"


# --- Part A -----------------------------------------------------------------------------

SENTENCE_ANSWERS = {1: "b", 2: "c", 3: "a", 4: "b"}


def test_part_a_sentences(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    given = impl.SENTENCES
    if not isinstance(given, dict) or set(given) != set(SENTENCE_ANSWERS):
        pytest.fail("Part A: SENTENCES must keep the keys 1–4 from task.py", pytrace=False)
    if any(v is None for v in given.values()):
        pytest.fail("Part A: fill in every value of SENTENCES", pytrace=False)
    if any(v not in ("a", "b", "c") for v in given.values()):
        pytest.fail('Part A: each value of SENTENCES is "a", "b" or "c"', pytrace=False)
    wrong = sum(given[k] != SENTENCE_ANSWERS[k] for k in SENTENCE_ANSWERS)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 4 answers in SENTENCES are not right yet. Read each "
            "sentence aloud: what must hold for every object, and what for some object?",
            pytrace=False,
        )


def parsed_mgu(k, given):
    if given is None:
        pytest.fail(f"Part A: fill in answer {k} of MGU", pytrace=False)
    if given == "failure":
        return None
    if not isinstance(given, dict):
        pytest.fail(f'Part A: answer {k} of MGU is a dict or "failure"', pytrace=False)
    theta = {}
    for name, text in given.items():
        if not isinstance(name, str) or not re.fullmatch(r"[a-z][A-Za-z0-9_]*", name):
            pytest.fail(f"Part A: in answer {k} of MGU, {name!r} is not a variable name",
                        pytrace=False)  # fmt: skip
        try:
            term = parse_term(text)
        except (TypeError, ValueError):
            term = None
        if term is None:
            pytest.fail(f"Part A: in answer {k} of MGU, {text!r} is not a term", pytrace=False)
        theta[Var(name)] = term
    return theta


def test_part_a_mgu(impl):
    given = impl.MGU
    pairs = LOGIC_EXAMPLES["mgu_exercise"]().pairs
    if not isinstance(given, list) or len(given) != len(pairs):
        pytest.fail(f"Part A: MGU must be a list of {len(pairs)} answers", pytrace=False)
    wrong = not_general = 0
    for k, ((a, b), answer) in enumerate(zip(pairs, given), 1):
        theta = parsed_mgu(k, answer)
        expected = course_unify(a, b, {})
        if theta is None or expected is None:
            wrong += (theta is None) != (expected is None)
            continue
        try:
            left, right = subst(theta, a), subst(theta, b)
        except ValueError:
            wrong += 1
            continue
        if left != right:
            wrong += 1
        elif not same_up_to_renaming(left, subst(expected, a)):
            wrong += 1
            not_general += 1
    if wrong:
        detail = (
            f" ({not_general} of them unify the pair, but bind more than needed)"
            if not_general
            else ""
        )
        pytest.fail(
            f"Part A: {wrong} of the 6 answers in MGU are not right yet{detail}. Apply your "
            "substitution to both expressions: they must become identical, and no variable "
            "may be replaced by a constant unless the pair forces it.",
            pytrace=False,
        )


# --- Part B: occurs ----------------------------------------------------------------------

x, y, z = Var("x"), Var("y"), Var("z")
OCCURS_CASES = [
    (x, "x", {}, "the variable itself"),
    (x, "F(x)", {}, "inside a function term"),
    (x, "F(G(A, x))", {}, "deep inside"),
    (x, "F(y)", {}, "another variable"),
    (x, "A", {}, "a constant"),
    (x, "F(y)", {y: T("G(x)")}, "through θ: y is bound to G(x)"),
    (x, "y", {y: x}, "through θ: y is bound to x"),
    (x, "F(y)", {y: T("G(z)")}, "through θ, but not there"),
]


def test_occurs_examples(impl):
    for var, text, theta, why in OCCURS_CASES:
        got = run(impl, "occurs", var, T(text), dict(theta))
        expected = course_occurs(var, T(text), theta)
        if got is not expected:
            pytest.fail(
                f"occurs({var}, {text}, {show(theta)}) returned {got!r}, expected {expected} "
                f"({why}). Look inside function terms, and when you meet a variable bound in "
                "θ, look inside its value too.",
                pytrace=False,
            )


# --- Part B: unify -----------------------------------------------------------------------


def unified(impl, a, b, theta=None):
    theta = {} if theta is None else theta
    got = run(impl, "unify", a, b, dict(theta))
    if got is None:
        return None
    if not isinstance(got, dict):
        pytest.fail(f"unify({a}, {b}) returned {got!r}: it must return a dict or None",
                    pytrace=False)  # fmt: skip
    if not all(isinstance(k, Var) and is_term(v) for k, v in got.items()):
        pytest.fail(
            f"unify({a}, {b}) returned {got!r}: θ maps Var objects to terms (Var, Const or "
            "Compound), e.g. {Var('x'): Const('Milk')}",
            pytrace=False,
        )
    return got


def check_pair(impl, a, b, why, hint=""):
    got = unified(impl, a, b)
    expected = course_unify(a, b, {})
    if expected is None:
        if got is not None:
            pytest.fail(
                f"unify({a}, {b}) returned {show(got)}, but the pair has no unifier ({why}). "
                + hint,
                pytrace=False,
            )
        return
    common = subst(expected, a)
    if got is None:
        pytest.fail(f"unify({a}, {b}) returned None, but both can become {common} ({why}). "
                    + hint, pytrace=False)  # fmt: skip
    left, right = apply(got, a, "unify"), apply(got, b, "unify")
    if left != right:
        pytest.fail(
            f"unify({a}, {b}) returned {show(got)}, but with it the pair becomes {left} and "
            f"{right} ({why}). " + hint,
            pytrace=False,
        )
    if not same_up_to_renaming(left, common):
        pytest.fail(
            f"unify({a}, {b}) returned {show(got)}, which makes both {left}: a unifier, but "
            f"not the most general one ({common}). Bind a variable only when the pair "
            "forces it.",
            pytrace=False,
        )


UNIFY_CASES = [
    ("Knows(John, x)", "Knows(John, Jane)", "a variable and a constant"),
    ("Knows(John, x)", "Knows(y, Bill)", "variables on both sides"),
    ("Knows(John, x)", "Knows(y, Mother(y))", "a function term"),
    ("Knows(John, x)", "Knows(x, Elizabeth)", "x cannot be John and Elizabeth at once"),
    ("Knows(John, x)", "Knows(z17, Elizabeth)", "after standardizing apart"),
    ("P(x, x)", "P(A, B)", "x is already bound to A"),
    ("P(x, y, x)", "P(y, z, A)", "a chain of bindings"),
    ("P(x, y)", "P(y, x)", "the second variable is already bound to the first"),
    ("P(x, x, y)", "P(y, y, x)", "the second variable is already bound to the first"),
    ("P(x)", "Q(x)", "different predicates"),
    ("P(x)", "P(x, y)", "different numbers of arguments"),
    ("P(A, x)", "P(A, B, C)", "different numbers of arguments"),
    ("F(G(x), y)", "F(G(A), x)", "nested terms"),
    ("Near(x, Zone(y))", "Near(Robot1, Zone(x))", "a variable bound through another one"),
    ("A", "B", "two different constants"),
    ("x", "x", "the same variable"),
]


def occurs_first(impl, user):
    """Point at occurs when it is wrong, instead of blaming unify."""
    for var, text, theta, _ in OCCURS_CASES:
        got = run(impl, "occurs", var, T(text), dict(theta))
        if got is not course_occurs(var, T(text), theta):
            pytest.fail(
                f"{user.capitalize()} uses your occurs, and "
                f"occurs({var}, {text}, {show(theta)}) is wrong. "
                "Fix occurs first (test_occurs_examples).",
                pytrace=False,
            )


def test_unify_examples(impl):
    occurs_first(impl, "unify")
    hint = (
        "Compare the predicate or function names and the numbers of arguments, handle a "
        "variable on either side, and look up a variable that θ already binds."
    )
    for a, b, why in UNIFY_CASES:
        check_pair(impl, T(a), T(b), why, hint)


def unify_first(impl, user):
    """Point at occurs and the basic cases, instead of blaming the function that uses them."""
    occurs_first(impl, user)
    for a, b, _ in UNIFY_CASES:
        got = unified(impl, T(a), T(b))
        expected = course_unify(T(a), T(b), {})
        ok = (got is None) == (expected is None) and (
            got is None or same_up_to_renaming(apply(got, T(a), "unify"), subst(expected, T(a)))
        )
        if not ok:
            pytest.fail(
                f"{user.capitalize()} uses your unify, and unify({a}, {b}) is wrong. "
                "Fix the basic cases first (test_unify_examples).",
                pytrace=False,
            )


def test_unify_occurs_check(impl):
    unify_first(impl, "this test")
    for a, b in [
        ("x", "F(x)"),
        ("P(x, F(x))", "P(y, y)"),
        ("Near(x, Zone(x))", "Near(y, y)"),
        ("P(x, y)", "P(y, F(x))"),
        ("P(F(x), x)", "P(y, G(y))"),
    ]:
        check_pair(impl, T(a), T(b), "a variable cannot equal a term that contains it",
                   OCCURS_HINT)  # fmt: skip


def test_unify_finds_a_most_general_unifier(impl):
    occurs_first(impl, "unify")
    rng = random.Random(6)
    for _ in range(300):
        a, b = random_term(rng), random_term(rng)
        check_pair(impl, a, b, "a random pair")


THETA_CASES = [
    ("y", "B", "a new binding"),
    ("P(y, x)", "P(B, C)", "a failure after binding y"),
    ("Q(z, F(z))", "Q(w, w)", "a failure in the occurs check after binding z"),
]


def keeps_theta(impl, user):
    for a, b, _ in THETA_CASES:
        given = {x: Const("A")}
        run(impl, "unify", T(a), T(b), given)
        if given != {x: Const("A")}:
            pytest.fail(
                f"{user.capitalize()} uses your unify, and unify({a}, {b}, {{x/A}}) changes "
                "the θ it is given. Fix that first (test_unify_leaves_theta_unchanged).",
                pytrace=False,
            )


def test_unify_leaves_theta_unchanged(impl):
    theta = {x: Const("A")}
    got = unified(impl, y, Const("B"), theta)
    if got is None or apply(got, T("P(x, y)"), "unify") != T("P(A, B)"):
        pytest.fail(f"unify(y, B, {show(theta)}) returned {show(got)}: it must keep the binding "
                    "x/A it was given and add y/B", pytrace=False)  # fmt: skip
    for a, b, why in THETA_CASES:
        given = {x: Const("A")}
        run(impl, "unify", T(a), T(b), given)
        if given != {x: Const("A")}:
            pytest.fail(
                f"unify({a}, {b}, {{x/A}}) changed the θ it was given into {show(given)} "
                f"({why}). Return a new dict, e.g. {{**theta, var: term}}: forward chaining "
                "tries the same θ with many facts, and a failed try must not leave bindings.",
                pytrace=False,
            )


def test_forward_chaining_with_your_unify(impl):
    unify_first(impl, "forward chaining")
    keeps_theta(impl, "forward chaining")
    rules, facts = read_fol_rules(WAREHOUSE)
    expected = fol_forward_chain(rules, facts, course_unify)
    failure = None
    try:
        with step_budget(impl.__file__, 20_000_000):
            got = fol_forward_chain(rules, facts, impl.unify)
    except StepBudgetExceeded:
        failure = "forward chaining with your unify ran for too long"
    except ValueError as error:
        failure = f"forward chaining with your unify failed: {error}"
    if failure:
        pytest.fail(failure, pytrace=False)
    missing = set(expected.known) - set(got.known)
    extra = set(got.known) - set(expected.known)
    if missing or extra:
        pytest.fail(
            f"forward chaining with your unify derived {len(extra)} wrong fact(s) "
            f"{sorted(map(str, extra))[:3]} and missed {len(missing)} "
            f"{sorted(map(str, missing))[:3]}",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
