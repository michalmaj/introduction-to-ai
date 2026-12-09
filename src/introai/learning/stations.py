"""Packing stations on the picking map (lesson 7.4).

Pickers walk to *pick spots*: the free cells of ``data/maps/picking.txt`` next to a
shelf inside the hall. The log ``data/picks/picks.csv`` holds 600 picks; most of them
cluster around three busy zones, where the popular goods are stored. A pick is a point
``(row, col)`` as floats, so that it can be averaged like any other point.

Distances: the straight line between two points, or the walking distance between two
cells, counted in steps around the shelves (breadth-first search, as in module 2).
"""

from __future__ import annotations

import math
import random
from collections import deque
from collections.abc import Sequence
from pathlib import Path

from introai.world.warehouse import Cell, WarehouseMap

_DATA = Path(__file__).resolve().parents[3] / "data"
MAPS_DIR = _DATA / "maps"
PICKS_DIR = _DATA / "picks"

BUSY_ZONES: tuple[Cell, ...] = ((3, 8), (13, 30), (8, 20))
"""The centres of the busy zones, as (row, col)."""
BUSY_SHARE = 0.7
"""The share of picks drawn near a busy zone; the rest is uniform over the pick spots."""
BUSY_WIDTH = 30.0
"""A spot at squared distance d² from a zone's centre has weight exp(−d² / BUSY_WIDTH)."""

_STEPS = ((0, 1), (0, -1), (1, 0), (-1, 0))
_HEADER = "row,col"

Point = tuple[float, float]


def picking_map() -> WarehouseMap:
    """The ``picking`` map of module 4."""
    return WarehouseMap.from_file(MAPS_DIR / "picking.txt")


def _inner_walls(warehouse: WarehouseMap) -> set[Cell]:
    return {
        (r, c)
        for r, c in warehouse.walls
        if 0 < r < warehouse.rows - 1 and 0 < c < warehouse.cols - 1
    }


def pick_spots(warehouse: WarehouseMap) -> list[Cell]:
    """The free cells next to a shelf inside the hall (not the outer wall), sorted."""
    shelves = _inner_walls(warehouse)
    return [
        (r, c)
        for r in range(warehouse.rows)
        for c in range(warehouse.cols)
        if warehouse.is_free((r, c)) and any((r + dr, c + dc) in shelves for dr, dc in _STEPS)
    ]


def sample_picks(warehouse: WarehouseMap, n: int, rng: random.Random) -> list[Point]:
    """``n`` picks: near a busy zone with probability ``BUSY_SHARE``, else uniform."""
    spots = pick_spots(warehouse)
    weights = [
        [math.exp(-((r - zr) ** 2 + (c - zc) ** 2) / BUSY_WIDTH) for r, c in spots]
        for zr, zc in BUSY_ZONES
    ]
    rows = []
    for _ in range(n):
        if rng.random() < BUSY_SHARE:
            zone = rng.randrange(len(BUSY_ZONES))
            r, c = rng.choices(spots, weights[zone])[0]
        else:
            r, c = rng.choice(spots)
        rows.append((float(r), float(c)))
    return rows


def write_picks(path: str | Path, points: Sequence[Point]) -> None:
    """Save picks in the format of ``data/picks/picks.csv``."""
    lines = [_HEADER] + [f"{int(r)},{int(c)}" for r, c in points]
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_picks(path: str | Path) -> list[Point]:
    """Read picks saved by ``write_picks``. Errors name the line."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != _HEADER:
        raise ValueError(f"line 1: the header must be {_HEADER}")
    rows = []
    for number, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        parts = line.strip().split(",")
        if len(parts) != 2:
            raise ValueError(f"line {number}: expected a row and a column")
        try:
            rows.append((float(int(parts[0])), float(int(parts[1]))))
        except ValueError:
            raise ValueError(f"line {number}: the row and the column must be integers") from None
    return rows


def picks() -> list[Point]:
    """The 600 picks of ``data/picks/picks.csv`` (seed 81)."""
    return read_picks(PICKS_DIR / "picks.csv")


def _free_cells(warehouse: WarehouseMap) -> list[Cell]:
    return [
        (r, c)
        for r in range(warehouse.rows)
        for c in range(warehouse.cols)
        if warehouse.is_free((r, c))
    ]


def nearest_free_cell(warehouse: WarehouseMap, point: Sequence[float]) -> Cell:
    """The free cell closest to ``point`` in a straight line; ties: smaller row, then column."""
    return min(
        _free_cells(warehouse),
        key=lambda cell: ((cell[0] - point[0]) ** 2 + (cell[1] - point[1]) ** 2, cell),
    )


def walking_distances(warehouse: WarehouseMap, sources: Sequence[Cell]) -> dict[Cell, int]:
    """Steps from the nearest source to every free cell it can reach (breadth-first search)."""
    distance = {tuple(s): 0 for s in sources}
    queue = deque(distance)
    while queue:
        r, c = queue.popleft()
        for dr, dc in _STEPS:
            cell = (r + dr, c + dc)
            if warehouse.is_free(cell) and cell not in distance:
                distance[cell] = distance[(r, c)] + 1
                queue.append(cell)
    return distance


def _cell(point: Sequence[float]) -> Cell:
    return (round(point[0]), round(point[1]))


def mean_straight(points: Sequence[Sequence[float]], stations: Sequence[Sequence[float]]) -> float:
    """The mean straight-line distance from each point to its nearest station."""
    return sum(min(math.dist(p, s) for s in stations) for p in points) / len(points)


def mean_walk(warehouse: WarehouseMap, points: Sequence[Sequence[float]],
              stations: Sequence[Cell]) -> float:  # fmt: skip
    """The mean walking distance from each point's cell to its nearest station."""
    distance = walking_distances(warehouse, [_cell(s) for s in stations])
    return sum(distance[_cell(p)] for p in points) / len(points)


def walking_medoids(warehouse: WarehouseMap, points: Sequence[Sequence[float]],
                    labels: Sequence[int], k: int) -> list[Cell]:  # fmt: skip
    """For each cluster, the free cell with the smallest total walk to the cluster's points.

    Ties go to the smaller row, then column. An empty cluster gets the cell nearest the
    middle of the map.
    """
    free = _free_cells(warehouse)
    walks: dict[Cell, dict[Cell, int]] = {}
    medoids = []
    for j in range(k):
        cells = [_cell(p) for p, label in zip(points, labels) if label == j]
        if not cells:
            medoids.append(nearest_free_cell(warehouse, (warehouse.rows / 2, warehouse.cols / 2)))
            continue
        for cell in set(cells):
            if cell not in walks:
                walks[cell] = walking_distances(warehouse, [cell])
        reachable = [f for f in free if all(f in walks[c] for c in cells)]
        medoids.append(min(reachable, key=lambda f: (sum(walks[c][f] for c in cells), f)))
    return medoids
