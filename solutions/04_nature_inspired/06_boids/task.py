"""Lesson 4.6: boids and emergence.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: compute one robot's steering by hand, and the polarization of a small fleet.
Part B: implement the three rules, the new velocity, one step of the fleet and the
polarization.

Check your work from the repository root:

    uv run pytest modules/04_nature_inspired/06_boids
"""

import math

from introai.swarm import Hall, Robot, Rules

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

NEIGHBOURS: list[int] | None = [1, 2, 3]

SEPARATION: list[float | None] = [0.0, -2.0]
ALIGNMENT: list[float | None] = [0.1, -0.1]
COHESION: list[float | None] = [0.0, -0.5]
NEW_VELOCITY: list[float | None] = [0.212, -0.212]

POLARIZATION: float | None = 0.5


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def neighbours(hall: Hall, fleet: list[Robot], i: int, radius: float) -> list[int]:
    """The indices of the robots that robot i sees, in increasing order."""
    me = fleet[i].position
    return [
        j for j, other in enumerate(fleet) if j != i and hall.distance(me, other.position) < radius
    ]


def separation(
    hall: Hall, me: Robot, others: list[Robot], personal_space: float
) -> tuple[float, float]:
    """Σ −d / |d|² over the others closer than personal_space."""
    sx = sy = 0.0
    for other in others:
        dx, dy = hall.offset(me.position, other.position)
        d2 = dx * dx + dy * dy
        if 0 < d2 < personal_space**2:
            sx -= dx / d2
            sy -= dy / d2
    return sx, sy


def alignment(me: Robot, others: list[Robot]) -> tuple[float, float]:
    """The others' mean velocity minus me.velocity."""
    if not others:
        return 0.0, 0.0
    mean_x = sum(other.velocity[0] for other in others) / len(others)
    mean_y = sum(other.velocity[1] for other in others) / len(others)
    return mean_x - me.velocity[0], mean_y - me.velocity[1]


def cohesion(hall: Hall, me: Robot, others: list[Robot]) -> tuple[float, float]:
    """The mean offset from me to the others."""
    if not others:
        return 0.0, 0.0
    offsets = [hall.offset(me.position, other.position) for other in others]
    return (
        sum(dx for dx, _ in offsets) / len(offsets),
        sum(dy for _, dy in offsets) / len(offsets),
    )


def new_velocity(hall: Hall, fleet: list[Robot], i: int, rules: Rules) -> tuple[float, float]:
    """Robot i's velocity after steering, with its speed limited."""
    me = fleet[i]
    others = [fleet[j] for j in neighbours(hall, fleet, i, rules.radius)]
    s = separation(hall, me, others, rules.personal_space)
    a = alignment(me, others)
    c = cohesion(hall, me, others)
    vx = me.velocity[0] + rules.separation * s[0] + rules.alignment * a[0] + rules.cohesion * c[0]
    vy = me.velocity[1] + rules.separation * s[1] + rules.alignment * a[1] + rules.cohesion * c[1]
    speed = math.hypot(vx, vy)
    if speed == 0:
        return me.velocity
    if speed > rules.max_speed:
        return vx * rules.max_speed / speed, vy * rules.max_speed / speed
    if speed < rules.min_speed:
        return vx * rules.min_speed / speed, vy * rules.min_speed / speed
    return vx, vy


def step(hall: Hall, fleet: list[Robot], rules: Rules) -> list[Robot]:
    """The fleet after one step: first all new velocities, then all moves."""
    velocities = [new_velocity(hall, fleet, i, rules) for i in range(len(fleet))]
    return [hall.move(robot.position, v) for robot, v in zip(fleet, velocities)]


def polarization(fleet: list[Robot]) -> float:
    """The length of the sum of the robots' headings, divided by their number."""
    sx = sy = 0.0
    for robot in fleet:
        speed = math.hypot(*robot.velocity)
        sx += robot.velocity[0] / speed
        sy += robot.velocity[1] / speed
    return math.hypot(sx, sy) / len(fleet)
