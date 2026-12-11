"""The slippery hall: a warehouse map with puddles, as a Markov decision process (lesson 8.2).

Maps use the characters of module 2 (``#``, ``.``, ``R``, ``D``, ``P``, ``~``) plus ``W``
for a puddle::

    ############
    #..........#
    #..........#
    #R........D#
    #WWWWWWWWWW#
    ############

The robot chooses one of the moves ``N``, ``E``, ``S``, ``W``. With slip *p* it moves in
the chosen direction with probability 1 − 2*p* and slides to each side with *p*. A move
into a wall leaves it in place and costs 1; entering a slow zone costs 3, any other cell 1.
Entering a puddle short-circuits the robot: it costs ``splash`` and ends the episode.
Reaching the dock ends the episode too. Rewards are minus costs.

A :class:`Hall` is both the model (``outcomes``, for planning) and the environment
(``reset`` and ``step``, for learning). ``step`` draws one ``rng.random()`` per step.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, replace
from pathlib import Path

from introai.world.warehouse import Cell, WarehouseMap

_DATA = Path(__file__).resolve().parents[3] / "data"
PUDDLES_DIR = _DATA / "puddles"
MAPS_DIR = _DATA / "maps"

SPLASH = 50
"""The cost of driving into a puddle."""

ACTIONS: tuple[str, ...] = ("N", "E", "S", "W")
_MOVES: dict[str, tuple[int, int]] = {"N": (-1, 0), "E": (0, 1), "S": (1, 0), "W": (0, -1)}
_SIDES: dict[str, tuple[str, str]] = {"N": ("W", "E"), "E": ("N", "S"), "S": ("E", "W"),
                                      "W": ("S", "N")}  # fmt: skip


@dataclass(frozen=True)
class Outcome:
    """One possible result of an action: where the robot ends up, and how likely it is."""

    probability: float
    next_state: Cell
    reward: float
    done: bool


@dataclass(frozen=True)
class HallMap:
    """A warehouse map with puddles. ``warehouse`` reads puddles as free floor."""

    warehouse: WarehouseMap
    puddles: frozenset[Cell]

    @classmethod
    def from_text(cls, text: str) -> HallMap:
        """Parse a map; errors are reported as in module 2."""
        warehouse = WarehouseMap.from_text(text.replace("W", "."))
        lines = [line.rstrip() for line in text.lstrip("﻿").splitlines()]
        while lines and not lines[0]:
            lines.pop(0)
        puddles = {
            (row, col)
            for row, line in enumerate(lines)
            for col, char in enumerate(line)
            if char == "W"
        }
        return cls(warehouse, frozenset(puddles))

    @classmethod
    def from_file(cls, path: str | Path) -> HallMap:
        """Read a map from a text file (UTF-8, with or without a BOM)."""
        try:
            text = Path(path).read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            raise ValueError(f"cannot read {path}: save the map as UTF-8 text") from None
        return cls.from_text(text)

    @property
    def rows(self) -> int:
        return self.warehouse.rows

    @property
    def cols(self) -> int:
        return self.warehouse.cols

    @property
    def walls(self) -> frozenset[Cell]:
        return self.warehouse.walls

    @property
    def slow(self) -> frozenset[Cell]:
        return self.warehouse.slow

    @property
    def start(self) -> Cell:
        return self.warehouse.start

    @property
    def dock(self) -> Cell:
        return self.warehouse.dock

    def without_puddles(self) -> WarehouseMap:
        """The map with puddles turned into walls: what A* of module 2 plans on."""
        return replace(self.warehouse, walls=self.warehouse.walls | self.puddles)


class Hall:
    """The hall as an MDP and as an environment for learning."""

    actions: tuple[str, ...] = ACTIONS

    def __init__(self, hall_map: HallMap, slip: float = 0.0, splash: float = SPLASH) -> None:
        if not 0.0 <= slip <= 0.5:
            raise ValueError(f"slip must be between 0 and 0.5, got {slip}")
        self.map = hall_map
        self.slip = slip
        self.splash = splash
        self.start: Cell = hall_map.start
        self.dock: Cell = hall_map.dock
        self.states: list[Cell] = sorted(
            (row, col)
            for row in range(hall_map.rows)
            for col in range(hall_map.cols)
            if hall_map.warehouse.is_free((row, col)) and (row, col) not in hall_map.puddles
        )
        self._state: Cell | None = None
        self._done = False

    def is_terminal(self, state: Cell) -> bool:
        """Whether an episode ends in ``state`` (the dock or a puddle)."""
        return state == self.dock or state in self.map.puddles

    def outcomes(self, state: Cell, action: str) -> list[Outcome]:
        """Every result of ``action`` in ``state``; equal results are merged."""
        if action not in _MOVES:
            raise ValueError(f"unknown action {action!r}; expected one of {', '.join(ACTIONS)}")
        left, right = _SIDES[action]
        merged: dict[tuple[Cell, float, bool], float] = {}
        for direction, p in ((action, 1 - 2 * self.slip), (left, self.slip), (right, self.slip)):
            if p <= 0:
                continue
            key = self._result(state, direction)
            merged[key] = merged.get(key, 0.0) + p
        return [Outcome(p, cell, reward, done) for (cell, reward, done), p in merged.items()]

    def _result(self, state: Cell, direction: str) -> tuple[Cell, float, bool]:
        d_row, d_col = _MOVES[direction]
        target = (state[0] + d_row, state[1] + d_col)
        if not self.map.warehouse.is_free(target):
            return state, -1, False
        if target in self.map.puddles:
            return target, -self.splash, True
        return target, -self.map.warehouse.cost(target), target == self.dock

    def reset(self) -> Cell:
        """Start a new episode at ``R``."""
        self._state = self.start
        self._done = False
        return self._state

    def step(self, action: str, rng: random.Random) -> tuple[Cell, float, bool]:
        """Take ``action``: returns the next state, the reward and whether the episode ended."""
        if self._state is None or self._done:
            raise RuntimeError("the episode has ended (or not started): call reset() first")
        outcomes = self.outcomes(self._state, action)
        x = rng.random()
        chosen = outcomes[-1]
        for outcome in outcomes:
            if x < outcome.probability:
                chosen = outcome
                break
            x -= outcome.probability
        self._state = chosen.next_state
        self._done = chosen.done
        return chosen.next_state, chosen.reward, chosen.done


def load_hall(name: str, slip: float = 0.0, splash: float = SPLASH) -> Hall:
    """The hall ``data/puddles/NAME.txt``, or the module 2 map ``data/maps/NAME.txt``."""
    path = PUDDLES_DIR / f"{name}.txt"
    if not path.exists():
        path = MAPS_DIR / f"{name}.txt"
    if not path.exists():
        raise ValueError(f"no map named {name!r} in data/puddles or data/maps")
    return Hall(HallMap.from_file(path), slip=slip, splash=splash)
