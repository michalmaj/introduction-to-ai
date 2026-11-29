"""Self-check for lesson 3.5: backtracking with heuristics and forward checking.

Run from the repository root:

    uv run pytest modules/03_games_and_csp/05_backtracking

Each of your three helpers is checked on its own, on small problems where the right
choice is known. Then your search must solve the map, the queens, a sudoku and a
delivery day, prove that two problems have no solution, and stay within a budget of
constraint checks on 20 queens and a harder sudoku.
"""

import pytest

from introai.csp import CSP, Constraint
from introai.csp import reference as ref
from introai.csp.examples import fc_exercise, map_colouring, n_queens
from introai.csp.schedule import DAYS_DIR, DeliveryDay
from introai.csp.sudoku import SUDOKU_PUZZLES, sudoku
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget
from introai.testing.csp import describe_domain_difference
from introai.trace import TraceLimitExceeded, record

LIMIT = 300_000  # constraint checks during one search
STEP_BUDGET = 50_000_000  # lines executed in task.py during one call


def run(impl, what: str, function, *args, limit=LIMIT, hint: str = ""):
    """Call one of the student's functions under a check limit and a step budget."""
    failure = None
    try:
        with (
            record(limit, {"check"}, keep=False) as trace,
            step_budget(impl.__file__, STEP_BUDGET),
        ):
            result = function(*args)
    except NotImplementedError:
        failure = f"{what} is not written yet"
    except TraceLimitExceeded:
        failure = f"{what} made more than {limit:,} constraint checks. {hint}"
    except RecursionError:
        failure = f"{what} recursed too deeply — does each call assign one more variable?"
    except StepBudgetExceeded:
        failure = f"{what} ran for too long — is there a loop that never ends?"
    except Exception as error:  # the student's code may fail in any way
        failure = f"{what} raised {type(error).__name__}: {error}"
    if failure:
        pytest.fail(failure, pytrace=False)
    return result, trace.count("check")


# --- Part A: MRV and forward checking by hand ------------------------------------------


def exercise_after_mrv():
    csp, assignment, domains = fc_exercise()
    var = ref.mrv(csp, assignment, domains)
    after = ref.forward_check(csp, var, "blue", {**assignment, var: "blue"}, domains)
    unassigned = [n for n in csp.neighbours(var) if n not in assignment]
    return var, {n: set(after[n]) for n in unassigned}


def test_part_a_mrv_choice(impl):
    # pytrace=False: no traceback, so pytest cannot print `expected`. Never reveal it.
    choice = impl.MRV_CHOICE
    if choice is None:
        pytest.fail("Part A: fill in MRV_CHOICE in task.py", pytrace=False)
    csp, assignment, _ = fc_exercise()
    if choice not in csp.variables or choice in assignment:
        pytest.fail(
            'Part A: MRV_CHOICE must be the code of an unassigned voivodeship, e.g. "DS"',
            pytrace=False,
        )
    var, _ = exercise_after_mrv()
    if choice != var:
        pytest.fail(
            "Part A: MRV_CHOICE is not right yet. Run forward checking after both given "
            "colours, find the smallest remaining domains, and if several voivodeships tie, "
            "count their UNASSIGNED neighbours.",
            pytrace=False,
        )


def test_part_a_domains_after_fc(impl):
    answer = impl.DOMAINS_AFTER_FC
    if answer is None:
        pytest.fail("Part A: fill in DOMAINS_AFTER_FC in task.py", pytrace=False)
    if not isinstance(answer, dict) or not all(isinstance(v, set) for v in answer.values()):
        pytest.fail(
            "Part A: DOMAINS_AFTER_FC must be a dict {code: set of colours}, e.g. "
            '{"DS": {"red", "green"}}',
            pytrace=False,
        )
    _, expected = exercise_after_mrv()
    if set(answer) != set(expected):
        pytest.fail(
            f"Part A: DOMAINS_AFTER_FC should have one entry for each unassigned neighbour of "
            f"the voivodeship in MRV_CHOICE; you have {len(answer)} entries, it has "
            f"{len(expected)} such neighbours.",
            pytrace=False,
        )
    wrong = sum(answer[v] != expected[v] for v in expected)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the {len(expected)} domains in DOMAINS_AFTER_FC are not right "
            "yet. Start from the domains after the two given colours, not from all three.",
            pytrace=False,
        )


# --- Part B: choosing a variable -------------------------------------------------------


def ne(a, b):
    return a != b


def chain_csp(domains: dict, pairs: list[tuple[str, str]], order: str) -> CSP:
    return CSP(order, domains, [Constraint(pair, ne) for pair in pairs])


def test_mrv_picks_the_smallest_domain(impl):
    csp = chain_csp({v: (1, 2, 3) for v in "ABCD"}, [("A", "B"), ("B", "C"), ("C", "D")], "ABCD")
    domains = dict(csp.domains, C=(1, 2), D=(1,))
    got, _ = run(
        impl, "select_unassigned_variable", impl.select_unassigned_variable, csp, {}, domains
    )
    if got != "D":
        pytest.fail(
            f"select_unassigned_variable chose {got!r}, but D has only 1 value left in the "
            "current domains (A 3, B 3, C 2). Use domains[var], not csp.domains[var].",
            pytrace=False,
        )
    got, _ = run(
        impl, "select_unassigned_variable", impl.select_unassigned_variable, csp, {"D": 1}, domains
    )
    if got != "C":
        pytest.fail(
            f"with D assigned, select_unassigned_variable chose {got!r}, but C is the "
            "unassigned variable with the fewest values (2). Skip assigned variables.",
            pytrace=False,
        )


def test_mrv_breaks_ties_by_unassigned_neighbours(impl):
    # A has 3 neighbours, but B and C are assigned; E has 2 neighbours, both unassigned.
    csp = chain_csp(
        {"A": (1, 2), "B": (1, 2, 3), "C": (1, 2, 3), "D": (1, 2, 3), "E": (1, 2), "F": (1, 2, 3)},
        [("A", "B"), ("A", "C"), ("A", "D"), ("E", "D"), ("E", "F")],
        "ABCDEF",
    )
    got, _ = run(
        impl,
        "select_unassigned_variable",
        impl.select_unassigned_variable,
        csp,
        {"B": 3, "C": 3},
        dict(csp.domains),
    )
    if got != "E":
        pytest.fail(
            f"select_unassigned_variable chose {got!r}. A and E both have 2 values left, so "
            "the tie goes to the one with more UNASSIGNED neighbours: A has 3 neighbours but "
            "only D is unassigned, while E has 2 unassigned neighbours (D and F).",
            pytrace=False,
        )


def test_mrv_breaks_remaining_ties_by_order(impl):
    csp = chain_csp({"P": (1, 2), "Q": (1, 2), "R": (1, 2)}, [("Q", "R"), ("P", "R")], "QPR")
    domains = {"P": (1, 2), "Q": (1, 2), "R": (1, 2, 3)}  # given in a different order
    got, _ = run(
        impl, "select_unassigned_variable", impl.select_unassigned_variable, csp, {}, domains
    )
    if got != "Q":
        pytest.fail(
            f"select_unassigned_variable chose {got!r}. P and Q tie on domain size and "
            "unassigned neighbours, so the one that comes first in csp.variables wins: "
            "csp.variables is ('Q', 'P', 'R'). Go through csp.variables, not the domains.",
            pytrace=False,
        )


# --- Part B: ordering values -----------------------------------------------------------


def lcv_csp():
    """X's value "a" rules out 1 value of Y and 4 of Z, "b" rules out 2 values of Y."""
    return CSP(
        "XYZ",
        {"X": ("b", "a"), "Y": (1, 2, 3), "Z": (0, 1, 2, 3, 4)},
        [
            Constraint(("X", "Y"), lambda x, y: not (y == 1 or (x == "b" and y == 2))),
            Constraint(("X", "Z"), lambda x, z: x != "a" or z == 0),
        ],
    )


def test_lcv_orders_values_by_how_much_they_rule_out(impl):
    csp = lcv_csp()
    domains = dict(csp.domains)
    got, _ = run(impl, "order_domain_values", impl.order_domain_values, csp, "X", {}, domains)
    if list(got) != ["a", "b"] and list(got) != ["b", "a"]:
        pytest.fail(
            f"order_domain_values must return every value of X once, got {got!r}",
            pytrace=False,
        )
    if list(got) != ["b", "a"]:
        pytest.fail(
            "with Y and Z unassigned, X = 'a' rules out 5 values (1 of Y, 4 of Z) and "
            "X = 'b' rules out 2 (of Y), so LCV puts 'b' first: the least constraining value "
            f"first. You returned {list(got)!r}.",
            pytrace=False,
        )
    got, _ = run(impl, "order_domain_values", impl.order_domain_values, csp, "X", {"Z": 0}, domains)
    if list(got) != ["a", "b"]:
        pytest.fail(
            "with Z already assigned, only Y counts: X = 'a' rules out 1 value of Y and "
            f"X = 'b' 2, so the order is ['a', 'b']. You returned {list(got)!r}. Count only "
            "the UNASSIGNED neighbours.",
            pytrace=False,
        )


def test_lcv_keeps_the_domain_order_on_ties(impl):
    csp = CSP("XY", {"X": (3, 1, 2), "Y": (7, 8)}, [Constraint(("X", "Y"), ne)])
    got, _ = run(
        impl, "order_domain_values", impl.order_domain_values, csp, "X", {}, dict(csp.domains)
    )
    if list(got) != [3, 1, 2]:
        pytest.fail(
            "no value of X rules out anything in Y, so every value has cost 0 and they keep "
            f"their order in domains['X'], (3, 1, 2). You returned {list(got)!r}: sort by the "
            "cost only (Python's sort is stable).",
            pytrace=False,
        )


# --- Part B: forward checking ----------------------------------------------------------


def test_forward_check_removes_exactly_the_inconsistent_values(impl):
    csp = map_colouring(3)
    assignment = {"LD": "green"}
    domains = ref.forward_check(csp, "LD", "green", assignment, dict(csp.domains))
    assignment["WP"] = "red"
    got, _ = run(
        impl, "forward_check", impl.forward_check, csp, "WP", "red", assignment, dict(domains)
    )
    expected = ref.forward_check(csp, "WP", "red", assignment, domains)
    if not isinstance(got, dict):
        pytest.fail(
            f"forward_check must return the new domains as a dict, got {got!r}", pytrace=False
        )
    unassigned = [v for v in csp.variables if v not in assignment]
    problem = describe_domain_difference(
        {v: expected[v] for v in unassigned}, {v: got.get(v, ()) for v in unassigned}
    )
    if problem:
        pytest.fail(
            f"after LD = green and then WP = red on the 3-colour map, {problem}. Remove from "
            "each UNASSIGNED neighbour of WP the colours that clash with red, and leave every "
            "other unassigned variable as it was.",
            pytrace=False,
        )
    if set(got.get("WP", ())) not in ({"red"}, set(domains["WP"])):
        pytest.fail(
            f"forward_check left WP with {got.get('WP')!r}: the assigned variable keeps either "
            "only its value or its old domain",
            pytrace=False,
        )
    if set(got.get("LD", ())) != set(domains["LD"]):
        pytest.fail(
            "forward_check changed the domain of LD, which is already assigned: prune only "
            "unassigned neighbours",
            pytrace=False,
        )


def test_forward_check_reports_a_wipeout(impl):
    csp = map_colouring(3)
    domains = dict(csp.domains, LD=("red",))
    got, _ = run(
        impl, "forward_check", impl.forward_check, csp, "WP", "red", {"WP": "red"}, domains
    )
    if got is not None:
        pytest.fail(
            "LD has only red left, so WP = red empties its domain: forward_check must return "
            f"None (a wipeout), but it returned {type(got).__name__}. Check each pruned domain "
            "and return None as soon as one is empty.",
            pytrace=False,
        )


def test_forward_check_leaves_its_argument_unchanged(impl):
    csp = map_colouring(3)
    domains = dict(csp.domains)
    before = dict(domains)
    got, _ = run(
        impl, "forward_check", impl.forward_check, csp, "WP", "red", {"WP": "red"}, domains
    )
    if domains != before:
        changed = next(v for v in before if domains.get(v) != before[v])
        pytest.fail(
            f"forward_check changed the domains it was given (for example {changed}). The "
            "search needs the old domains again when it backtracks: build a new dict, e.g. "
            "new = dict(domains), and change that.",
            pytrace=False,
        )
    if got is domains:
        pytest.fail(
            "forward_check returned the same dict it was given; return a new one", pytrace=False
        )


# --- Part B: the search ----------------------------------------------------------------


def day(name: str):
    from introai.csp.reference import delivery_csp

    return delivery_csp(DeliveryDay.from_file(DAYS_DIR / f"{name}.toml"))


SOLVABLE = {
    "map_4": lambda: map_colouring(4),
    "queens_8": lambda: n_queens(8),
    "sudoku_easy": lambda: sudoku(SUDOKU_PUZZLES["easy"]),
    "day_small": lambda: day("small"),
}
UNSOLVABLE = {"map_3": lambda: map_colouring(3), "day_overbooked": lambda: day("overbooked")}


@pytest.mark.parametrize("name", list(SOLVABLE))
def test_backtracking_finds_a_solution(impl, name):
    csp = SOLVABLE[name]()
    found, _ = run(
        impl,
        "backtracking_search",
        impl.backtracking_search,
        csp,
        hint="Does the search use MRV, LCV and forward checking?",
    )
    if found is None:
        pytest.fail(
            f"backtracking_search returned None for {name}, which has a solution. Does it "
            "undo an assignment (and go back to the old domains) after a dead end?",
            pytrace=False,
        )
    if not isinstance(found, dict) or not csp.is_solution(found):
        missing = [v for v in csp.variables if not isinstance(found, dict) or v not in found]
        broken = csp.violated(found) if isinstance(found, dict) else []
        detail = (
            f"{len(missing)} variables are missing"
            if missing
            else f"it breaks {len(broken)} constraints, e.g. between {broken[0].scope}"
            if broken
            else "some value is not in its domain"
        )
        pytest.fail(
            f"backtracking_search returned an assignment for {name} that is not a solution: "
            f"{detail}. Remove the variable from the assignment when its value fails.",
            pytrace=False,
        )


@pytest.mark.parametrize("name", list(UNSOLVABLE))
def test_backtracking_reports_no_solution(impl, name):
    csp = UNSOLVABLE[name]()
    found, _ = run(impl, "backtracking_search", impl.backtracking_search, csp)
    if found is not None:
        valid = isinstance(found, dict) and csp.is_solution(found)
        pytest.fail(
            f"{name} has no solution, but backtracking_search returned "
            f"{'a valid-looking' if valid else 'an invalid'} assignment. Return None when "
            "every value of the chosen variable has failed.",
            pytrace=False,
        )


HARD = {
    "queens_20": lambda: n_queens(20),
    "sudoku_medium": lambda: sudoku(SUDOKU_PUZZLES["medium"]),
}


@pytest.mark.parametrize("name", list(HARD))
def test_backtracking_needs_few_checks(impl, name):
    csp = HARD[name]()
    found, _ = run(
        impl,
        "backtracking_search",
        impl.backtracking_search,
        csp,
        hint=(
            f"On {name} the reference search with MRV, LCV and forward checking needs "
            f"{'31,157' if name == 'queens_20' else '8,397'}; without forward checking it "
            "makes millions. Does the search continue with the domains forward_check "
            "returned, and does select_unassigned_variable read those domains?"
        ),
    )
    if found is None:
        pytest.fail(
            f"backtracking_search returned None for {name}, which has a solution. Does it "
            "undo an assignment (and go back to the old domains) after a dead end?",
            pytrace=False,
        )
    if not isinstance(found, dict) or not csp.is_solution(found):
        pytest.fail(f"backtracking_search returned a wrong solution for {name}", pytrace=False)


def test_task_does_not_import_reference_search(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the search and its helpers yourself instead of "
        "importing the course's reference versions"
    )
