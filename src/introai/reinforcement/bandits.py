"""Charging stations as a multi-armed bandit (lesson 8.1).

The robot drives to one of several charging stations. A station is free with a
probability the robot does not know: then the reward is 1. An occupied station means
``WAIT_MINUTES`` of waiting and a reward of 0. Stations are numbered from 0, like the
indices of a list.

All randomness goes through the ``random.Random`` passed in: one ``rng.random()`` per
charge.
"""

from __future__ import annotations

import random
from collections.abc import Sequence

FREE_PROBABILITIES: tuple[float, ...] = (0.45, 0.60, 0.75, 0.65, 0.35)
"""The chance that each station is free when the robot arrives. Station 2 is the best."""

WAIT_MINUTES = 20
"""Minutes the robot waits when it finds a station occupied."""

Change = tuple[int, int, float]
"""``(after_charges, station, new_probability)``: from charge number ``after_charges`` on
(counted from 0), the station is free with ``new_probability``."""


class ChargingStations:
    """Stations that are free with fixed probabilities, possibly changing over time.

    The object counts its own charges, so a change "after 500 charges" applies from the
    501st charge on. Use a fresh object, or ``reset()``, for every run.
    """

    def __init__(
        self,
        probabilities: Sequence[float] = FREE_PROBABILITIES,
        changes: Sequence[Change] = (),
    ) -> None:
        probabilities = tuple(float(p) for p in probabilities)
        if not probabilities:
            raise ValueError("there must be at least one station")
        for p in probabilities:
            if not 0.0 <= p <= 1.0:
                raise ValueError(f"a probability must be between 0 and 1, got {p}")
        for after, station, p in changes:
            if not 0 <= station < len(probabilities):
                raise ValueError(f"a change names station {station}, which does not exist")
            if not 0.0 <= p <= 1.0 or after < 0:
                raise ValueError(f"bad change {(after, station, p)}")
        self._base = probabilities
        self.changes: tuple[Change, ...] = tuple(sorted(changes))
        self.charges = 0

    def __len__(self) -> int:
        return len(self._base)

    def probabilities_at(self, charge_number: int) -> tuple[float, ...]:
        """The probabilities in force for the charge with this number (from 0)."""
        current = list(self._base)
        for after, station, p in self.changes:
            if charge_number >= after:
                current[station] = p
        return tuple(current)

    @property
    def probabilities(self) -> tuple[float, ...]:
        """The probabilities for the next charge."""
        return self.probabilities_at(self.charges)

    def charge(self, station: int, rng: random.Random) -> int:
        """Drive to ``station``: 1 if it is free, 0 if it is occupied."""
        if not isinstance(station, int) or not 0 <= station < len(self):
            raise ValueError(f"there is no station {station!r}; stations are 0 to {len(self) - 1}")
        p = self.probabilities_at(self.charges)[station]
        self.charges += 1
        return 1 if rng.random() < p else 0

    def reset(self) -> None:
        """Start counting charges again from 0."""
        self.charges = 0


def stations() -> ChargingStations:
    """The five stations of lesson 8.1."""
    return ChargingStations(FREE_PROBABILITIES)


def queue_change() -> ChargingStations:
    """The same stations, but after 500 charges a queue forms at station 2 (0.75 → 0.30)."""
    return ChargingStations(FREE_PROBABILITIES, changes=((500, 2, 0.30),))


def regret_curve(stations: ChargingStations, choices: Sequence[int]) -> list[float]:
    """Cumulative expected regret: the sum of (best probability − chosen probability).

    Each charge is measured with the probabilities in force at its time.
    """
    total, curve = 0.0, []
    for number, station in enumerate(choices):
        current = stations.probabilities_at(number)
        total += max(current) - current[station]
        curve.append(total)
    return curve


def thompson(estimates: Sequence[float], counts: Sequence[int], rng: random.Random) -> int:
    """Thompson sampling: draw a plausible probability for each station, take the largest.

    The belief about a station that was free *s* times out of *n* is the Beta(1 + *s*,
    1 + *n* − *s*) distribution. This reads *s* as ``round(estimate · count)``, which holds
    for 0/1 rewards and estimates that are means (not for a constant step). Ties go to the
    lowest number.
    """
    draws = []
    for estimate, count in zip(estimates, counts, strict=True):
        successes = round(estimate * count)
        draws.append(rng.betavariate(1 + successes, 1 + count - successes))
    return max(range(len(draws)), key=draws.__getitem__)


def minutes_waited(rewards: Sequence[int]) -> int:
    """The minutes lost at occupied stations."""
    return WAIT_MINUTES * sum(1 for r in rewards if r == 0)
