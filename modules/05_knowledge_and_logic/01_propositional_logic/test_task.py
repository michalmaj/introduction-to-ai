"""Self-check for lesson 5.1: knowledge representation and propositional logic.

Run from the repository root:

    uv run pytest modules/05_knowledge_and_logic/01_propositional_logic

Formulas are checked against the course's evaluation on hand-made and random cases.
The sentences about a cell are checked by logical equivalence, so any correct way of
writing them passes. Entailment is compared with a second method (DPLL) on random
knowledge bases. Finally the robot explores a small hall with your functions.
"""

import random

import pytest

from introai.logic.examples import LOGIC_EXAMPLES
from introai.logic.formula import (
    And,
    Iff,
    Implies,
    Not,
    Or,
    Symbol,
    conjoin,
    equivalent,
    parse,
    random_formula,
    symbols,
)
from introai.logic.hall import FloodedHall, damp, water
from introai.logic.reference import describe_cell as course_describe
from introai.logic.reference import dpll_entails, explore, frontier_models
from introai.logic.reference import evaluate as course_evaluate
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 3_000_000  # lines executed in task.py during one call


def run(impl, name, *args, budget=STEP_BUDGET, hint=""):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, budget):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except KeyError as error:
        failure = (
            f"{name} looked up the symbol {error} in a model that does not have it. "
            "A model must give a value to every symbol of the knowledge base and the query."
        )
    except RecursionError:
        failure = f"{name} recursed too deeply — does every branch end in a symbol?"
    except StepBudgetExceeded:
        failure = f"{name} ran for too long. {hint or 'Is there a loop that never ends?'}"
    pytest.fail(failure, pytrace=False)


# --- Part A -----------------------------------------------------------------------------


def truth_answers():
    ex = LOGIC_EXAMPLES["truth_table_exercise"]()
    rows = []
    for k in range(8):
        model = {name: bool(k >> (2 - i) & 1) for i, name in enumerate(ex.symbols)}
        rows.append(course_evaluate(ex.kb, model))
    entails = {str(q): dpll_entails(ex.kb, q) for q in ex.queries}
    return rows, entails


def test_part_a_truth_table(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    given = impl.KB_TRUE
    if not isinstance(given, list) or len(given) != 8:
        pytest.fail("Part A: KB_TRUE must be a list of 8 values, one per row", pytrace=False)
    if any(g is None for g in given):
        pytest.fail("Part A: fill in all 8 rows of KB_TRUE", pytrace=False)
    if not all(isinstance(g, bool) for g in given):
        pytest.fail("Part A: KB_TRUE holds True or False", pytrace=False)
    rows, _ = truth_answers()
    wrong = sum(g != e for g, e in zip(given, rows))
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 8 rows of KB_TRUE are not right yet. KB is true in a row "
            "only when all three sentences are true there.",
            pytrace=False,
        )


def test_part_a_entailment(impl):
    given = impl.ENTAILS
    _, expected = truth_answers()
    if not isinstance(given, dict) or set(given) != set(expected):
        pytest.fail("Part A: ENTAILS must keep the keys from task.py", pytrace=False)
    if any(v is None for v in given.values()):
        pytest.fail("Part A: fill in every value of ENTAILS", pytrace=False)
    if not all(isinstance(v, bool) for v in given.values()):
        pytest.fail("Part A: ENTAILS holds True or False", pytrace=False)
    wrong = sum(given[q] != expected[q] for q in expected)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 3 answers in ENTAILS are not right yet. A query is entailed "
            "when it is true in every row where KB is true.",
            pytrace=False,
        )


def hall_answers():
    return frontier_models(*LOGIC_EXAMPLES["hall_exercise"]().situation())


def cells_of(name, given):
    if given is None:
        pytest.fail(f"Part A: fill in {name}", pytrace=False)
    try:
        return {(int(r), int(c)) for r, c in given}
    except (TypeError, ValueError):
        pass
    pytest.fail(f"Part A: {name} must be a list of (row, column) pairs", pytrace=False)


def test_part_a_models(impl):
    given = impl.MODELS
    if given is None:
        pytest.fail("Part A: fill in MODELS", pytrace=False)
    if not isinstance(given, int) or isinstance(given, bool):
        pytest.fail("Part A: MODELS is a whole number", pytrace=False)
    if given != sum(hall_answers().consistent):
        pytest.fail(
            "Part A: MODELS is not right yet. List the frontier cells, try every way of "
            "putting water on them, and count the ways that agree with every percept.",
            pytrace=False,
        )


@pytest.mark.parametrize("name", ["SAFE", "WATER"])
def test_part_a_safe_and_water(impl, name):
    given = cells_of(name, getattr(impl, name))
    expected = set(hall_answers().safe if name == "SAFE" else hall_answers().water)
    if given != expected:
        wrong = len(given ^ expected)
        pytest.fail(
            f"Part A: {name} is not right yet ({wrong} cell(s) too many or missing). A cell "
            "is surely safe (surely water) when it has no water (has water) in every "
            "assignment that agrees with the percepts.",
            pytrace=False,
        )


# --- Part B: evaluate --------------------------------------------------------------------


def truth_value(impl, formula, model):
    got = run(impl, "evaluate", formula, dict(model))
    if not isinstance(got, bool):
        pytest.fail(f"evaluate returned {got!r}: it must return True or False", pytrace=False)
    return got


def test_evaluate_examples(impl):
    p, q, r = Symbol("P"), Symbol("Q"), Symbol("R")
    cases = [p, Not(p), And(p, q), And(p, q, r), Or(p, q), Or(p, q, r), Implies(p, q),
             Iff(p, q), parse("~(P & ~Q) | (Q => R)"), parse("(P <=> Q) & ~R")]  # fmt: skip
    rng = random.Random(0)
    cases += [random_formula(["A", "B", "C", "D"], 4, rng) for _ in range(150)]
    for formula in cases:
        names = sorted(symbols(formula))
        for k in range(2 ** len(names)):
            model = {n: bool(k >> i & 1) for i, n in enumerate(names)}
            got = truth_value(impl, formula, model)
            expected = course_evaluate(formula, model)
            if got != expected:
                pytest.fail(
                    f"evaluate({formula}) in the model {model} returned {got}, expected "
                    f"{expected}. Remember: an implication is false only when its antecedent "
                    "is true and its consequent false; an equivalence is true when both sides "
                    "have the same value.",
                    pytrace=False,
                )


# --- Part B: describe_cell ---------------------------------------------------------------

HALL = FloodedHall.from_text("R...\n..W.\n...W\n")


def formulas_of(got):
    """The symbols describe_cell's result mentions; a hint when it is not a list of formulas."""
    if not isinstance(got, list) or not got:
        pytest.fail(f"describe_cell returned {got!r}: it must return a list of formulas",
                    pytrace=False)  # fmt: skip
    try:
        mentioned = set().union(*(symbols(f) for f in got))
    except TypeError:
        mentioned = None
    if mentioned is None:
        pytest.fail(f"describe_cell returned {got!r}: every element must be a formula",
                    pytrace=False)  # fmt: skip
    return mentioned


@pytest.mark.parametrize(
    "cell, is_damp, where",
    [
        ((1, 1), False, "a corner"),
        ((1, 2), True, "a cell on the top edge"),
        ((2, 2), True, "a cell in the middle"),
        ((2, 2), False, "a cell in the middle"),
        ((3, 4), False, "the bottom right corner"),
        ((2, 4), True, "a cell on the right edge"),
    ],
)
def test_describe_cell_examples(impl, cell, is_damp, where):
    got = run(impl, "describe_cell", HALL, cell, is_damp)
    mentioned = formulas_of(got)
    expected = conjoin(course_describe(HALL, cell, is_damp))
    allowed = symbols(expected)
    if mentioned - allowed:
        pytest.fail(
            f"describe_cell for {where} {cell} mentions {sorted(mentioned - allowed)}, which "
            "the robot has no reason to talk about. The moisture rule uses only the cell's "
            "neighbours up, down, left and right that lie inside the hall.",
            pytrace=False,
        )
    said = conjoin(got)
    if not equivalent(said, expected):
        state = "damp" if is_damp else "dry"
        percept = damp(cell) if is_damp else Not(damp(cell))
        if not dpll_entails(said, Not(water(cell))):
            missing = f"that there is no water on {cell} itself, where the robot stands"
        elif not dpll_entails(said, percept):
            missing = f"the percept: the cell is {state}"
        else:
            missing = (
                "the whole moisture rule: the cell is damp if and only if (⇔, both ways) water "
                "stands on a neighbour, so a dry cell also tells that no neighbour has water"
            )
        pytest.fail(
            f"describe_cell for {where} {cell} ({state}) does not say {missing}.",
            pytrace=False,
        )


# --- Part B: tt_entails ------------------------------------------------------------------


EVALUATE_PROBES = ["~A", "A & B", "A & B & C", "A | B", "A | B | C", "A => B", "A <=> B"]


def evaluate_first(impl, formulas, user):
    """Point at evaluate when it is wrong, instead of blaming the function that uses it."""
    for formula in [*map(parse, EVALUATE_PROBES), *formulas]:
        names = sorted(symbols(formula))
        for k in range(2 ** len(names)):
            model = {n: bool(k >> i & 1) for i, n in enumerate(names)}
            if truth_value(impl, formula, model) != course_evaluate(formula, model):
                pytest.fail(
                    f"{user} uses your evaluate, and evaluate({formula}) is wrong in the model "
                    f"{model}. Fix evaluate first (test_evaluate_examples).",
                    pytrace=False,
                )


def entails(impl, kb, query, **kwargs):
    got = run(impl, "tt_entails", kb, query, **kwargs)
    if not isinstance(got, bool):
        pytest.fail(f"tt_entails returned {got!r}: it must return True or False", pytrace=False)
    return got


def test_tt_entails_examples(impl):
    cases = [
        ("P", "P | Q", "the query has a symbol the knowledge base does not mention"),
        ("P", "Q", "nothing is known about Q"),
        ("P", "~Q", "nothing is known about Q, so not Q does not follow either"),
        ("(P => Q) & P", "Q", "modus ponens"),
        ("(P => Q) & Q", "P", "the converse does not follow"),
        ("P & ~P", "Q", "an inconsistent knowledge base entails everything"),
        ("(A | B) & ~A", "B", "eliminating one alternative"),
        ("A <=> (B | C)", "~B | A", "an equivalence used one way"),
    ]
    evaluate_first(impl, [parse(f) for kb, query, _ in cases for f in (kb, query)], "tt_entails")
    for kb, query, why in cases:
        expected = dpll_entails(parse(kb), parse(query))
        got = entails(impl, parse(kb), parse(query))
        if got != expected:
            pytest.fail(
                f"tt_entails({kb}, {query}) returned {got}, expected {expected} ({why}). The "
                "query must be true in every model of the knowledge base — in every assignment "
                "to the symbols of both — where the knowledge base is true.",
                pytrace=False,
            )
    rng = random.Random(1)
    for _ in range(150):
        kb, query = random_formula(list("ABCDE"), 3, rng), random_formula(list("ABC"), 2, rng)
        expected, got = dpll_entails(kb, query), entails(impl, kb, query)
        if got != expected:
            pytest.fail(f"tt_entails({kb}, {query}) returned {got}, expected {expected}",
                        pytrace=False)  # fmt: skip


def test_tt_entails_stops_at_a_counter_model(impl):
    names = [f"S{i}" for i in range(22)]
    always_true = conjoin([Or(Symbol(n), Not(Symbol(n))) for n in names])
    everything = conjoin([Symbol(n) for n in names])
    got = entails(
        impl, always_true, everything, budget=200_000,
        hint="This knowledge base has 22 symbols, so 4 194 304 models; already the first or "
        "second model disproves the query. Stop at the first model of the knowledge base "
        "where the query is false, instead of listing or checking all models first.",
    )  # fmt: skip
    if got:
        pytest.fail("a knowledge base that says nothing cannot entail S0 ∧ … ∧ S21",
                    pytrace=False)  # fmt: skip


# --- the robot -----------------------------------------------------------------------------


def test_the_robot_reaches_the_dry_cells(impl):
    hall = FloodedHall.from_text("R.W\n...\n")
    expected = explore(hall, course_describe, dpll_entails)
    evaluate_first(impl, [parse("D12 <=> (W11 | W13 | W22)")], "the robot (through tt_entails)")
    run(impl, "tt_entails", parse("P"), parse("P"))  # a short traced call first
    formulas_of(run(impl, "describe_cell", hall, (1, 1), False))
    got = explore(hall, impl.describe_cell, impl.tt_entails)
    if got.stopped == "drove into water":
        pytest.fail(
            f"the robot drove into water at {got.visited[-1]}: your functions proved a wet cell "
            "safe. Check describe_cell (both directions of the moisture rule) and tt_entails.",
            pytrace=False,
        )
    if set(got.visited) != set(expected.visited) or got.water_found != expected.water_found:
        pytest.fail(
            f"with your functions the robot visited {sorted(got.visited)} and located water at "
            f"{got.water_found}; the course's robot visits {sorted(expected.visited)} and "
            f"locates water at {expected.water_found}",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
