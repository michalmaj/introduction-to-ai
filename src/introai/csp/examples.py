"""Example CSPs: the voivodeship map, n queens and the small problems of the lessons.

The map is the 16 Polish voivodeships with their 34 land borders (checked against
Wikidata and the Polish Wikipedia on 2026-11-29). Its variables follow the
alphabetical order of the Polish names. Sudoku lives in :mod:`introai.csp.sudoku`
and the warehouse delivery day in :mod:`introai.csp.schedule`.
"""

from __future__ import annotations

import operator
from collections.abc import Callable

from introai.csp.core import CSP, Constraint
from introai.csp.sudoku import SUDOKU_PUZZLES, sudoku

VOIVODESHIPS: dict[str, str] = {
    "DS": "dolnośląskie",
    "KP": "kujawsko-pomorskie",
    "LU": "lubelskie",
    "LB": "lubuskie",
    "LD": "łódzkie",
    "MA": "małopolskie",
    "MZ": "mazowieckie",
    "OP": "opolskie",
    "PK": "podkarpackie",
    "PD": "podlaskie",
    "PM": "pomorskie",
    "SL": "śląskie",
    "SK": "świętokrzyskie",
    "WN": "warmińsko-mazurskie",
    "WP": "wielkopolskie",
    "ZP": "zachodniopomorskie",
}

BORDERS: tuple[tuple[str, str], ...] = tuple(
    tuple(pair.split())
    for pair in (
        "DS LB, DS OP, DS WP, "
        "KP LD, KP MZ, KP PM, KP WN, KP WP, "
        "LU MZ, LU PK, LU PD, LU SK, "
        "LB WP, LB ZP, "
        "LD MZ, LD OP, LD SL, LD SK, LD WP, "
        "MA PK, MA SL, MA SK, "
        "MZ PD, MZ SK, MZ WN, "
        "OP SL, OP WP, "
        "PK SK, "
        "PD WN, "
        "PM WN, PM WP, PM ZP, "
        "SL SK, "
        "WP ZP"
    ).split(", ")
)

# Approximate centres (longitude, latitude), for a schematic drawing only.
VOIVODESHIP_POSITIONS: dict[str, tuple[float, float]] = {
    "DS": (16.4, 51.1),
    "KP": (18.5, 53.1),
    "LU": (22.9, 51.2),
    "LB": (15.3, 52.2),
    "LD": (19.4, 51.6),
    "MA": (20.3, 49.9),
    "MZ": (21.1, 52.4),
    "OP": (17.9, 50.6),
    "PK": (22.2, 49.9),
    "PD": (22.9, 53.3),
    "PM": (18.0, 54.2),
    "SL": (19.0, 50.4),
    "SK": (20.8, 50.8),
    "WN": (20.8, 53.8),
    "WP": (17.2, 52.3),
    "ZP": (15.4, 53.5),
}

COLOURS: tuple[str, ...] = ("red", "green", "blue", "yellow")


def map_colouring(colours: int = 4) -> CSP:
    """Colour the voivodeships so that neighbours differ, with the first ``colours`` colours."""
    if not 1 <= colours <= len(COLOURS):
        raise ValueError(f"colours must be between 1 and {len(COLOURS)}, got {colours}")
    domain = COLOURS[:colours]
    return CSP(
        VOIVODESHIPS,
        {code: domain for code in VOIVODESHIPS},
        [Constraint(pair, operator.ne, "≠") for pair in BORDERS],
    )


def n_queens(n: int) -> CSP:
    """``n`` queens, one per column: variable i is column i and its value is the row."""
    constraints = []
    for i in range(n):
        for j in range(i + 1, n):

            def no_attack(a, b, distance=j - i):
                return a != b and abs(a - b) != distance

            constraints.append(Constraint((i, j), no_attack, "no attack"))
    return CSP(range(n), {i: tuple(range(n)) for i in range(n)}, constraints)


def ac3_worked() -> CSP:
    """The worked AC-3 example: X, Y, Z ∈ {1, 2, 3} with X < Y and Y < Z."""
    return CSP(
        "XYZ",
        {var: (1, 2, 3) for var in "XYZ"},
        [
            Constraint(("X", "Y"), operator.lt, "X < Y"),
            Constraint(("Y", "Z"), operator.lt, "Y < Z"),
        ],
    )


def ac3_exercise() -> CSP:
    """The AC-3 exercise: A, B, C, D ∈ {1, 2, 3, 4} with A < B, B < C, C ≠ D, A + D = 5."""
    return CSP(
        "ABCD",
        {var: (1, 2, 3, 4) for var in "ABCD"},
        [
            Constraint(("A", "B"), operator.lt, "A < B"),
            Constraint(("B", "C"), operator.lt, "B < C"),
            Constraint(("C", "D"), operator.ne, "C ≠ D"),
            Constraint(("A", "D"), lambda a, d: a + d == 5, "A + D = 5"),
        ],
    )


# Variables assigned (each followed by forward checking) before an example starts.
EXAMPLE_GIVENS: dict[str, tuple[tuple[str, str], ...]] = {
    "fc_exercise": (("MZ", "red"), ("SK", "green")),
}


def fc_exercise() -> tuple[CSP, dict, dict]:
    """The forward-checking exercise: the 3-colour map after MZ = red and SK = green.

    Returns ``(csp, assignment, domains)``: each given value was assigned and
    followed by forward checking.
    """
    from introai.csp.reference import forward_check

    csp = map_colouring(3)
    assignment: dict = {}
    domains = dict(csp.domains)
    for var, value in EXAMPLE_GIVENS["fc_exercise"]:
        assignment[var] = value
        domains = forward_check(csp, var, value, assignment, domains)
    return csp, assignment, domains


CSP_EXAMPLES: dict[str, Callable[[], CSP]] = {
    "map_4": lambda: map_colouring(4),
    "map_3": lambda: map_colouring(3),
    "queens_4": lambda: n_queens(4),
    "queens_8": lambda: n_queens(8),
    "sudoku_easy": lambda: sudoku(SUDOKU_PUZZLES["easy"]),
    "sudoku_medium": lambda: sudoku(SUDOKU_PUZZLES["medium"]),
    "ac3_worked": ac3_worked,
    "ac3_exercise": ac3_exercise,
    "fc_exercise": lambda: map_colouring(3),
}
CSP_EXERCISES: frozenset[str] = frozenset({"fc_exercise", "ac3_exercise"})
