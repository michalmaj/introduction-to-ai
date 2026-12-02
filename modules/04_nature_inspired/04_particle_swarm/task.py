"""Lesson 4.4: particle swarm optimization.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: compute one particle's step by hand.
Part B: implement update_velocity, move and pso.

Check your work from the repository root:

    uv run pytest modules/04_nature_inspired/04_particle_swarm
"""

import random

from introai.optimize.continuous import ContinuousProblem

# ---------------------------------------------------------------------------------------
# Part A: compute it by hand.
# The particle and its numbers are in the lesson, section "Your turn".
# ---------------------------------------------------------------------------------------

# The particle's new velocity, one number per dimension, rounded to two decimals.
VELOCITY_AFTER: list[float | None] = [None, None]

# The particle's new position, after clipping to the bounds.
POSITION_AFTER: list[float | None] = [None, None]


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a position and a velocity are lists of floats, one per dimension;
#   - problem.bounds lists the (low, high) range of each dimension, problem.dim their
#     number;
#   - measure positions only with problem.cost(x): the tests count these measurements;
#   - every random choice uses the rng you are given, never the random module.
# ---------------------------------------------------------------------------------------


def update_velocity(
    v: list[float],
    x: list[float],
    p: list[float],
    g: list[float],
    r1: list[float],
    r2: list[float],
    w: float,
    c1: float,
    c2: float,
) -> list[float]:
    """The new velocity, dimension by dimension: w·v + c1·r1·(p − x) + c2·r2·(g − x).

    ``p`` is the particle's own best position and ``g`` the swarm's best; ``r1`` and
    ``r2`` hold one random number per dimension. Return a new list.
    """
    raise NotImplementedError(
        "TODO: implement update_velocity in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def move(x: list[float], v: list[float], bounds: list[tuple[float, float]]) -> list[float]:
    """The new position x + v, with each coordinate clipped to its (low, high) bounds."""
    raise NotImplementedError(
        "TODO: implement move in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def pso(
    problem: ContinuousProblem,
    particles: int,
    iterations: int,
    rng: random.Random,
    w: float = 0.7298,
    c1: float = 1.49618,
    c2: float = 1.49618,
) -> tuple[list[float], list[float]]:
    """Particle swarm optimization; return (the swarm's best position, history).

    Start: every particle at a position drawn with rng.uniform(low, high) in each
    dimension, with velocity 0; measure all of them. Then in every iteration, for each
    particle in turn: draw r1 and r2 (one rng.random() per dimension each), update the
    velocity, move, measure, and update the particle's best and the swarm's best.
    history[k] is the swarm's best cost after iteration k (k = 0: the initial swarm).
    """
    raise NotImplementedError(
        "TODO: implement pso in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
