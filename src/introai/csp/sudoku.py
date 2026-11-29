"""Sudoku as a CSP, and a seeded generator of puzzles with exactly one solution.

The variables are the cells ``(row, col)`` in row-major order. A given cell has
the domain ``(d,)``, any other cell ``1…9``. The 27 groups (rows, columns and
boxes) that must be all different become 810 binary "≠" constraints, one per
pair of cells that share a group.
"""

from __future__ import annotations

import operator
import random
from collections.abc import Mapping

from introai.csp.core import CSP, Constraint

CELLS: tuple[tuple[int, int], ...] = tuple((r, c) for r in range(9) for c in range(9))


def _same_group(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return a[0] == b[0] or a[1] == b[1] or (a[0] // 3, a[1] // 3) == (b[0] // 3, b[1] // 3)


PAIRS: tuple[tuple[tuple[int, int], tuple[int, int]], ...] = tuple(
    (a, b) for i, a in enumerate(CELLS) for b in CELLS[i + 1 :] if _same_group(a, b)
)


def _cells_of(grid: str) -> list[str]:
    chars = [ch for ch in grid if not ch.isspace()]
    for ch in chars:
        if ch not in "1234567890.":
            raise ValueError(f"a sudoku grid uses 1-9 and '.' or '0' for empty cells, not {ch!r}")
    if len(chars) != 81:
        raise ValueError(f"a sudoku grid has 81 cells, got {len(chars)}")
    return chars


def sudoku(grid: str) -> CSP:
    """The CSP of a puzzle: 81 characters, ``1-9`` for givens and ``.`` or ``0`` for blanks."""
    chars = _cells_of(grid)
    domains = {
        cell: (int(ch),) if ch not in ".0" else tuple(range(1, 10))
        for cell, ch in zip(CELLS, chars)
    }
    return CSP(CELLS, domains, [Constraint(pair, operator.ne, "≠") for pair in PAIRS])


def render(grid_or_assignment: str | Mapping) -> str:
    """The puzzle as nine lines with boxes; ``.`` marks an empty or undecided cell.

    Accepts a grid string, an assignment ``{(row, col): digit}`` or current
    domains ``{(row, col): values}`` (a cell with one value left counts as decided).
    """
    if isinstance(grid_or_assignment, str):
        chars = ["." if ch in ".0" else ch for ch in _cells_of(grid_or_assignment)]
    else:
        chars = []
        for cell in CELLS:
            value = grid_or_assignment.get(cell)
            if isinstance(value, int):
                chars.append(str(value))
            elif value is not None and len(value) == 1:
                chars.append(str(next(iter(value))))
            else:
                chars.append(".")
    lines = []
    for r in range(9):
        if r in (3, 6):
            lines.append("------+-------+------")
        row = chars[9 * r : 9 * r + 9]
        lines.append(" | ".join(" ".join(row[i : i + 3]) for i in (0, 3, 6)))
    return "\n".join(lines)


def _full_grid(rng: random.Random) -> str:
    base = [[(3 * (r % 3) + r // 3 + c) % 9 + 1 for c in range(9)] for r in range(9)]
    digits = list(range(1, 10))
    rng.shuffle(digits)
    bands = [0, 1, 2]
    rng.shuffle(bands)
    rows = [b * 3 + r for b in bands for r in rng.sample(range(3), 3)]
    stacks = [0, 1, 2]
    rng.shuffle(stacks)
    cols = [s * 3 + c for s in stacks for c in rng.sample(range(3), 3)]
    grid = [[digits[base[r][c] - 1] for c in cols] for r in rows]
    if rng.random() < 0.5:
        grid = [list(row) for row in zip(*grid)]
    return "".join(str(d) for row in grid for d in row)


def generate_sudoku(seed: int, clues: int = 0) -> str:
    """A puzzle with exactly one solution, reproducible from ``seed``.

    It shuffles a full grid, then empties cells in a random order, keeping a cell
    when emptying it would allow a second solution, until only ``clues`` givens
    are left or no cell can be emptied.
    """
    from introai.csp.reference import count_solutions

    rng = random.Random(seed)
    grid = list(_full_grid(rng))
    order = list(range(81))
    rng.shuffle(order)
    left = 81
    for i in order:
        if left <= clues:
            break
        kept, grid[i] = grid[i], "."
        if count_solutions(sudoku("".join(grid)), cap=2) != 1:
            grid[i] = kept
        else:
            left -= 1
    return "".join(grid)


SUDOKU_PUZZLES: dict[str, str] = {
    # generate_sudoku(1003, clues=40): 40 givens; AC-3 alone solves it
    "easy": "...8..26.7.19...43...3.517.82...4.31....8...5.5.13.68.1...2.35.573618.2424.7.3...",
    # generate_sudoku(0): 24 givens
    "medium": ".4....6287.9.......8....9...2.13.86......5.......7.4....37...4..6.3.....8......15",
    # generate_sudoku(15): 21 givens
    "hard": "..9...7.368..............5...893...6....8.....4....2.7...8.2..9....79...3......6.",
}
