"""Order picking: the robot leaves the dock, visits every cell of an order and comes back.

A tour is a list of stop numbers. The stops of an order are numbered 1…n and the
dock is 0; the dock is left out of the tour, because every tour starts and ends
there. The length of tour [t0, t1, …, t(n-1)] is

    d(0, t0) + d(t0, t1) + … + d(t(n-1), 0),

where d is the number of steps between two cells, found by BFS on the map.

``problem.tour_length`` is the only way to measure a tour. It emits an
``"evaluate"`` event, so tests and experiments can count how many tours a method
looked at: the budget of the methods in module 4.
"""

from __future__ import annotations

import math
import numbers
import random
from collections import deque
from collections.abc import Callable, Sequence
from functools import cache
from pathlib import Path

from introai.trace import emit, wants
from introai.world.warehouse import Cell, WarehouseMap

MAPS_DIR = Path(__file__).resolve().parents[3] / "data" / "maps"

SMALL_ORDER_OPTIMUM = 124
"""The length of the shortest tour of ``small_order()`` (Held–Karp)."""

LARGE_ORDER_BEST = 200
"""The shortest tour of ``large_order()`` found by long runs; not proven optimal."""


class TourProblem:
    """Stops 0…n with symmetric whole-number distances; 0 is the dock."""

    n: int
    _table: list[list[int]]
    _stops: frozenset[int]

    def distance(self, a: int, b: int) -> int:
        """The number of steps between stop ``a`` and stop ``b`` (0 is the dock)."""
        return self._table[a][b]

    def tour_length(self, tour: Sequence[int]) -> int:
        """The length of the closed tour dock → tour[0] → … → tour[-1] → dock."""
        self._check(tour)
        table = self._table
        length = table[0][tour[0]] + table[tour[-1]][0]
        for a, b in zip(tour, tour[1:]):
            length += table[a][b]
        if wants("evaluate"):
            emit("evaluate", tour=tuple(tour), length=length)
        return length

    def random_tour(self, rng: random.Random) -> list[int]:
        """A tour chosen uniformly at random with ``rng``."""
        return rng.sample(range(1, self.n + 1), self.n)

    def _check(self, tour: Sequence[int]) -> None:
        # Fast path for the common case: a list or tuple of plain ints, each stop once.
        if (
            type(tour) in (list, tuple)
            and len(tour) == self.n
            and all(type(s) is int for s in tour)
            and set(tour) == self._stops
        ):
            return
        try:
            stops = list(tour)
        except TypeError:
            raise ValueError(f"a tour is a list of stop numbers, got {tour!r}") from None
        if not all(isinstance(s, numbers.Integral) and not isinstance(s, bool) for s in stops):
            raise ValueError(f"a tour holds stop numbers (whole numbers), got {tour!r}")
        if 0 in stops:
            raise ValueError(
                "leave the dock (0) out of the tour: every tour starts and ends there; "
                f"got {tour!r}"
            )
        if len(stops) != self.n or set(stops) != set(range(1, self.n + 1)):
            raise ValueError(f"a tour must visit every stop 1…{self.n} exactly once; got {tour!r}")


class DistanceTable(TourProblem):
    """A tour problem given by an explicit table, as in the exercises.

    ``rows[a][b]`` is the distance between stops ``a`` and ``b``; row and column 0
    belong to the dock.
    """

    def __init__(self, rows: Sequence[Sequence[int]]) -> None:
        table = [list(row) for row in rows]
        size = len(table)
        if any(len(row) != size for row in table):
            raise ValueError("the distance table must be square")
        if size < 2:
            raise ValueError("the table needs the dock and at least one stop")
        for a in range(size):
            for b in range(size):
                value = table[a][b]
                if not isinstance(value, numbers.Integral) or isinstance(value, bool):
                    raise ValueError(f"distances are whole numbers; got {value!r} at ({a}, {b})")
                if a == b and value != 0:
                    raise ValueError(f"the diagonal must be 0; got {value} at ({a}, {a})")
                if a != b and value <= 0:
                    raise ValueError(f"distances between stops are positive; got {value}")
                if table[b][a] != value:
                    raise ValueError(f"the table must be symmetric: ({a}, {b}) and ({b}, {a})")
        self._table = table
        self.n = size - 1
        self._stops = frozenset(range(1, self.n + 1))

    def __repr__(self) -> str:
        return f"DistanceTable({self._table!r})"


class PickingProblem(TourProblem):
    """An order on a warehouse map: visit ``cells`` from the dock and come back."""

    def __init__(self, warehouse: WarehouseMap, cells: Sequence[Cell]) -> None:
        cells = [tuple(cell) for cell in cells]
        if not cells:
            raise ValueError("an order needs at least one cell")
        for cell in cells:
            if not warehouse.is_free(cell):
                raise ValueError(f"{cell} is an obstacle or outside the map")
            if cell == warehouse.dock:
                raise ValueError(f"{cell} is the dock; an order lists the cells to visit")
        if len(set(cells)) != len(cells):
            raise ValueError("an order lists each cell once; a cell appears twice")
        self.warehouse = warehouse
        self.dock: Cell = warehouse.dock
        self.cells: tuple[Cell, ...] = (warehouse.dock, *cells)
        self.n = len(cells)
        self._stops = frozenset(range(1, self.n + 1))
        self._parents = [_bfs(warehouse, source) for source in self.cells]
        self._table = []
        for parents in self._parents:
            row = []
            for target in self.cells:
                if target not in parents:
                    raise ValueError(f"{target} cannot be reached from the dock")
                row.append(_steps(parents, target))
            self._table.append(row)

    def __repr__(self) -> str:
        size = f"{self.warehouse.rows}x{self.warehouse.cols}"
        return f"PickingProblem(<{size} map>, {list(self.cells[1:])})"

    def route(self, tour: Sequence[int]) -> list[Cell]:
        """The cells the robot drives through on ``tour``, from the dock back to the dock."""
        self._check(tour)
        stops = [0, *tour, 0]
        cells = [self.dock]
        for a, b in zip(stops, stops[1:]):
            path = []
            cell = self.cells[b]
            parents = self._parents[a]
            while cell != self.cells[a]:
                path.append(cell)
                cell = parents[cell]
            cells += reversed(path)
        return cells


def _bfs(warehouse: WarehouseMap, source: Cell) -> dict[Cell, Cell | None]:
    parents: dict[Cell, Cell | None] = {source: None}
    queue = deque([source])
    while queue:
        cell = queue.popleft()
        for d_row, d_col in ((-1, 0), (0, 1), (1, 0), (0, -1)):
            nxt = (cell[0] + d_row, cell[1] + d_col)
            if nxt not in parents and warehouse.is_free(nxt):
                parents[nxt] = cell
                queue.append(nxt)
    return parents


def _steps(parents: dict[Cell, Cell | None], target: Cell) -> int:
    steps = 0
    while parents[target] is not None:
        target = parents[target]
        steps += 1
    return steps


@cache
def picking_warehouse() -> WarehouseMap:
    """The picking map: 14 aisles, three blocks of shelves, the dock at the bottom left."""
    return WarehouseMap.from_file(MAPS_DIR / "picking.txt")


def pick_cells(warehouse: WarehouseMap) -> list[Cell]:
    """Free cells with a shelf directly to the left or right, in row-major order."""
    cells = []
    for row in range(warehouse.rows):
        for col in range(warehouse.cols):
            if not warehouse.is_free((row, col)):
                continue
            if any(
                0 < col + side < warehouse.cols - 1 and (row, col + side) in warehouse.walls
                for side in (-1, 1)
            ):
                cells.append((row, col))
    return cells


def picking_order(n: int, seed: int) -> PickingProblem:
    """An order of ``n`` pick cells drawn with ``random.Random(seed)``, numbered 1…n."""
    warehouse = picking_warehouse()
    return PickingProblem(warehouse, random.Random(seed).sample(pick_cells(warehouse), n))


def small_order() -> PickingProblem:
    """The 12-stop order of the tests (seed 0); its shortest tour has length 124."""
    return picking_order(12, 0)


def large_order() -> PickingProblem:
    """The 40-stop order of the experiments (seed 1); the best tour known has length 200."""
    return picking_order(40, 1)


def exponential_schedule(
    k: float = 20.0, lam: float = 0.005, limit: int = 1000
) -> Callable[[int], float]:
    """AIMA's ``exp_schedule``: T(t) = k·e^(−λt) for t < limit, then 0."""
    if not k > 0:
        raise ValueError(f"the starting temperature k must be positive, got {k}")
    if not lam >= 0:
        raise ValueError(f"the cooling rate lam must not be negative, got {lam}")
    if not (isinstance(limit, numbers.Integral) and limit >= 1):
        raise ValueError(f"limit is a whole number of steps, at least 1; got {limit}")

    def schedule(t: int) -> float:
        return k * math.exp(-lam * t) if t < limit else 0

    return schedule
