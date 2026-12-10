"""Mutant: crossover writes the child into the first parent's list, and the elite is that
same list, not a copy.

Violated requirement: the elite enters the next population unchanged; no function changes
the genomes it is given.
Common mistake in the lesson: "An elite that changes".
"""

import random

CAUGHT_BY = ("test_evolve_keeps_the_elite",)

REPAIR_COSTS = {
    "wait": 0,
    "replace_battery": 30,
    "repair_charger": 60,
    "reduce_load": 5,
    "full_service": 150,
}
DOWNTIME = 200

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

OUTPUTS: tuple | None = (0, 0, 1, 1)
WRONG: int | None = 2
GENES_4_3_5: int | None = 35
MINUTES_LOST: float | None = 118.0


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def decode(genome: list, sizes: tuple) -> list:
    """The network for layer sizes such as (2, 2, 1)."""
    needed = sum((n_in + 1) * n_out for n_in, n_out in zip(sizes, sizes[1:]))
    if len(genome) != needed:
        raise ValueError(f"the sizes {sizes} need {needed} genes, not {len(genome)}")
    network = []
    k = 0
    for n_in, n_out in zip(sizes, sizes[1:]):
        layer = []
        for _ in range(n_out):
            weights = tuple(genome[k : k + n_in])
            bias = genome[k + n_in]
            layer.append((weights, bias))
            k += n_in + 1
        network.append(layer)
    return network


def fixed(action: str, label: str) -> bool:
    return label == "wait" or action == "full_service" or action == label


def minutes_lost(actions: list, labels: list) -> float:
    """The mean minutes lost per robot."""
    if len(actions) != len(labels) or not actions:
        raise ValueError("give one action per label, and at least one robot")
    total = 0
    for action, label in zip(actions, labels):
        total += REPAIR_COSTS[action]
        if not fixed(action, label):
            total += DOWNTIME
    return total / len(actions)


def mutate(genome: list, rate: float, scale: float, rng: random.Random) -> list:
    """A new genome: each gene, with probability rate, gets rng.gauss(0, scale) added."""
    child = []
    for gene in genome:
        if rng.random() < rate:
            gene = gene + rng.gauss(0, scale)
        child.append(gene)
    return child


def smallest(losses: list, indices: list) -> int:
    best = indices[0]
    for i in indices[1:]:
        if losses[i] < losses[best]:
            best = i
    return best


def evolve(
    fitness,
    size: int,
    rng: random.Random,
    population_size: int,
    generations: int,
    rate: float,
    scale: float,
    tournament_size: int = 3,
) -> tuple:
    """(best genome, history): a genetic algorithm that minimizes fitness(genome)."""
    everyone = list(range(population_size))
    population = [[rng.gauss(0, 1) for _ in range(size)] for _ in range(population_size)]
    losses = [fitness(genome) for genome in population]
    history = [min(losses)]
    for _ in range(generations):
        children = [population[smallest(losses, everyone)]]
        while len(children) < population_size:
            a = population[smallest(losses, rng.sample(everyone, tournament_size))]
            b = population[smallest(losses, rng.sample(everyone, tournament_size))]
            child = a
            for i in range(size):
                if rng.random() >= 0.5:
                    child[i] = b[i]
            children.append(mutate(child, rate, scale, rng))
        population = children
        losses = [fitness(genome) for genome in population]
        history.append(min(losses))
    return list(population[smallest(losses, everyone)]), history
