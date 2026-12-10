"""Lesson 7.7: neuroevolution.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: a genome decoded and run on XOR by hand, and the minutes lost by five robots.
Part B: implement decode, minutes_lost, mutate and evolve.

Check your work from the repository root:

    uv run pytest modules/07_machine_learning/07_neuroevolution
"""

import random

# The minutes of work of each repair, and the minutes lost when a robot still has a fault
# after its repair (a shift). Use them in minutes_lost.
REPAIR_COSTS = {
    "wait": 0,
    "replace_battery": 30,
    "repair_charger": 60,
    "reduce_load": 5,
    "full_service": 150,
}
DOWNTIME = 200

# ---------------------------------------------------------------------------------------
# Part A: the genome and the robots in "Your turn". Outputs as a tuple of 0s and 1s, e.g.
# (1, 1, 0, 0); counts as whole numbers; minutes rounded to three decimal places.
# ---------------------------------------------------------------------------------------

OUTPUTS: tuple | None = None  # the network's outputs on (0, 0), (0, 1), (1, 0), (1, 1)
WRONG: int | None = None  # how many of them differ from XOR
GENES_4_3_5: int | None = None  # the number of genes of a network (4, 3, 5)
MINUTES_LOST: float | None = None  # the mean minutes lost by the five robots


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a genome is a list of floats; a network is the format of lesson 7.3: a list of
#     layers, a layer a list of neurons (weights, bias);
#   - a loss is minimized: smaller is better;
#   - all randomness comes from the rng you are given;
#   - no function changes its arguments.
# ---------------------------------------------------------------------------------------


def decode(genome: list, sizes: tuple) -> list:
    """The network for layer sizes such as (2, 2, 1).

    The genes go layer by layer and neuron by neuron: each neuron takes as many weights
    as its layer has inputs, then its bias. A genome of the wrong length raises a
    ValueError.
    """
    raise NotImplementedError(
        "TODO: implement decode in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def minutes_lost(actions: list, labels: list) -> float:
    """The mean minutes lost per robot: the repair's cost, plus DOWNTIME when a fault
    remains.

    A wait label means no fault; full_service means two or more faults, fixed only by
    full_service; any other label is one fault, fixed by its own repair or by
    full_service. Lists of different lengths, or empty ones, raise a ValueError.
    """
    raise NotImplementedError(
        "TODO: implement minutes_lost in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def mutate(genome: list, rate: float, scale: float, rng: random.Random) -> list:
    """A new genome: each gene, with probability rate, gets rng.gauss(0, scale) added."""
    raise NotImplementedError(
        "TODO: implement mutate in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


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
    """(best genome, history): a genetic algorithm that minimizes fitness(genome).

    The first population has population_size genomes of size genes rng.gauss(0, 1). In
    each generation the first child is a copy of the best genome (the elite; the first
    on a tie). Every other child: two parents, each the winner of a tournament (the
    genome with the smallest loss among tournament_size different genomes drawn with
    rng.sample; the first contestant on a tie), uniform crossover (each gene from either
    parent with probability 1/2), then mutate. Evaluate every genome of every population
    exactly once. history[g] is the smallest loss in population g, for g = 0, …,
    generations; return the best genome of the last population.
    """
    raise NotImplementedError(
        "TODO: implement evolve in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
