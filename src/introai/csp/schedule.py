"""The warehouse delivery day: trucks to unload at ramps, in whole hours.

A day has opening hours, ramps (some of them refrigerated) and deliveries. Each
delivery takes a number of hours, may need a refrigerated ramp and may need one
of the forklifts. Some deliveries must finish before others start.

A schedule maps each delivery's name to ``(ramp name, start hour)``. A delivery
of duration ``d`` that starts at ``s`` occupies the hours ``[s, s + d)``, so one
that ends at 10 and one that starts at 10 do not overlap. A schedule is valid
when it keeps five rules:

1. **hours:** every delivery starts no earlier than ``opens`` and ends no later
   than ``closes``;
2. **cold:** a refrigerated delivery is unloaded at a refrigerated ramp (other
   deliveries may use any ramp);
3. **ramp:** two deliveries at the same ramp do not overlap;
4. **order:** for every pair ``(a, b)`` in ``precedence``, ``a`` ends no later
   than ``b`` starts;
5. **forklift:** two deliveries that need the same forklift do not overlap,
   whatever their ramps.

A delivery may also have an arrival hour (``arrives``, lesson 4.5): its truck
comes then, so the delivery cannot start earlier (rule **arrival**). Without it
the truck is there when the day opens.

Days are stored as TOML files in ``data/schedules/`` (see :data:`DAYS_DIR`).
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

DAYS_DIR = Path(__file__).resolve().parents[3] / "data" / "schedules"


@dataclass(frozen=True)
class Ramp:
    """A ramp where trucks are unloaded."""

    name: str
    refrigerated: bool = False


@dataclass(frozen=True)
class Delivery:
    """A truck to unload: how many hours it takes and what it needs."""

    name: str
    duration: int
    refrigerated: bool = False
    forklift: str | None = None
    arrives: int | None = None


@dataclass(frozen=True)
class DeliveryDay:
    """One day at the warehouse: opening hours, ramps, deliveries and their order."""

    opens: int
    closes: int
    ramps: tuple[Ramp, ...]
    deliveries: tuple[Delivery, ...]
    precedence: tuple[tuple[str, str], ...] = ()

    def __post_init__(self):
        object.__setattr__(self, "ramps", tuple(self.ramps))
        object.__setattr__(self, "deliveries", tuple(self.deliveries))
        object.__setattr__(self, "precedence", tuple(tuple(p) for p in self.precedence))
        if self.closes <= self.opens:
            raise ValueError(f"the day closes at {self.closes}, not after it opens at {self.opens}")
        if not self.ramps:
            raise ValueError("a day needs at least one ramp")
        for kind, items in (("ramp", self.ramps), ("delivery", self.deliveries)):
            names = [item.name for item in items]
            for name in names:
                if names.count(name) > 1:
                    raise ValueError(f"the {kind} {name!r} appears twice")
        hours = self.closes - self.opens
        for delivery in self.deliveries:
            if delivery.duration < 1:
                raise ValueError(f"{delivery.name} must take at least 1 hour")
            if delivery.duration > hours:
                raise ValueError(
                    f"{delivery.name} takes {delivery.duration} hours, longer than the day "
                    f"({self.opens}–{self.closes})"
                )
            if delivery.arrives is not None:
                if delivery.arrives < self.opens:
                    raise ValueError(
                        f"{delivery.name} arrives at {delivery.arrives}, before the day opens "
                        f"at {self.opens}"
                    )
                if delivery.arrives + delivery.duration > self.closes:
                    raise ValueError(
                        f"{delivery.name} arrives at {delivery.arrives}, too late to be unloaded "
                        f"before {self.closes}"
                    )
        known = {delivery.name for delivery in self.deliveries}
        for pair in self.precedence:
            if len(pair) != 2:
                raise ValueError(f"a precedence pair has two names, got {pair!r}")
            for name in pair:
                if name not in known:
                    raise ValueError(f"precedence names {name!r}, which is not a delivery")

    def delivery(self, name: str) -> Delivery:
        """The delivery with this name."""
        return next(d for d in self.deliveries if d.name == name)

    def arrival(self, delivery: Delivery) -> int:
        """The hour the delivery's truck arrives: ``arrives``, or the opening hour."""
        return self.opens if delivery.arrives is None else delivery.arrives

    def ramp(self, name: str) -> Ramp:
        """The ramp with this name."""
        return next(r for r in self.ramps if r.name == name)

    @classmethod
    def from_file(cls, path: str | Path) -> DeliveryDay:
        """Load a day from a TOML file such as ``data/schedules/small.toml``."""
        with open(path, "rb") as file:
            data = tomllib.load(file)
        _only(data, {"opens", "closes", "precedence", "ramps", "deliveries"}, "the day")
        ramps = []
        for item in data.get("ramps", []):
            _only(item, {"name", "refrigerated"}, "a ramp")
            ramps.append(Ramp(item["name"], bool(item.get("refrigerated", False))))
        deliveries = []
        for item in data.get("deliveries", []):
            _only(item, {"name", "duration", "refrigerated", "forklift", "arrives"}, "a delivery")
            arrives = item.get("arrives")
            deliveries.append(
                Delivery(
                    item["name"],
                    int(item["duration"]),
                    bool(item.get("refrigerated", False)),
                    item.get("forklift"),
                    None if arrives is None else int(arrives),
                )
            )
        return cls(
            int(data["opens"]),
            int(data["closes"]),
            tuple(ramps),
            tuple(deliveries),
            tuple(tuple(pair) for pair in data.get("precedence", [])),
        )


def _only(table: dict, allowed: set[str], what: str) -> None:
    unknown = sorted(set(table) - allowed)
    if unknown:
        raise ValueError(f"{what} has unknown keys {unknown}; allowed: {sorted(allowed)}")
