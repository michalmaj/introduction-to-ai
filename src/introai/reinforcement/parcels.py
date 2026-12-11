"""The parcel world of lesson 1.2 as an environment for learning (lesson 8.2).

The robot collects parcels with the actions of lesson 1.2 (``N``, ``E``, ``S``, ``W``,
``PICK``, ``WAIT``). The reward is the change of the 1.2 score: −1 for an action, +10 for
a parcel picked up (so a successful ``PICK`` gives +9). An episode ends when every parcel
has been collected.

The state the learner sees is a choice:

- ``"full"``: the robot's cell and the parcels still lying, ``(cell, frozenset)``;
- ``"cell"``: the robot's cell only. It does not say which parcels are already gone, so it
  breaks the Markov property.
"""

from __future__ import annotations

import random
from collections import deque
from collections.abc import Callable, Hashable

from introai.agents.world import ACTIONS, PARCEL_REWARD, ParcelWorld
from introai.world.warehouse import WarehouseMap


class ParcelTask:
    """The parcel world with ``reset`` and ``step(action, rng)``; ``rng`` is not used."""

    actions: tuple[str, ...] = ACTIONS

    def __init__(self, warehouse: WarehouseMap, state: str = "full") -> None:
        if state not in ("full", "cell"):
            raise ValueError(f"state must be 'full' or 'cell', got {state!r}")
        self.warehouse = warehouse
        self.state_kind = state
        self.world: ParcelWorld | None = None

    def _state(self) -> Hashable:
        assert self.world is not None
        if self.state_kind == "full":
            return (self.world.robot, frozenset(self.world.parcels))
        return self.world.robot

    def reset(self) -> Hashable:
        """Start a new episode with every parcel in place."""
        self.world = ParcelWorld(self.warehouse)
        return self._state()

    def step(self, action: str, rng: random.Random | None) -> tuple[Hashable, int, bool]:
        """Take ``action``: the next state, the change of the score, and whether all is done."""
        if self.world is None or self.world.done:
            raise RuntimeError("the episode has ended (or not started): call reset() first")
        before = self.world.score
        self.world.step(action)
        return self._state(), self.world.score - before, self.world.done


def parcel_optimum(warehouse: WarehouseMap) -> int:
    """The best possible 1.2 score: breadth-first search over (cell, parcels left)."""
    start = (warehouse.start, frozenset(warehouse.parcels))
    seen = {start}
    queue = deque([(start, 0)])
    while queue:
        (cell, left), steps = queue.popleft()
        if not left:
            return PARCEL_REWARD * len(warehouse.parcels) - steps
        for action in ACTIONS:
            world = ParcelWorld(warehouse)
            world.robot, world.parcels = cell, set(left)
            world.step(action)
            state = (world.robot, frozenset(world.parcels))
            if state not in seen:
                seen.add(state)
                queue.append((state, steps + 1))
    raise ValueError("some parcel cannot be reached")


def run_greedy(
    env: ParcelTask, policy: Callable[[Hashable], str], max_steps: int
) -> tuple[int, int]:
    """Follow ``policy`` from a fresh episode; returns the 1.2 score and the parcels collected."""
    state = env.reset()
    for _ in range(max_steps):
        state, _, done = env.step(policy(state), None)
        if done:
            break
    assert env.world is not None
    return env.world.score, env.world.collected
