"""Mutant: every new position is measured twice.

Violated requirement: one measurement per move; the measurements are the budget.
Common mistake in the lesson: "Measuring the same position twice".
"""

import random

from introai.optimize.continuous import ContinuousProblem

CAUGHT_BY = ("test_pso_measures_each_move_once",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

VELOCITY_AFTER: list[float | None] = [2.3, 2.65]

POSITION_AFTER: list[float | None] = [6.3, 12.0]


# ---------------------------------------------------------------------------------------
# Part B: implementation.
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
    """The new velocity, dimension by dimension: w·v + c1·r1·(p − x) + c2·r2·(g − x)."""
    return [
        w * v[d] + c1 * r1[d] * (p[d] - x[d]) + c2 * r2[d] * (g[d] - x[d]) for d in range(len(v))
    ]


def move(x: list[float], v: list[float], bounds: list[tuple[float, float]]) -> list[float]:
    """The new position x + v, with each coordinate clipped to its (low, high) bounds."""
    return [min(high, max(low, x[d] + v[d])) for d, (low, high) in enumerate(bounds)]


def pso(
    problem: ContinuousProblem,
    particles: int,
    iterations: int,
    rng: random.Random,
    w: float = 0.7298,
    c1: float = 1.49618,
    c2: float = 1.49618,
) -> tuple[list[float], list[float]]:
    """Particle swarm optimization; return (the swarm's best position, history)."""
    dim = problem.dim
    positions = [[rng.uniform(low, high) for low, high in problem.bounds] for _ in range(particles)]
    velocities = [[0.0] * dim for _ in range(particles)]
    own_best = [list(x) for x in positions]
    own_cost = [problem.cost(x) for x in positions]
    first = own_cost.index(min(own_cost))
    swarm_best, swarm_cost = list(own_best[first]), own_cost[first]
    history = [swarm_cost]
    for _ in range(iterations):
        for i in range(particles):
            r1 = [rng.random() for _ in range(dim)]
            r2 = [rng.random() for _ in range(dim)]
            velocities[i] = update_velocity(
                velocities[i], positions[i], own_best[i], swarm_best, r1, r2, w, c1, c2
            )
            positions[i] = move(positions[i], velocities[i], problem.bounds)
            problem.cost(positions[i])  # measured once to check, then again
            cost = problem.cost(positions[i])
            if cost < own_cost[i]:
                own_best[i], own_cost[i] = list(positions[i]), cost
                if cost < swarm_cost:
                    swarm_best, swarm_cost = list(positions[i]), cost
        history.append(swarm_cost)
    return swarm_best, history
