"""The reference CSP algorithms, checked against the numbers measured for the plan."""

import pytest

from introai.csp import CSP, Constraint
from introai.csp import reference as ref
from introai.csp.examples import ac3_exercise, ac3_worked, fc_exercise, map_colouring, n_queens
from introai.csp.sudoku import SUDOKU_PUZZLES, sudoku
from introai.trace import TraceLimitExceeded, record

CONFIGS = {
    "plain": {},
    "MRV": {"select": ref.mrv},
    "FC": {"inference": ref.forward_check},
    "MRV+FC": {"select": ref.mrv, "inference": ref.forward_check},
    "MRV+FC+LCV": {"select": ref.mrv, "inference": ref.forward_check, "order": ref.lcv},
    "MRV+MAC": {"select": ref.mrv, "inference": ref.mac},
}
PROBLEMS = {
    "map_4": lambda: map_colouring(4),
    "map_3": lambda: map_colouring(3),
    "queens_8": lambda: n_queens(8),
    "queens_20": lambda: n_queens(20),
    "sudoku_medium": lambda: sudoku(SUDOKU_PUZZLES["medium"]),
    "sudoku_hard": lambda: sudoku(SUDOKU_PUZZLES["hard"]),
}
OVER = "over"  # more than 300,000 checks
# (problem, configuration) -> (assignments, checks), or OVER
MEASURED = {
    ("map_4", "plain"): (62, 510),
    ("map_4", "MRV"): (16, 78),
    ("map_4", "FC"): (42, 239),
    ("map_4", "MRV+FC"): (16, 146),
    ("map_4", "MRV+FC+LCV"): (16, 442),
    ("map_4", "MRV+MAC"): (16, 459),
    ("map_3", "plain"): (3_165, 17_751),
    ("map_3", "MRV"): (702, 3_633),
    ("map_3", "FC"): (363, 2_292),
    ("map_3", "MRV+FC"): (45, 429),
    ("map_3", "MRV+FC+LCV"): (45, 792),
    ("map_3", "MRV+MAC"): (9, 597),
    ("queens_8", "plain"): (113, 2_438),
    ("queens_8", "MRV"): (113, 2_438),
    ("queens_8", "FC"): (88, 1_128),
    ("queens_8", "MRV+FC"): (75, 1_053),
    ("queens_8", "MRV+FC+LCV"): (39, 1_617),
    ("queens_8", "MRV+MAC"): (20, 2_302),
    ("queens_20", "plain"): OVER,
    ("queens_20", "MRV"): OVER,
    ("queens_20", "FC"): (145_151, 4_187_648),
    ("queens_20", "MRV+FC"): (145, 5_973),
    ("queens_20", "MRV+FC+LCV"): (31, 31_157),
    ("queens_20", "MRV+MAC"): (52, 39_766),
    ("sudoku_medium", "MRV"): OVER,
    ("sudoku_medium", "FC"): (32_475, 1_019_360),
    ("sudoku_medium", "MRV+FC"): (106, 4_925),
    ("sudoku_medium", "MRV+FC+LCV"): (98, 8_397),
    ("sudoku_medium", "MRV+MAC"): (83, 40_109),
    ("sudoku_hard", "MRV"): OVER,
    ("sudoku_hard", "MRV+FC"): (1_383, 52_047),
    ("sudoku_hard", "MRV+FC+LCV"): (3_039, 198_160),
    ("sudoku_hard", "MRV+MAC"): (633, 209_045),
}
LIMIT = 300_000


@pytest.mark.parametrize("problem, config", list(MEASURED), ids=[f"{p}-{c}" for p, c in MEASURED])
def test_measured_table(problem, config):
    csp = PROBLEMS[problem]()
    expected = MEASURED[(problem, config)]
    if expected == OVER:
        with pytest.raises(TraceLimitExceeded), record(LIMIT, {"check"}, keep=False):
            ref.backtracking_search(csp, **CONFIGS[config])
        return
    with record(kinds={"assign", "check"}, keep=False) as trace:
        found = ref.backtracking_search(csp, **CONFIGS[config])
    assert (trace.count("assign"), trace.count("check")) == expected
    if problem == "map_3":
        assert found is None
    else:
        assert csp.is_solution(found)


def test_backtracking_emits_assign_events_with_the_pair():
    with record(kinds={"assign"}) as trace:
        ref.backtracking_search(map_colouring(4), select=ref.mrv, inference=ref.forward_check)
    first = trace.events[0].data
    assert first == {"var": "WP", "value": "red"}


def test_mrv_breaks_ties_by_unassigned_neighbours_then_order():
    csp = CSP(
        "ABCD",
        {v: (1, 2) for v in "ABCD"},
        [
            Constraint(("A", "B"), int.__ne__),
            Constraint(("A", "C"), int.__ne__),
            Constraint(("B", "C"), int.__ne__),
            Constraint(("C", "D"), int.__ne__),
        ],
    )
    domains = dict(csp.domains)
    assert ref.mrv(csp, {}, domains) == "C"  # 3 neighbours
    assert ref.mrv(csp, {"C": 1}, domains) == "A"  # A and B have 1 unassigned, A first
    domains["D"] = (1,)
    assert ref.mrv(csp, {}, domains) == "D"
    assert ref.first_unassigned(csp, {"A": 1}, domains) == "B"


def test_lcv_orders_by_values_ruled_out_and_is_stable():
    csp = CSP(
        "XY",
        {"X": (3, 1, 2), "Y": (1, 2, 3)},
        [Constraint(("X", "Y"), lambda x, y: x <= y)],
    )
    assert ref.lcv(csp, "X", {}, dict(csp.domains)) == [1, 2, 3]
    assert ref.domain_order(csp, "X", {}, dict(csp.domains)) == [3, 1, 2]
    tie = CSP("XY", {"X": (2, 1), "Y": (1, 2)}, [Constraint(("X", "Y"), int.__ne__)])
    assert ref.lcv(tie, "X", {}, dict(tie.domains)) == [2, 1]


def test_forward_check_returns_new_domains_or_none():
    csp = map_colouring(3)
    domains = dict(csp.domains)
    new = ref.forward_check(csp, "WP", "red", {"WP": "red"}, domains)
    assert domains == dict(csp.domains)
    assert new["WP"] == ("red",) and new["LD"] == ("green", "blue")
    assert new["MZ"] == ("red", "green", "blue")
    narrowed = dict(domains, LD=("red",))
    assert ref.forward_check(csp, "WP", "red", {"WP": "red"}, narrowed) is None
    assert ref.no_inference(csp, "WP", "red", {"WP": "red"}, domains) == domains


def test_fc_exercise_facts():
    csp, assignment, domains = fc_exercise()
    assert ref.mrv(csp, assignment, domains) == "LD"
    after = ref.forward_check(csp, "LD", "blue", {**assignment, "LD": "blue"}, domains)
    unassigned = {"KP", "OP", "SL", "WP"}
    assert {v: set(after[v]) for v in unassigned} == {
        "KP": {"green"},
        "OP": {"red", "green"},
        "SL": {"red"},
        "WP": {"red", "green"},
    }


def test_worked_example_steps():
    csp = map_colouring(3)
    assignment, domains, steps = {}, dict(csp.domains), []
    for _ in range(3):
        var = ref.mrv(csp, assignment, domains)
        steps.append((var, domains[var][0], len(domains[var])))
        assignment[var] = domains[var][0]
        domains = ref.forward_check(csp, var, assignment[var], assignment, domains)
    assert steps == [("WP", "red", 3), ("LD", "green", 2), ("KP", "blue", 1)]


def test_revise_narrows_in_place():
    csp = ac3_worked()
    domains = dict(csp.domains)
    assert ref.revise(csp, domains, "X", "Y") and domains["X"] == (1, 2)
    assert not ref.revise(csp, domains, "X", "Y")


def test_ac3_worked_and_exercise():
    assert ref.ac3(ac3_worked()) == {"X": (1,), "Y": (2,), "Z": (3,)}
    result = ref.ac3(ac3_exercise())
    assert {v: set(d) for v, d in result.items()} == {
        "A": {1, 2},
        "B": {2, 3},
        "C": {3, 4},
        "D": {3, 4},
    }


def test_ac3_emits_revise_events():
    with record(kinds={"revise"}) as trace:
        ref.ac3(ac3_worked())
    rows = [
        (e.data["arc"], e.data["removed"], e.data["domain"], e.data["added"]) for e in trace.events
    ]
    assert rows == [
        (("X", "Y"), (3,), (1, 2), []),
        (("Y", "X"), (1,), (2, 3), []),
        (("Y", "Z"), (3,), (2,), [("X", "Y")]),
        (("Z", "Y"), (1, 2), (3,), []),
        (("X", "Y"), (2,), (1,), []),
    ]


def test_ac3_leaves_its_argument_unchanged_and_detects_wipeout():
    csp = ac3_worked()
    start = {"X": (3,), "Y": (1, 2, 3), "Z": (1, 2, 3)}
    assert ref.ac3(csp, start) is None
    assert start == {"X": (3,), "Y": (1, 2, 3), "Z": (1, 2, 3)}


def test_ac3_from_given_arcs_revises_only_from_them():
    csp = ac3_worked()
    result = ref.ac3(csp, dict(csp.domains, Y=(1,)), [("Z", "Y")])
    assert result == {"X": (1, 2, 3), "Y": (1,), "Z": (2, 3)}


def test_ac3_alone_on_the_map_and_sudoku():
    map_3 = map_colouring(3)
    assert ref.ac3(map_3) == dict(map_3.domains)
    with record(kinds={"check"}, keep=False) as trace:
        easy = ref.ac3(sudoku(SUDOKU_PUZZLES["easy"]))
    assert trace.count("check") == 6_620 and all(len(d) == 1 for d in easy.values())
    with record(kinds={"check"}, keep=False) as trace:
        medium = ref.ac3(sudoku(SUDOKU_PUZZLES["medium"]))
    assert trace.count("check") == 14_069
    assert sum(len(d) == 1 for d in medium.values()) == 51


def test_mac_equals_ac3_after_the_assignment():
    csp = n_queens(6)
    domains = dict(csp.domains)
    got = ref.mac(csp, 0, 1, {0: 1}, domains)
    expected = ref.ac3(csp, dict(domains) | {0: (1,)}, [(n, 0) for n in range(1, 6)])
    assert got == expected and domains == dict(csp.domains)


def test_count_solutions():
    assert ref.count_solutions(n_queens(6)) == 4
    assert ref.count_solutions(n_queens(8), cap=5) == 5
    assert ref.count_solutions(map_colouring(3)) == 0
