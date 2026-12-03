"""Lesson 4.6: boids and emergence.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: compute one robot's steering by hand, and the polarization of a small fleet.
Part B: implement the three rules, the new velocity, one step of the fleet and the
polarization.

Check your work from the repository root:

    uv run pytest modules/04_nature_inspired/06_boids
"""

from introai.swarm import Hall, Robot, Rules

# ---------------------------------------------------------------------------------------
# Part A: compute it by hand.
# The robots and the rules are in the lesson, section "Your turn".
# ---------------------------------------------------------------------------------------

# The numbers (indices in the fleet) of the robots M sees, in increasing order.
NEIGHBOURS: list[int] | None = None

# The three rules for M and its new velocity, (x, y), rounded to three decimals.
SEPARATION: list[float | None] = [None, None]
ALIGNMENT: list[float | None] = [None, None]
COHESION: list[float | None] = [None, None]
NEW_VELOCITY: list[float | None] = [None, None]

# The polarization of the second fleet in "Your turn", rounded to three decimals.
POLARIZATION: float | None = None


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a vector is a tuple (x, y) of floats; robot.position and robot.velocity are vectors;
#   - the hall is a loop: measure every offset and distance with hall.offset(p, q) and
#     hall.distance(p, q), never with q − p;
#   - move a robot only with hall.move(position, velocity), which returns a new Robot;
#   - rules.radius, rules.personal_space, rules.separation, rules.alignment,
#     rules.cohesion, rules.min_speed and rules.max_speed hold the parameters.
# ---------------------------------------------------------------------------------------


def neighbours(hall: Hall, fleet: list[Robot], i: int, radius: float) -> list[int]:
    """The indices of the robots that robot i sees, in increasing order.

    Robot i sees robot j ≠ i when hall.distance between their positions is less than
    radius (a robot exactly at the radius is not seen). A robot never sees itself.
    """
    raise NotImplementedError(
        "TODO: implement neighbours in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def separation(
    hall: Hall, me: Robot, others: list[Robot], personal_space: float
) -> tuple[float, float]:
    """Σ −d / |d|² over the others closer than personal_space.

    d = hall.offset(me.position, other.position). A robot on the very same spot
    (|d| = 0) has no direction and is skipped. No such robots: (0.0, 0.0).
    """
    raise NotImplementedError(
        "TODO: implement separation in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def alignment(me: Robot, others: list[Robot]) -> tuple[float, float]:
    """The others' mean velocity minus me.velocity. No others: (0.0, 0.0)."""
    raise NotImplementedError(
        "TODO: implement alignment in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def cohesion(hall: Hall, me: Robot, others: list[Robot]) -> tuple[float, float]:
    """The mean of hall.offset(me.position, other.position) over the others.

    It points from me to the others' centre, measured the short way on the loop.
    No others: (0.0, 0.0).
    """
    raise NotImplementedError(
        "TODO: implement cohesion in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def new_velocity(hall: Hall, fleet: list[Robot], i: int, rules: Rules) -> tuple[float, float]:
    """Robot i's velocity after steering.

    The others are the robots that robot i sees (neighbours with rules.radius).
    v + rules.separation·S + rules.alignment·A + rules.cohesion·C, where S, A and C are
    the three rules (separation with rules.personal_space). Then limit the speed: above
    rules.max_speed scale the vector down to it, below rules.min_speed scale it up to it,
    keeping its direction. If the steered velocity is exactly (0, 0), keep the old one.
    """
    raise NotImplementedError(
        "TODO: implement new_velocity in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def step(hall: Hall, fleet: list[Robot], rules: Rules) -> list[Robot]:
    """The fleet after one step, as a new list; the fleet you are given stays unchanged.

    All robots decide at the same time: compute every new velocity from the same,
    unchanged fleet first; then move every robot with its new velocity (hall.move).
    """
    raise NotImplementedError(
        "TODO: implement step in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def polarization(fleet: list[Robot]) -> float:
    """|Σ vᵢ / |vᵢ|| / N: the length of the sum of the robots' headings, divided by N.

    Each velocity is first divided by its own length, so only directions count, not
    speeds. Every robot is moving. 1 means all robots head the same way.
    """
    raise NotImplementedError(
        "TODO: implement polarization in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
