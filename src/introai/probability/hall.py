"""The flooded hall with probabilities (lessons 6.2 and 6.3).

The hall is the one of lesson 5.1 (``introai.logic.hall.FloodedHall``): water stands
on some cells, a robot that drives onto one short-circuits, and its moisture sensor
reports *damp* when water stands on a neighbouring cell (up, down, left or right).
Here the robot also knows that each cell has water with probability ``prior``,
independently of the others, so it can compute how likely water is on each frontier
cell (an unvisited neighbour of a visited cell) and take a risk when logic alone
leaves it stuck.

Node names follow lesson 5.1: ``W23`` "water on cell (2, 3)", ``D23`` "cell (2, 3) is
damp".
"""

from __future__ import annotations

import itertools
import random
from collections.abc import Callable
from dataclasses import dataclass, field

from introai.logic.hall import Cell, FloodedHall
from introai.probability.network import BayesNet, Node, parent_rows


def water_name(cell: Cell) -> str:
    """The node "water on ``cell``", e.g. ``W23``."""
    return f"W{cell[0]}{cell[1]}"


def damp_name(cell: Cell) -> str:
    """The node "the sensor on ``cell`` reports damp", e.g. ``D23``."""
    return f"D{cell[0]}{cell[1]}"


def frontier(hall: FloodedHall, visited: list[Cell]) -> list[Cell]:
    """The unvisited neighbours of visited cells, row by row."""
    return sorted({n for v in visited for n in hall.neighbours(v)} - set(visited))


def hall_network(hall: FloodedHall, visited: list[Cell], prior: float) -> BayesNet:
    """A network for what the robot knows after visiting ``visited``.

    A water node with P(true) = ``prior`` for every visited and frontier cell (row by
    row), then a damp node for every visited cell (in visiting order) whose parents
    are its neighbours' water nodes: damp is true exactly when one of them is true.
    """
    cells = sorted(set(visited) | set(frontier(hall, visited)))
    nodes = [Node(water_name(c), (), {(): prior}) for c in cells]
    for cell in visited:
        parents = tuple(water_name(n) for n in hall.neighbours(cell))
        cpt = {row: 1.0 if any(row) else 0.0 for row in parent_rows(len(parents))}
        nodes.append(Node(damp_name(cell), parents, cpt))
    return BayesNet(nodes)


def hall_evidence(hall: FloodedHall, visited: list[Cell]) -> dict[str, bool]:
    """What the robot observed: no water on visited cells, then each cell's percept."""
    evidence = {water_name(c): False for c in sorted(visited)}
    evidence.update({damp_name(c): hall.is_damp(c) for c in visited})
    return evidence


def water_probabilities(hall: FloodedHall, visited: list[Cell], prior: float) -> dict[Cell, float]:
    """P(water | percepts) for each frontier cell, in row order.

    Sums the weights of the assignments of water to the frontier that agree with the
    percepts. Gives the same numbers as ENUMERATION-ASK on ``hall_network``, faster.
    """
    cells = frontier(hall, visited)
    wet_weight = dict.fromkeys(cells, 0.0)
    total = 0.0
    for values in itertools.product((False, True), repeat=len(cells)):
        wet = dict(zip(cells, values))
        if all(hall.is_damp(v) == any(wet.get(n, False) for n in hall.neighbours(v))
               for v in visited):  # fmt: skip
            weight = 1.0
            for value in values:
                weight *= prior if value else 1 - prior
            total += weight
            for cell, value in wet.items():
                if value:
                    wet_weight[cell] += weight
    if total == 0:
        raise ValueError("the percepts are impossible in this hall")
    return {cell: wet_weight[cell] / total for cell in cells}


@dataclass
class CautiousRun:
    """Cells visited in order, the risk of each move, and how the run ended.

    ``outcome`` is ``"done"`` (no frontier left, or water surely stands on every
    frontier cell), ``"too risky"`` (every frontier cell is above the threshold) or
    ``"drowned"`` (the last visited cell has water).
    """

    hall: FloodedHall
    visited: list[Cell] = field(default_factory=list)
    risks: list[float] = field(default_factory=list)
    outcome: str = ""


def cautious_explore(
    hall: FloodedHall,
    prior: float,
    threshold: float,
    probabilities: Callable = water_probabilities,
) -> CautiousRun:
    """Move to the frontier cell least likely to have water while its risk ≤ ``threshold``.

    Ties go to the first cell in row order. A cell where water surely stands is never
    entered: the run is done when only such cells are left. With ``threshold = 0`` the robot only
    enters cells that surely have no water, like the logical robot of lesson 5.1.
    """
    run = CautiousRun(hall, visited=[hall.start])
    while True:
        probs = probabilities(hall, list(run.visited), prior)
        cell = min(probs, key=lambda c: (round(probs[c], 12), c), default=None)
        if cell is None or round(probs[cell], 12) >= 1:
            run.outcome = "done"
            break
        if probs[cell] > threshold + 1e-12:  # equal up to rounding counts as equal
            run.outcome = "too risky"
            break
        run.visited.append(cell)
        run.risks.append(probs[cell])
        if cell in hall.water:
            run.outcome = "drowned"
            break
    return run


def random_flooded_hall(rows: int, cols: int, prior: float, rng: random.Random) -> FloodedHall:
    """A hall with the start at (1, 1) and water on each other cell with probability
    ``prior``, except the start's two neighbours, which stay dry."""
    keep_dry = {(1, 1), (1, 2), (2, 1)}
    lines = []
    for r in range(1, rows + 1):
        line = ""
        for c in range(1, cols + 1):
            if (r, c) == (1, 1):
                line += "R"
            elif (r, c) not in keep_dry and rng.random() < prior:
                line += "W"
            else:
                line += "."
        lines.append(line)
    return FloodedHall(lines)
