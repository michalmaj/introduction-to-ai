"""Self-check for lesson 3.6: constraint propagation with AC-3.

Run from the repository root:

    uv run pytest modules/03_games_and_csp/06_ac3

`revise` is checked on single arcs. `ac3` is compared with the course's reference
on five problems: arc consistency has exactly one result, whatever order the arcs
are taken in, so your domains must match it exactly.
"""

import operator

import pytest

from introai.csp import CSP, Constraint
from introai.csp import reference as ref
from introai.csp.examples import ac3_exercise, ac3_worked, map_colouring, n_queens
from introai.csp.schedule import DAYS_DIR, DeliveryDay
from introai.csp.sudoku import SUDOKU_PUZZLES, sudoku
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget
from introai.testing.csp import describe_domain_difference, domains_as_sets
from introai.trace import TraceLimitExceeded, record

LIMIT = 2_000_000  # constraint checks during one call
STEP_BUDGET = 50_000_000  # lines executed in task.py during one call


def run(impl, what: str, function, *args):
    """Call one of the student's functions under a check limit and a step budget."""
    failure = None
    try:
        with record(LIMIT, {"check"}, keep=False), step_budget(impl.__file__, STEP_BUDGET):
            return function(*args)
    except NotImplementedError:
        failure = f"{what} is not written yet"
    except TraceLimitExceeded:
        failure = (
            f"{what} made more than {LIMIT:,} constraint checks — does it keep putting arcs "
            "back on the queue that are already there, or revise arcs whose domains did not "
            "change?"
        )
    except StepBudgetExceeded:
        failure = f"{what} ran for too long — does the queue ever become empty?"
    except Exception as error:  # the student's code may fail in any way
        failure = f"{what} raised {type(error).__name__}: {error}"
    pytest.fail(failure, pytrace=False)


def day(name: str):
    return ref.delivery_csp(DeliveryDay.from_file(DAYS_DIR / f"{name}.toml"))


# --- Part A: AC-3 by hand --------------------------------------------------------------


def test_part_a_domains(impl):
    # pytrace=False: no traceback, so pytest cannot print `expected`. Never reveal it.
    answer = impl.AC3_DOMAINS
    if answer is None:
        pytest.fail("Part A: fill in AC3_DOMAINS in task.py", pytrace=False)
    if (
        not isinstance(answer, dict)
        or set(answer) != {"A", "B", "C", "D"}
        or not all(isinstance(v, set) for v in answer.values())
    ):
        pytest.fail(
            'Part A: AC3_DOMAINS must be a dict with a set for each of "A", "B", "C" and '
            '"D", e.g. {"A": {1, 2}, ...}',
            pytrace=False,
        )
    expected = domains_as_sets(ref.ac3(ac3_exercise()))
    wrong = sum(answer[v] != expected[v] for v in expected)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 4 domains in AC3_DOMAINS are not right yet. After each "
            "change of a domain, put the arcs that point at that variable back on the queue: "
            "a domain can shrink more than once.",
            pytrace=False,
        )


# --- Part B: revise --------------------------------------------------------------------


def test_revise_removes_values_without_support(impl):
    csp = ac3_worked()
    domains = {"X": (1, 2, 3), "Y": (1, 2, 3), "Z": (1, 2, 3)}
    run(impl, "revise", impl.revise, csp, domains, "X", "Y")
    if set(domains["X"]) != {1, 2}:
        pytest.fail(
            f"revise(X, Y) with X < Y and Y in {{1, 2, 3}} should leave X with {{1, 2}}: only "
            f"3 has no larger Y. It left {domains['X']!r}. Keep a value of X when at least "
            "ONE value of Y goes with it.",
            pytrace=False,
        )
    domains = {"X": (1, 2, 3), "Y": (2,), "Z": (1, 2, 3)}
    run(impl, "revise", impl.revise, csp, domains, "Y", "Z")
    run(impl, "revise", impl.revise, csp, domains, "Z", "Y")
    if set(domains["Z"]) != {3} or set(domains["Y"]) != {2}:
        pytest.fail(
            f"with Y = 2 and Y < Z, revise(Z, Y) should leave Z with {{3}}, and revise(Y, Z) "
            f"should keep Y = 2; got Y {domains['Y']!r}, Z {domains['Z']!r}",
            pytrace=False,
        )


def test_revise_reports_whether_it_changed_anything(impl):
    csp = ac3_worked()
    domains = {"X": (1, 2, 3), "Y": (1, 2, 3), "Z": (1, 2, 3)}
    changed = run(impl, "revise", impl.revise, csp, domains, "X", "Y")
    if changed is not True:
        pytest.fail(
            f"revise removed a value but returned {changed!r} instead of True", pytrace=False
        )
    changed = run(impl, "revise", impl.revise, csp, domains, "X", "Y")
    if changed is not False:
        pytest.fail(
            f"revise(X, Y) a second time removes nothing, but returned {changed!r} instead of "
            "False",
            pytrace=False,
        )
    if set(domains["X"]) != {1, 2}:
        pytest.fail("revise changed a domain although every value had support", pytrace=False)


# --- Part B: AC-3 ----------------------------------------------------------------------

PROBLEMS = {
    "ac3_worked": ac3_worked,
    "map_3": lambda: map_colouring(3),
    "day_small": lambda: day("small"),
    "day_peak": lambda: day("peak"),
    "sudoku_medium": lambda: sudoku(SUDOKU_PUZZLES["medium"]),
}


@pytest.mark.parametrize("name", list(PROBLEMS))
def test_ac3_domains(impl, name):
    csp = PROBLEMS[name]()
    got = run(impl, "ac3", impl.ac3, csp)
    expected = ref.ac3(csp)
    if got is None:
        pytest.fail(
            f"ac3 returned None on {name}, but no domain becomes empty there", pytrace=False
        )
    if not isinstance(got, dict):
        pytest.fail(f"ac3 must return a dict of domains, got {type(got).__name__}", pytrace=False)
    problem = describe_domain_difference(expected, got)
    if problem:
        removed = sum(len(csp.domains[v]) for v in csp.variables) - sum(
            len(expected[v]) for v in csp.variables
        )
        pytest.fail(
            f"on {name} AC-3 should remove {removed} values in total, but {problem}. If a value "
            "is left that should go, are arcs put back on the queue after a domain shrinks, "
            "pointing AT the changed variable, (z, x)? Did the queue start with every arc in "
            "BOTH directions?",
            pytrace=False,
        )


def test_ac3_solves_an_easy_sudoku(impl):
    csp = sudoku(SUDOKU_PUZZLES["easy"])
    got = run(impl, "ac3", impl.ac3, csp)
    if not isinstance(got, dict) or not all(len(got.get(c, ())) == 1 for c in csp.variables):
        left = (
            0 if not isinstance(got, dict) else sum(len(got.get(c, ())) != 1 for c in csp.variables)
        )
        pytest.fail(
            f"AC-3 alone solves the 'easy' sudoku: every cell ends with one digit. Yours left "
            f"{left} cells undecided.",
            pytrace=False,
        )
    solution = {cell: next(iter(got[cell])) for cell in csp.variables}
    if not csp.is_solution(solution):
        broken = csp.violated(solution)
        pytest.fail(
            "every cell has one digit left, but the grid breaks the rules, e.g. between "
            f"{broken[0].scope if broken else 'a cell and its domain'}: a value was kept "
            "without support. Check that revise keeps a value only when some value of the "
            "neighbour goes with it.",
            pytrace=False,
        )


def test_ac3_detects_a_wipeout(impl):
    csp = CSP(
        "XY",
        {"X": (1, 2), "Y": (1, 2)},
        [Constraint(("X", "Y"), operator.lt), Constraint(("Y", "X"), operator.lt)],
    )
    got = run(impl, "ac3", impl.ac3, csp)
    if got is not None:
        pytest.fail(
            "with X < Y and Y < X no value survives: AC-3 must return None as soon as a domain "
            f"becomes empty, but it returned {got!r}",
            pytrace=False,
        )
    start = dict(ac3_worked().domains, X=(3,))
    if run(impl, "ac3", impl.ac3, ac3_worked(), start) is not None:
        pytest.fail(
            "with X = 3 and X < Y, Y < Z (all in {1, 2, 3}) the domain of Y becomes empty, so "
            "ac3 must return None",
            pytrace=False,
        )


def test_ac3_leaves_its_argument_unchanged(impl):
    csp = ac3_worked()
    domains = {"X": (1, 2, 3), "Y": (1, 2, 3), "Z": (1, 2, 3)}
    got = run(impl, "ac3", impl.ac3, csp, domains)
    if domains != {"X": (1, 2, 3), "Y": (1, 2, 3), "Z": (1, 2, 3)}:
        pytest.fail(
            "ac3 changed the domains it was given. Copy them first, e.g. "
            "domains = dict(domains), and let revise work on the copy.",
            pytrace=False,
        )
    if got is domains:
        pytest.fail("ac3 returned the same dict it was given; return a copy", pytrace=False)


def test_ac3_from_given_arcs(impl):
    csp = ac3_worked()
    start = {"X": (1, 2, 3), "Y": (1,), "Z": (1, 2, 3)}
    got = run(impl, "ac3", impl.ac3, csp, start, [("Z", "Y")])
    if not isinstance(got, dict) or domains_as_sets(got) != {"X": {1, 2, 3}, "Y": {1}, "Z": {2, 3}}:
        pytest.fail(
            "ac3(csp, domains, [('Z', 'Y')]) must start from that one arc only: Z loses 1, "
            "and no arc points at Z except from Y, so nothing else changes. Use the arcs you "
            f"were given instead of all arcs. Got {got!r}.",
            pytrace=False,
        )
    queens = n_queens(8)
    after = dict(queens.domains) | {0: (0,)}
    arcs = [(n, 0) for n in queens.neighbours(0)]
    got = run(impl, "ac3", impl.ac3, queens, after, arcs)
    expected = ref.ac3(queens, after, arcs)
    assert expected is not None  # placing one queen never empties a domain of 8 queens
    if not isinstance(got, dict) or describe_domain_difference(expected, got):
        detail = "it returned None" if got is None else describe_domain_difference(expected, got)
        pytest.fail(
            "after the queen in column 0 is placed in row 0, AC-3 from the arcs (n, 0) — as "
            f"in MAC — gives different domains than the reference: {detail}",
            pytrace=False,
        )


def test_task_does_not_import_reference_ac3(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write revise and ac3 yourself instead of importing the "
        "course's reference versions"
    )
