"""Forklift herd optimization (FHO): an invented "new" algorithm to take apart (lesson 4.7).

FHO does not exist. It was made up for lesson 4.7 and is written the way many
metaphor-based algorithms are: in the words of its metaphor. A herd of forklifts
looks for the best spot in the hall. Each forklift has a location and a momentum,
remembers its favourite spot, and listens to the dispatcher's beacon, the best spot
any forklift has found. Every shift its momentum fades with fatigue and is pulled
towards the favourite spot and the beacon, each pull scaled by the driver's mood.
Every ``recharge_every`` shifts the forklift with the worst favourite spot goes to
recharge and comes back at a random spot, having forgotten its favourite.

Rewritten in standard notation, everything except the recharge is particle swarm
optimization from lesson 4.4 (``introai.optimize.reference.pso``): without recharge
the two give the same numbers, seed by seed.
"""

from __future__ import annotations

import random
from collections.abc import Sequence

FATIGUE = 0.7298
"""How much momentum is left after a shift."""

KAPPA = 0.74809
"""Half of the strength of each pull (towards the favourite spot and the beacon)."""

FHO_AS_PSO = {
    "location": "x",
    "momentum": "v",
    "favourite_spot": "p",
    "beacon": "g",
    "fatigue": "w",
    "first_mood": "r1",
    "second_mood": "r2",
}
"""What each FHO term is in particle swarm optimization (the answer to Part A of 4.7)."""


def new_momentum(
    momentum: Sequence[float],
    location: Sequence[float],
    favourite_spot: Sequence[float],
    beacon: Sequence[float],
    first_mood: Sequence[float],
    second_mood: Sequence[float],
    fatigue: float = FATIGUE,
) -> list[float]:
    """fatigue·M + 2κ·mood₁·(F − L) + 2κ·mood₂·(D − L), axis by axis."""
    return [
        fatigue * m + 2 * KAPPA * a * (f - x) + 2 * KAPPA * b * (d - x)
        for m, x, f, d, a, b in zip(
            momentum, location, favourite_spot, beacon, first_mood, second_mood, strict=True
        )
    ]


def fho(
    problem,
    forklifts: int,
    shifts: int,
    rng: random.Random,
    recharge_every: int | None = None,
) -> tuple[list[float], list[float], int]:
    """Run the herd; return the beacon, its cost after each shift, and the evaluations used.

    ``history[0]`` is the beacon's cost before the first shift.
    """
    axes = problem.dim
    locations = [[rng.uniform(lo, hi) for lo, hi in problem.bounds] for _ in range(forklifts)]
    momenta = [[0.0] * axes for _ in range(forklifts)]
    favourites = [list(spot) for spot in locations]
    scores = [problem.cost(spot) for spot in locations]
    evaluations = forklifts
    k = min(range(forklifts), key=scores.__getitem__)
    beacon, beacon_score = list(favourites[k]), scores[k]
    history = [beacon_score]
    for shift in range(1, shifts + 1):
        for i in range(forklifts):
            first_mood = [rng.random() for _ in range(axes)]
            second_mood = [rng.random() for _ in range(axes)]
            momenta[i] = new_momentum(
                momenta[i], locations[i], favourites[i], beacon, first_mood, second_mood
            )
            # drive; a forklift that reaches a wall stops at it
            locations[i] = [
                min(hi, max(lo, x + m))
                for x, m, (lo, hi) in zip(locations[i], momenta[i], problem.bounds)
            ]
            score = problem.cost(locations[i])
            evaluations += 1
            if score < scores[i]:
                favourites[i], scores[i] = list(locations[i]), score
                if score < beacon_score:
                    beacon, beacon_score = list(locations[i]), score
        if recharge_every and shift % recharge_every == 0:
            tired = max(range(forklifts), key=scores.__getitem__)
            locations[tired] = [rng.uniform(lo, hi) for lo, hi in problem.bounds]
            momenta[tired] = [0.0] * axes
            score = problem.cost(locations[tired])
            evaluations += 1
            favourites[tired], scores[tired] = list(locations[tired]), score
            if score < beacon_score:
                beacon, beacon_score = list(locations[tired]), score
        history.append(beacon_score)
    return beacon, history, evaluations
