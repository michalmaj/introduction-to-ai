"""The flooded hall of lesson 5.1.

After a leak, water stands on some cells of a hall. A robot that drives onto such a
cell short-circuits. Its moisture sensor reports *damp* when water stands on one of
the neighbouring cells (up, down, left or right); its own cell does not count.

A hall map is text with one character per cell: ``R`` the robot's start (dry), ``.``
dry floor, ``W`` water. Cells are ``(row, column)``, numbered from 1 at the top left.
The symbol ``W23`` means "water on cell (2, 3)" and ``D23`` "cell (2, 3) is damp", so a
hall has at most 9 rows and 9 columns.
"""

from __future__ import annotations

from pathlib import Path

from introai.logic.formula import Symbol

HALLS_DIR = Path(__file__).resolve().parents[3] / "data" / "halls"

Cell = tuple[int, int]


def water(cell: Cell) -> Symbol:
    """The symbol "water stands on ``cell``", e.g. ``W23``."""
    return Symbol(f"W{cell[0]}{cell[1]}")


def damp(cell: Cell) -> Symbol:
    """The symbol "the sensor on ``cell`` reports damp", e.g. ``D23``."""
    return Symbol(f"D{cell[0]}{cell[1]}")


class FloodedHall:
    """A hall read from a map; ``water`` holds the cells with water (hidden from the robot)."""

    def __init__(self, lines: list[str]) -> None:
        if not lines or any(len(line) != len(lines[0]) for line in lines):
            raise ValueError("a hall map must be a rectangle of characters")
        self.rows, self.cols = len(lines), len(lines[0])
        if self.rows > 9 or self.cols > 9:
            raise ValueError("a hall has at most 9 rows and 9 columns")
        bad = {ch for line in lines for ch in line} - set("R.W")
        if bad:
            raise ValueError(
                f"unknown character {sorted(bad)[0]!r} in the hall map (use R, . or W)"
            )
        starts = [
            (r, c) for r, line in enumerate(lines, 1) for c, ch in enumerate(line, 1) if ch == "R"
        ]
        if len(starts) != 1:
            raise ValueError("a hall map needs exactly one R, the robot's start")
        self.start: Cell = starts[0]
        self.water = frozenset(
            (r, c) for r, line in enumerate(lines, 1) for c, ch in enumerate(line, 1) if ch == "W"
        )
        if self.rows * self.cols < 2:
            raise ValueError("a hall needs at least two cells")
        self._lines = list(lines)

    @classmethod
    def from_text(cls, text: str) -> FloodedHall:
        return cls([line.strip() for line in text.strip().splitlines() if line.strip()])

    @classmethod
    def from_file(cls, path: str | Path) -> FloodedHall:
        return cls.from_text(Path(path).read_text(encoding="utf-8"))

    def __repr__(self) -> str:
        return f"FloodedHall({self.rows} × {self.cols}, {len(self.water)} cells with water)"

    def text(self) -> str:
        """The map as text."""
        return "\n".join(self._lines)

    def cells(self) -> list[Cell]:
        """All cells, row by row."""
        return [(r, c) for r in range(1, self.rows + 1) for c in range(1, self.cols + 1)]

    def contains(self, cell: Cell) -> bool:
        return 1 <= cell[0] <= self.rows and 1 <= cell[1] <= self.cols

    def neighbours(self, cell: Cell) -> list[Cell]:
        """The cells up, left, right and down of ``cell`` that lie in the hall (row by row)."""
        r, c = cell
        around = [(r - 1, c), (r, c - 1), (r, c + 1), (r + 1, c)]
        return [n for n in around if self.contains(n)]

    def is_damp(self, cell: Cell) -> bool:
        """The percept on ``cell``: does water stand on a neighbouring cell?"""
        return any(n in self.water for n in self.neighbours(cell))
