"""A small grid world with exits, such as the 4 × 3 world of Russell and Norvig (lesson 8.3).

Every move earns ``step_reward``. Entering an exit also earns the exit's value and ends the
episode. A move into a wall or off the grid leaves the agent in place. With slip *p* the
agent moves in the chosen direction with probability 1 − 2*p* and slides to each side
with *p*, as in the slippery hall.

The book numbers its cells (x, y) from the bottom left, starting at 1; here cells are
(row, column) from the top left, starting at 0, as in the warehouse. :func:`aima_cell`
turns one into the other.

A :class:`GridWorld` is a model for planning only (``states``, ``actions``, ``outcomes``,
``is_terminal``); it has no ``reset`` or ``step``.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from introai.reinforcement.hall import _MOVES, _SIDES, ACTIONS, Outcome
from introai.world.warehouse import Cell


class GridWorld:
    """A grid with walls and exits, as an MDP."""

    actions: tuple[str, ...] = ACTIONS
    start: Cell | None = None

    def __init__(
        self,
        rows: int,
        cols: int,
        walls: Iterable[Cell],
        exits: Mapping[Cell, float],
        step_reward: float,
        slip: float,
    ) -> None:
        if not 0.0 <= slip <= 0.5:
            raise ValueError(f"slip must be between 0 and 0.5, got {slip}")
        self.rows, self.cols = rows, cols
        self.walls = frozenset(walls)
        for cell in exits:
            if not self._inside(cell) or cell in self.walls:
                raise ValueError(f"the exit {cell} must be a free cell of the grid")
        self.exits = dict(exits)
        self.step_reward = step_reward
        self.slip = slip
        self.states: list[Cell] = [
            (r, c) for r in range(rows) for c in range(cols) if (r, c) not in self.walls
        ]

    def _inside(self, cell: Cell) -> bool:
        return 0 <= cell[0] < self.rows and 0 <= cell[1] < self.cols

    def is_terminal(self, state: Cell) -> bool:
        """Whether ``state`` is an exit."""
        return state in self.exits

    def outcomes(self, state: Cell, action: str) -> list[Outcome]:
        """Every result of ``action`` in ``state``; equal results are merged."""
        if action not in _MOVES:
            raise ValueError(f"unknown action {action!r}; expected one of {', '.join(ACTIONS)}")
        left, right = _SIDES[action]
        merged: dict[tuple[Cell, float, bool], float] = {}
        for direction, p in ((action, 1 - 2 * self.slip), (left, self.slip), (right, self.slip)):
            if p <= 0:
                continue
            d_row, d_col = _MOVES[direction]
            target = (state[0] + d_row, state[1] + d_col)
            if not self._inside(target) or target in self.walls:
                target = state
            if target in self.exits and target != state:
                key = (target, self.step_reward + self.exits[target], True)
            else:
                key = (target, self.step_reward, False)
            merged[key] = merged.get(key, 0.0) + p
        return [Outcome(p, cell, reward, done) for (cell, reward, done), p in merged.items()]


def aima_cell(x: int, y: int) -> Cell:
    """The book's cell (x, y) of the 4 × 3 world as (row, column)."""
    return (3 - y, x - 1)


def aima_world(step_reward: float = -0.04, slip: float = 0.1) -> GridWorld:
    """The 4 × 3 world: a wall at (2, 2), exits +1 at (4, 3) and −1 at (4, 2)."""
    return GridWorld(
        rows=3,
        cols=4,
        walls=[aima_cell(2, 2)],
        exits={aima_cell(4, 3): 1.0, aima_cell(4, 2): -1.0},
        step_reward=step_reward,
        slip=slip,
    )
