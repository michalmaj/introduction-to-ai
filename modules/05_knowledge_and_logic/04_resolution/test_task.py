"""Self-check for lesson 5.4: resolution.

Run from the repository root:

    uv run pytest modules/05_knowledge_and_logic/04_resolution

Your CNF is checked by equivalence and your proof step by step, so any correct answer
passes. resolve is compared with the course's version (a resolvent with a pair like A
and ~A may be kept or left out). pl_resolution is compared with a second method (DPLL)
on hand-made and random knowledge bases, and the robot explores a small hall with it.
"""

import random
import re

import pytest

from introai.logic.cnf import clause_formula, clauses_formula, negate
from introai.logic.examples import LOGIC_EXAMPLES
from introai.logic.formula import And, equivalent, parse, random_formula
from introai.logic.hall import FloodedHall
from introai.logic.reference import describe_cell as course_describe
from introai.logic.reference import dpll_entails, explore
from introai.logic.reference import resolve as course_resolve
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 3_000_000  # lines executed in task.py during one call
PL_BUDGET = 10_000_000  # for pl_resolution: saturation is slow, more so with tautologies
LITERAL = re.compile(r"~?[A-Za-z_][A-Za-z0-9_]*\Z")


def run(impl, name, *args, budget=STEP_BUDGET, hint=""):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, budget):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except TypeError as error:
        if "unhashable" not in str(error):
            raise
        failure = (
            f"{name} raised TypeError: {error}. A clause that goes into a set must be a "
            "frozenset: write frozenset(...) instead of a set."
        )
    except RecursionError:
        failure = f"{name} recursed too deeply."
    except StepBudgetExceeded:
        failure = f"{name} ran for too long. {hint or 'Is there a loop that never ends?'}"
    pytest.fail(failure, pytrace=False)


def tautology(clause) -> bool:
    return any(negate(lit) in clause for lit in clause)


def show(clause) -> str:
    return "{" + ", ".join(sorted(clause)) + "}"


# --- Part A -----------------------------------------------------------------------------


def literal_sets(name, given):
    if given is None:
        pytest.fail(f"Part A: fill in {name}", pytrace=False)
    if not isinstance(given, list) or not all(isinstance(c, (set, frozenset)) for c in given):
        pytest.fail(f"Part A: {name} is a list of sets of literals", pytrace=False)
    for clause in given:
        bad = [lit for lit in clause if not isinstance(lit, str) or not LITERAL.match(lit)]
        if bad:
            pytest.fail(f'Part A: {bad[0]!r} is not a literal; write "P" or "~P"', pytrace=False)
    return [frozenset(c) for c in given]


def test_part_a_cnf(impl):
    clauses = literal_sets("CNF", impl.CNF)
    if not clauses or any(not c for c in clauses):
        pytest.fail("Part A: CNF needs at least one clause, and no clause is empty",
                    pytrace=False)  # fmt: skip
    formula = LOGIC_EXAMPLES["cnf_exercise"]().formula
    extra = {lit.lstrip("~") for c in clauses for lit in c} - {"P", "Q", "R"}
    if extra:
        pytest.fail(f"Part A: CNF mentions {sorted(extra)}; the formula has only P, Q and R",
                    pytrace=False)  # fmt: skip
    if not equivalent(clauses_formula(set(clauses)), formula):
        pytest.fail(
            "Part A: the clauses in CNF are not equivalent to (P ⇒ Q) ⇔ R yet: in some row "
            "of the truth table they differ. Go through the four steps again; in the last "
            "one, (A ∧ B) ∨ C becomes (A ∨ C) ∧ (B ∨ C).",
            pytrace=False,
        )


def test_part_a_proof(impl):
    given = impl.PROOF
    if given is None:
        pytest.fail("Part A: fill in PROOF", pytrace=False)
    if not isinstance(given, list) or not given:
        pytest.fail("Part A: PROOF is a list of steps (i, j, resolvent)", pytrace=False)
    known = list(LOGIC_EXAMPLES["resolution_exercise"]().clauses)
    first = len(known) + 1
    for k, step in enumerate(given):
        number = first + k
        if not (isinstance(step, tuple) and len(step) == 3):
            pytest.fail(f"Part A: step {k + 1} of PROOF is not a tuple (i, j, resolvent)",
                        pytrace=False)  # fmt: skip
        i, j, resolvent = step
        if isinstance(resolvent, dict) and not resolvent:
            pytest.fail(
                f"Part A: step {k + 1} of PROOF writes {{}}, which is an empty dict, not an "
                "empty set. Write the empty clause as set().",
                pytrace=False,
            )
        (resolvent,) = literal_sets("each resolvent in PROOF", [resolvent])
        if not all(isinstance(n, int) and 1 <= n < number for n in (i, j)) or i == j:
            pytest.fail(
                f"Part A: step {k + 1} of PROOF (clause {number}) may use two different "
                f"clauses numbered 1 to {number - 1}",
                pytrace=False,
            )
        c1, c2 = known[i - 1], known[j - 1]
        possible = {
            frozenset((c1 - {lit}) | (c2 - {negate(lit)})) for lit in c1 if negate(lit) in c2
        }
        if resolvent not in possible:
            pytest.fail(
                f"Part A: step {k + 1} of PROOF (clause {number}) is not a resolvent of clauses "
                f"{i} and {j}. Remove one literal from one clause and its negation from the "
                "other, and keep all the other literals of both.",
                pytrace=False,
            )
        known.append(resolvent)
    if known[-1]:
        pytest.fail("Part A: PROOF must end with the empty clause set()", pytrace=False)


# --- Part B: resolve ---------------------------------------------------------------------


def resolvents(impl, c1, c2):
    got = run(impl, "resolve", frozenset(c1), frozenset(c2))
    if not isinstance(got, (set, frozenset, list)) or not all(
        isinstance(c, (set, frozenset)) for c in got
    ):
        pytest.fail(f"resolve returned {got!r}: it must return a set of frozensets",
                    pytrace=False)  # fmt: skip
    return {frozenset(c) for c in got}


RESOLVE_CASES = [
    ({"~D11", "W12", "W21"}, {"D11"}, "the worked example"),
    ({"W21"}, {"~W21"}, "two opposite literals give the empty clause"),
    ({"A", "~B"}, {"B", "C"}, "one complementary pair"),
    ({"B", "C"}, {"A", "~B"}, "the pair with the negation in the first clause"),
    ({"~P"}, {"P", "Q"}, "unit resolution"),
    ({"P", "Q", "R"}, {"~Q", "S"}, "a longer clause"),
    ({"A", "B"}, {"A", "C"}, "no complementary pair"),
    ({"A", "B"}, {"~A", "~B"}, "two complementary pairs"),
    ({"A", "~B", "C"}, {"B", "~C"}, "two complementary pairs"),
    ({"A", "B"}, {"~A", "B"}, "a literal in both clauses"),
]


def test_resolve_examples(impl):
    for c1, c2, why in RESOLVE_CASES:
        got = {c for c in resolvents(impl, c1, c2) if not tautology(c)}
        expected = course_resolve(frozenset(c1), frozenset(c2))
        if got == expected:
            continue
        hint = (
            "Each resolvent removes ONE complementary pair. With two pairs, removing both at "
            "once would give a clause that does not follow."
            if why == "two complementary pairs"
            else "A resolvent keeps every literal of both clauses except the pair: the literal "
            "from one clause and its negation from the other."
        )
        listed = ", ".join(show(c) for c in sorted(expected, key=sorted)) or "none"
        pytest.fail(
            f"resolve({show(c1)}, {show(c2)}) ({why}) gave "
            f"{', '.join(show(c) for c in sorted(got, key=sorted)) or 'nothing'}; expected "
            f"{listed} (resolvents with a pair like A and ~A do not count). {hint}",
            pytrace=False,
        )


def random_clause(rng):
    names = rng.sample(["A", "B", "C", "D"], rng.randint(1, 3))
    return {n if rng.random() < 0.5 else "~" + n for n in names}


def test_resolve_is_sound(impl):
    rng = random.Random(2)
    for _ in range(300):
        c1, c2 = random_clause(rng), random_clause(rng)
        premises = And(clause_formula(frozenset(c1)), clause_formula(frozenset(c2)))
        for resolvent in resolvents(impl, c1, c2):
            # the empty clause follows only from clauses that contradict each other
            conclusion = clause_formula(resolvent) if resolvent else parse("Z & ~Z")
            if not dpll_entails(premises, conclusion):
                pytest.fail(
                    f"resolve({show(c1)}, {show(c2)}) gave {show(resolvent)}, which does not "
                    "follow from the two clauses: some model makes both clauses true and it "
                    "false. Resolve on one complementary pair at a time.",
                    pytrace=False,
                )


# --- Part B: pl_resolution ---------------------------------------------------------------


def resolve_first(impl):
    """Point at resolve when it is wrong, instead of blaming pl_resolution."""
    for c1, c2, _ in RESOLVE_CASES:
        got = {c for c in resolvents(impl, c1, c2) if not tautology(c)}
        if got != course_resolve(frozenset(c1), frozenset(c2)):
            pytest.fail(
                f"pl_resolution uses your resolve, and resolve({show(c1)}, {show(c2)}) is "
                "wrong. Fix resolve first (test_resolve_examples).",
                pytrace=False,
            )


LOOP_HINT = (
    "Either it never stops, or it is very slow. When the query does not follow, the last "
    "rounds still produce resolvents, but only old ones: stop after a round that adds no "
    "clause that was not there before. To be faster, resolve each pair of clauses once "
    "(itertools.combinations) and leave out resolvents with a pair like A and ~A."
)


def entails(impl, kb, query, budget=PL_BUDGET, hint=LOOP_HINT):
    got = run(impl, "pl_resolution", kb, query, budget=budget, hint=hint)
    if not isinstance(got, bool):
        pytest.fail(f"pl_resolution returned {got!r}: it must return True or False",
                    pytrace=False)  # fmt: skip
    return got


HALL_KB = "~W11 & ~W22 & D12 & (D12 <=> (W11 | W13 | W22)) & ~D21 & (D21 <=> (W11 | W22 | W31))"
CASES = [
    ("~D11 & (D11 <=> (W12 | W21))", "~W21", "the worked example"),
    ("D11 & (D11 <=> (W12 | W21))", "W21", "water on one of two cells, but not known which"),
    (HALL_KB, "W13", "the exercise: a proof of several steps"),
    ("(A | B) & (A => C) & (B => C)", "C", "a proof by cases"),
    ("(A | B) & ~A", "B", "eliminating one alternative"),
    ("A => B", "B => A", "the converse does not follow"),
    ("P & ~P", "Q", "an inconsistent knowledge base entails everything"),
    ("P", "Q", "nothing is known about Q"),
    ("P", "Q | ~Q", "a query true in every model"),
]


def test_pl_resolution_examples(impl):
    resolve_first(impl)
    for kb, query, why in CASES:
        expected = dpll_entails(parse(kb), parse(query))
        got = entails(impl, parse(kb), parse(query))
        if got != expected:
            pytest.fail(
                f"pl_resolution({kb}, {query}) returned {got}, expected {expected} ({why}). "
                "Start from the clauses of KB ∧ ¬query, add resolvents round after round, and "
                "answer True only when the empty clause appears.",
                pytrace=False,
            )
    rng = random.Random(3)
    for _ in range(120):
        kb, query = random_formula(list("ABCD"), 2, rng), random_formula(list("ABC"), 2, rng)
        expected, got = dpll_entails(kb, query), entails(impl, kb, query)
        if got != expected:
            pytest.fail(f"pl_resolution({kb}, {query}) returned {got}, expected {expected}",
                        pytrace=False)  # fmt: skip


def test_pl_resolution_terminates(impl):
    resolve_first(impl)
    for kb, query in [
        ("D11 & (D11 <=> (W12 | W21))", "W21"),
        ("P", "Q"),
        ("D12 & (D12 <=> (W11 | W13 | W22))", "W13"),
        ("~D11 & (D11 <=> (W12 | W21)) & D12 & (D12 <=> (W11 | W13 | W22))", "W13"),
    ]:
        if entails(impl, parse(kb), parse(query)):
            pytest.fail(f"pl_resolution({kb}, {query}) returned True, but {query} does not "
                        "follow", pytrace=False)  # fmt: skip


# --- the robot -----------------------------------------------------------------------------


def test_the_robot_moves_with_resolution(impl):
    hall = FloodedHall.from_text("R.\n.W\n")
    expected = explore(hall, course_describe, dpll_entails)
    resolve_first(impl)
    run(impl, "pl_resolution", parse("P"), parse("P"))  # a short traced call first
    got = explore(hall, course_describe, lambda kb, query: entails(impl, kb, query))
    if got.stopped == "drove into water":
        pytest.fail(
            f"the robot drove into water at {got.visited[-1]}: your pl_resolution proved a wet "
            "cell safe.",
            pytrace=False,
        )
    if set(got.visited) != set(expected.visited) or got.water_found != expected.water_found:
        pytest.fail(
            f"with your pl_resolution the robot visited {sorted(got.visited)} and located "
            f"water at {got.water_found}; the course's robot visits {sorted(expected.visited)} "
            f"and locates water at {expected.water_found}",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
