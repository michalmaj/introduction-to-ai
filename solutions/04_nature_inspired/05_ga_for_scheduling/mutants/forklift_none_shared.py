"""Mutant: two deliveries without a forklift count as sharing one (None == None).

Violated requirement: only deliveries that need the same forklift may not overlap.
Common mistake in the lesson: "No forklift is not a shared forklift".
"""

import random

from introai.csp.schedule import Delivery, DeliveryDay

CAUGHT_BY = ("test_conflicts_ignore_deliveries_without_a_forklift",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

CONFLICTS: int | None = 1
WAITING: int | None = 3
COST: int | None = 13

CHILD: dict | None = {"A": ("R1", 8), "B": ("R2", 9), "C": ("R1", 10)}
CHILD_COST: int | None = 2


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def placements(day: DeliveryDay, delivery: Delivery) -> list[tuple[str, int]]:
    """The (ramp, start) pairs that keep the hours, cold and arrival rules for ``delivery``."""
    starts = range(day.arrival(delivery), day.closes - delivery.duration + 1)
    return [
        (ramp.name, start)
        for ramp in day.ramps
        if ramp.refrigerated or not delivery.refrigerated
        for start in starts
    ]


def random_schedule(day: DeliveryDay, rng: random.Random) -> dict:
    """Every delivery at one of its placements, chosen with ``rng.choice``."""
    return {d.name: rng.choice(placements(day, d)) for d in day.deliveries}


def waiting(day: DeliveryDay, schedule: dict) -> int:
    """The total waiting of the trucks: the sum of start − arrival over all deliveries."""
    return sum(schedule[d.name][1] - day.arrival(d) for d in day.deliveries)


def conflicts(day: DeliveryDay, schedule: dict) -> int:
    """How many pairs break a binary rule: ramp, forklift or order ([s, s + d) intervals)."""
    deliveries = list(day.deliveries)
    count = 0
    for i, a in enumerate(deliveries):
        ramp_a, start_a = schedule[a.name]
        for b in deliveries[i + 1 :]:
            ramp_b, start_b = schedule[b.name]
            overlap = start_a < start_b + b.duration and start_b < start_a + a.duration
            if ramp_a == ramp_b and overlap:
                count += 1
            if a.forklift == b.forklift and overlap:
                count += 1
    for first, second in day.precedence:
        if schedule[first][1] + day.delivery(first).duration > schedule[second][1]:
            count += 1
    return count


def cost(day: DeliveryDay, schedule: dict, weight: float) -> float:
    """weight · conflicts + waiting: the penalty for broken rules plus the waiting."""
    return weight * conflicts(day, schedule) + waiting(day, schedule)


def crossover(a: dict, b: dict, rng: random.Random) -> dict:
    """A new schedule: each delivery takes its gene from ``a`` or ``b`` with probability ½."""
    return {name: (a[name] if rng.random() < 0.5 else b[name]) for name in a}


def mutate(day: DeliveryDay, schedule: dict, rng: random.Random, rate: float) -> dict:
    """A new schedule: each delivery, with probability ``rate``, at a random placement."""
    child = dict(schedule)
    for d in day.deliveries:
        if rng.random() < rate:
            child[d.name] = rng.choice(placements(day, d))
    return child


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
