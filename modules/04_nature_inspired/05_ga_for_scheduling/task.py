"""Lesson 4.5: a genetic algorithm for scheduling.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: compute the cost of a schedule and the child of a crossover by hand.
Part B: implement placements, random_schedule, waiting, conflicts, cost, crossover and
mutate. The genetic algorithm at the end of this file is ready.

Check your work from the repository root:

    uv run pytest modules/04_nature_inspired/05_ga_for_scheduling
"""

import random

from introai.csp.schedule import Delivery, DeliveryDay

# ---------------------------------------------------------------------------------------
# Part A: compute it by hand.
# The day, the schedule and the two parents are in the lesson, section "Your turn".
# ---------------------------------------------------------------------------------------

# The conflicts, the waiting and the cost (weight 10) of the exercise schedule.
CONFLICTS: int | None = None
WAITING: int | None = None
COST: int | None = None

# The child of P and Q for the given draws, for example {"A": ("R1", 8), ...},
# and its cost (weight 10).
CHILD: dict | None = None
CHILD_COST: int | None = None


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a schedule is a dict {delivery name: (ramp name, start hour)};
#   - day.deliveries, day.ramps, day.precedence (pairs of names), day.opens, day.closes,
#     day.delivery(name) and day.arrival(delivery) describe the day; a delivery has
#     name, duration, refrigerated and forklift (None when it needs none); a ramp has
#     name and refrigerated; use day.arrival(delivery), not delivery.arrives, which is
#     None on days without arrival hours;
#   - never change a schedule you are given: build new dicts;
#   - every random choice uses the rng you are given, never the random module.
# ---------------------------------------------------------------------------------------


def placements(day: DeliveryDay, delivery: Delivery) -> list[tuple[str, int]]:
    """The (ramp, start) pairs that keep the hours, cold and arrival rules for ``delivery``."""
    raise NotImplementedError(
        "TODO: implement placements in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def random_schedule(day: DeliveryDay, rng: random.Random) -> dict:
    """Every delivery at one of its placements, chosen with ``rng.choice``."""
    raise NotImplementedError(
        "TODO: implement random_schedule in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def waiting(day: DeliveryDay, schedule: dict) -> int:
    """The total waiting of the trucks: the sum of start − arrival over all deliveries."""
    raise NotImplementedError(
        "TODO: implement waiting in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def conflicts(day: DeliveryDay, schedule: dict) -> int:
    """How many pairs break a binary rule.

    Count each pair once per rule: two deliveries at the same ramp whose hours overlap,
    two deliveries that need the same forklift (not None) whose hours overlap (on any
    ramps), and each precedence pair (first, second) where first ends after second
    starts. A delivery of duration d starting at s occupies [s, s + d).
    """
    raise NotImplementedError(
        "TODO: implement conflicts in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def cost(day: DeliveryDay, schedule: dict, weight: float) -> float:
    """weight · conflicts + waiting: the penalty for broken rules plus the waiting."""
    raise NotImplementedError(
        "TODO: implement cost in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def crossover(a: dict, b: dict, rng: random.Random) -> dict:
    """A new schedule: each delivery takes its gene from ``a`` or ``b`` with probability ½."""
    raise NotImplementedError(
        "TODO: implement crossover in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def mutate(day: DeliveryDay, schedule: dict, rng: random.Random, rate: float) -> dict:
    """A new schedule: each delivery, with probability ``rate``, at a random placement."""
    raise NotImplementedError(
        "TODO: implement mutate in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


# ---------------------------------------------------------------------------------------
# Ready: the genetic algorithm. Do not change it; it uses your functions above.
# ---------------------------------------------------------------------------------------


def genetic_algorithm(
    day: DeliveryDay,
    rng: random.Random,
    population_size: int = 100,
    generations: int = 200,
    mutation_rate: float = 0.1,
    weight: float = 10,
    tournament_size: int = 3,
) -> tuple[dict, list[float]]:
    """A GA for the delivery day, as in lesson 4.2; return (best schedule, history).

    Each generation keeps the cheapest schedule (the elite) and fills the rest with
    children: two tournaments, crossover, then mutation. history[g] is the lowest cost
    in generation g.
    """
    population = [random_schedule(day, rng) for _ in range(population_size)]
    costs = [cost(day, schedule, weight) for schedule in population]
    history = [min(costs)]
    for _ in range(generations):
        children = [population[costs.index(min(costs))]]
        while len(children) < population_size:
            a = _tournament(population, costs, rng, tournament_size)
            b = _tournament(population, costs, rng, tournament_size)
            children.append(mutate(day, crossover(a, b, rng), rng, mutation_rate))
        population = children
        costs = [cost(day, schedule, weight) for schedule in population]
        history.append(min(costs))
    return population[costs.index(min(costs))], history


def _tournament(population: list[dict], costs: list[float], rng: random.Random, k: int) -> dict:
    """The cheapest of k schedules drawn without replacement."""
    contestants = rng.sample(range(len(population)), k)
    return population[min(contestants, key=costs.__getitem__)]
