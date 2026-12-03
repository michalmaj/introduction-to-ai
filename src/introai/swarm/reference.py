"""Reference boids: the three rules, one step of the fleet and the measures (lesson 4.6).

The rules of Reynolds (1987), as the lesson states them. For robot ``me`` and the
robots it sees (``others``), with ``d = hall.offset(me.position, other.position)``:

- **separation:** Σ −d / |d|² over the others closer than the personal space, so a
  closer robot pushes harder;
- **alignment:** the others' mean velocity minus ``me.velocity``;
- **cohesion:** the mean of the offsets, the direction to the others' centre.

Each rule gives ``(0.0, 0.0)`` when there are no others. The new velocity is the old
one plus the weighted rules, with its speed kept between the limits. The step is
synchronous: every robot decides from the same picture of the fleet.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence

from introai.swarm.fleet import Robot, Rules, Vector

ZERO: Vector = (0.0, 0.0)


def neighbours(hall, fleet: Sequence[Robot], i: int, radius: float) -> list[int]:
    """The indices of the robots that robot ``i`` sees: closer than ``radius``, not itself."""
    me = fleet[i].position
    seen = []
    for j, other in enumerate(fleet):
        if j != i:
            dx, dy = hall.offset(me, other.position)
            if dx * dx + dy * dy < radius * radius:
                seen.append(j)
    return seen


def separation(hall, me: Robot, others: Sequence[Robot], personal_space: float) -> Vector:
    """Σ −d / |d|² over the others closer than ``personal_space`` (but not on the same spot)."""
    sx = sy = 0.0
    for other in others:
        dx, dy = hall.offset(me.position, other.position)
        d2 = dx * dx + dy * dy
        if 0 < d2 < personal_space * personal_space:
            sx -= dx / d2
            sy -= dy / d2
    return sx, sy


def alignment(me: Robot, others: Sequence[Robot]) -> Vector:
    """The others' mean velocity minus ``me.velocity``."""
    if not others:
        return ZERO
    mx = sum(o.velocity[0] for o in others) / len(others)
    my = sum(o.velocity[1] for o in others) / len(others)
    return mx - me.velocity[0], my - me.velocity[1]


def cohesion(hall, me: Robot, others: Sequence[Robot]) -> Vector:
    """The mean offset from ``me`` to the others (measured the short way on the loop)."""
    if not others:
        return ZERO
    offsets = [hall.offset(me.position, o.position) for o in others]
    return (
        sum(dx for dx, _ in offsets) / len(others),
        sum(dy for _, dy in offsets) / len(others),
    )


def limit_speed(v: Vector, old: Vector, min_speed: float, max_speed: float) -> Vector:
    """``v`` with its speed kept in [min_speed, max_speed]; exactly zero keeps ``old``."""
    speed = math.hypot(*v)
    if speed == 0:
        return old
    if speed > max_speed:
        return v[0] * max_speed / speed, v[1] * max_speed / speed
    if speed < min_speed:
        return v[0] * min_speed / speed, v[1] * min_speed / speed
    return v


def new_velocity(hall, fleet: Sequence[Robot], i: int, rules: Rules) -> Vector:
    """Robot ``i``'s velocity after steering: v + the weighted rules, speed limited."""
    me = fleet[i]
    others = [fleet[j] for j in neighbours(hall, fleet, i, rules.radius)]
    s = separation(hall, me, others, rules.personal_space)
    a = alignment(me, others)
    c = cohesion(hall, me, others)
    v = (
        me.velocity[0] + rules.separation * s[0] + rules.alignment * a[0] + rules.cohesion * c[0],
        me.velocity[1] + rules.separation * s[1] + rules.alignment * a[1] + rules.cohesion * c[1],
    )
    return limit_speed(v, me.velocity, rules.min_speed, rules.max_speed)


def step(hall, fleet: Sequence[Robot], rules: Rules) -> list[Robot]:
    """The fleet after one step: all new velocities first, then every robot moves."""
    velocities = [new_velocity(hall, fleet, i, rules) for i in range(len(fleet))]
    return [hall.move(robot.position, v) for robot, v in zip(fleet, velocities, strict=True)]


def polarization(fleet: Sequence[Robot]) -> float:
    """|Σ vᵢ / |vᵢ|| / N: 1 when all robots head the same way, near 0 when they do not.

    Only headings count, not speeds. Every robot must be moving.
    """
    sx = sy = 0.0
    for robot in fleet:
        speed = math.hypot(*robot.velocity)
        sx += robot.velocity[0] / speed
        sy += robot.velocity[1] / speed
    return math.hypot(sx, sy) / len(fleet)


def simulate(
    hall, fleet: Sequence[Robot], rules: Rules, steps: int
) -> tuple[list[Robot], list[float]]:
    """Run ``steps`` steps; return the final fleet and the polarization after each step.

    ``history[0]`` is the polarization of the starting fleet.
    """
    fleet = list(fleet)
    history = [polarization(fleet)]
    for _ in range(steps):
        fleet = step(hall, fleet, rules)
        history.append(polarization(fleet))
    return fleet, history


def groups(hall, fleet: Sequence[Robot], radius: float) -> int:
    """How many groups the fleet forms: robots that see each other, directly or through others."""
    unseen = set(range(len(fleet)))
    count = 0
    while unseen:
        count += 1
        stack = [unseen.pop()]
        while stack:
            i = stack.pop()
            for j in neighbours(hall, fleet, i, radius):
                if j in unseen:
                    unseen.remove(j)
                    stack.append(j)
    return count


def closest_distance(hall, fleet: Sequence[Robot]) -> float:
    """The distance between the two closest robots."""
    return min(
        hall.distance(a.position, b.position) for i, a in enumerate(fleet) for b in fleet[i + 1 :]
    )


def with_heading_noise(fleet: Sequence[Robot], rng: random.Random, eta: float) -> list[Robot]:
    """Every robot turned by a random angle from [−eta/2, eta/2] radians; speeds unchanged."""
    noisy = []
    for robot in fleet:
        angle = rng.uniform(-eta / 2, eta / 2)
        c, s = math.cos(angle), math.sin(angle)
        vx, vy = robot.velocity
        noisy.append(Robot(robot.position, (vx * c - vy * s, vx * s + vy * c)))
    return noisy
