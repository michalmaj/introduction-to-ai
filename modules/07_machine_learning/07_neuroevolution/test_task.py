"""Self-check for lesson 7.7: neuroevolution.

Run from the repository root:

    uv run pytest modules/07_machine_learning/07_neuroevolution

Part A answers are compared with the course's numbers: counts and outputs exactly, the
minutes within ±0.002. Part B is compared with the course's reference where the result is
fixed (decoding, minutes lost) and checked for properties every correct implementation
has where it is random: mutation changes about `rate` of the genes by about `scale`, the
genetic algorithm evaluates each genome of each population exactly once, keeps the best
genome unchanged, never lets its history get worse, finds the minimum of a simple bowl,
uses only the generator it is given, and no function changes its arguments.
"""

import random
import statistics

import pytest

from introai.learning.evolution import MINUTES
from introai.learning.examples import (
    genome_exercise,
    genome_worked,
    minutes_exercise,
    minutes_worked,
)
from introai.learning.network import XOR_INPUTS, XOR_TARGETS, step
from introai.learning.reference import decode as course_decode
from introai.learning.reference import forward
from introai.learning.reference import genome_length as course_genome_length
from introai.learning.reference import minutes_lost as course_minutes_lost
from introai.learning.robots import LABELS
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 3_000_000  # lines executed in task.py during one call


def run(impl, name, *args):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except ZeroDivisionError:
        failure = f"{name} divided by zero on an ordinary case"
    except (IndexError, KeyError, TypeError, ValueError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}) on an ordinary case. A genome is "
            "a list of numbers; a network is a list of layers, a layer a list of (weights, "
            "bias); actions and labels are repair names."
        )
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). Is "
            "there a loop that never ends?"
        )
    pytest.fail(failure, pytrace=False)


def raises_value_error(impl, name, *args):
    """True when impl.<name>(*args) raises ValueError; a hint otherwise."""
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = getattr(impl, name)(*args)
    except ValueError:
        return True
    except NotImplementedError as error:
        pytest.fail(str(error), pytrace=False)
    except Exception as error:  # noqa: BLE001 — any other crash becomes the hint
        pytest.fail(f"{name} raised {type(error).__name__} ({error}): raise a ValueError",
                    pytrace=False)  # fmt: skip
    return got


def shape(network):
    """A network with tuples everywhere, to compare lists and tuples alike."""
    try:
        return [[(tuple(w), b) for w, b in layer] for layer in network]
    except (TypeError, ValueError):
        return network


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    ex = genome_exercise()
    network = course_decode(list(ex.genome), ex.sizes)
    outputs = tuple(forward(network, x, step)[0] for x in XOR_INPUTS)
    actions, labels = zip(*minutes_exercise().pairs)
    wrong = 0
    got = impl.OUTPUTS
    if got is None:
        pytest.fail("Part A: fill in OUTPUTS", pytrace=False)
    if (
        not isinstance(got, tuple | list)
        or len(got) != 4
        or any(isinstance(v, bool) or not isinstance(v, int) for v in got)
    ):
        pytest.fail("Part A: OUTPUTS is a tuple of four outputs 0 or 1, e.g. (1, 1, 0, 0)",
                    pytrace=False)  # fmt: skip
    wrong += tuple(got) != outputs
    for name, expected in (
        ("WRONG", sum(o != t for o, t in zip(outputs, XOR_TARGETS))),
        ("GENES_4_3_5", course_genome_length((4, 3, 5))),
    ):
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int):
            pytest.fail(f"Part A: {name} is a whole number such as 7", pytrace=False)
        wrong += value != expected
    value = impl.MINUTES_LOST
    if value is None:
        pytest.fail("Part A: fill in MINUTES_LOST", pytrace=False)
    if isinstance(value, bool) or not isinstance(value, int | float):
        pytest.fail("Part A: MINUTES_LOST is a number such as 12.5", pytrace=False)
    wrong += abs(value - course_minutes_lost(list(actions), list(labels))) > 0.002
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 4 answers are not right yet. Each neuron takes its "
            "weights and then its bias; the step function gives 1 only for z > 0; a repair "
            "costs its minutes, plus the downtime when a fault remains.",
            pytrace=False,
        )


# --- Part B: decode -----------------------------------------------------------------------


def bias_first(genome, sizes):
    network, k = [], 0
    for n_in, n_out in zip(sizes, sizes[1:]):
        layer = []
        for _ in range(n_out):
            layer.append((tuple(genome[k + 1 : k + n_in + 1]), genome[k]))
            k += n_in + 1
        network.append(layer)
    return network


def check_decode(impl, genome, sizes, what):
    call = f"decode(…, {sizes}) ({what})"
    got = run(impl, "decode", list(genome), tuple(sizes))
    expected = course_decode(list(genome), sizes)
    if not isinstance(got, list | tuple):
        pytest.fail(f"{call} returned {got!r}: return a list of layers", pytrace=False)
    if shape(got) == shape(expected):
        return
    if shape(got) == shape(bias_first(list(genome), sizes)):
        why = "Each neuron takes its weights first and then its bias."
    else:
        why = (
            "Go layer by layer and neuron by neuron; a neuron of a layer with n inputs takes "
            "n weights and then one bias from the genome."
        )
    pytest.fail(f"{call} returned {got!r}, expected {expected!r}. {why}", pytrace=False)


def test_decode_examples(impl):
    check_decode(impl, list(range(9)), (2, 2, 1), "genes 0…8")
    check_decode(impl, list(range(13)), (2, 3, 1), "genes 0…12")
    check_decode(impl, list(range(25)), (4, 5), "the repair classifier, genes 0…24")
    worked = genome_worked()
    network = run(impl, "decode", list(worked.genome), worked.sizes)
    outputs = [forward(shape(network), x, step)[0] for x in XOR_INPUTS]
    if outputs != [0, 1, 1, 1]:
        pytest.fail(f"the worked genome decoded by your decode gives the outputs {outputs} on "
                    "XOR, expected [0, 1, 1, 1]", pytrace=False)  # fmt: skip


def test_decode_rejects_a_wrong_length(impl):
    for n in (8, 10):
        got = raises_value_error(impl, "decode", [0.0] * n, (2, 2, 1))
        if got is not True:
            pytest.fail(
                f"decode with {n} genes for (2, 2, 1) returned {got!r}: that network needs 9 "
                "genes, so raise a ValueError",
                pytrace=False,
            )


# --- Part B: minutes_lost -----------------------------------------------------------------


def check_minutes(impl, pairs, what):
    actions, labels = [a for a, _ in pairs], [label for _, label in pairs]
    call = f"minutes_lost(…) ({what})"
    got = run(impl, "minutes_lost", list(actions), list(labels))
    if isinstance(got, bool) or not isinstance(got, int | float):
        pytest.fail(f"{call} returned {got!r}: expected a number", pytrace=False)
    expected = course_minutes_lost(actions, labels)
    if abs(got - expected) <= 1e-9:
        return
    for action, label in pairs:
        single = MINUTES[action][label]
        if len(pairs) == 1 and action == "full_service" and got == single + 200:
            why = "A full service fixes every fault, so no downtime follows."
            break
        if len(pairs) == 1 and label == "wait" and got == single + 200:
            why = "A wait label means a healthy robot: it loses only the repair's cost."
            break
    else:
        if abs(got - expected * len(pairs)) <= 1e-9:
            why = "This is the total: return the mean per robot."
        else:
            why = (
                "Each robot loses its repair's cost, plus 200 minutes when a fault remains: "
                "wait means no fault, full_service two or more (fixed only by full_service), "
                "any other label one fault (fixed by its own repair or by full_service)."
            )
    pytest.fail(f"{call} returned {got!r}, expected {expected!r}. {why}", pytrace=False)


def test_minutes_lost_examples(impl):
    for action in LABELS:
        for label in LABELS:
            check_minutes(impl, [(action, label)], f"{action} for a robot labelled {label}")
    check_minutes(impl, list(minutes_worked().pairs), "the worked example")
    rng = random.Random(7)
    pairs = [(rng.choice(LABELS), rng.choice(LABELS)) for _ in range(40)]
    check_minutes(impl, pairs, "40 robots")


def test_minutes_lost_rejects_mismatched_lists(impl):
    for actions, labels in ((["wait"], ["wait", "wait"]), ([], [])):
        got = raises_value_error(impl, "minutes_lost", actions, labels)
        if got is not True:
            pytest.fail(
                f"minutes_lost({actions!r}, {labels!r}) returned {got!r}: give one action per "
                "label and at least one robot, otherwise raise a ValueError",
                pytrace=False,
            )


# --- Part B: mutate -----------------------------------------------------------------------


def test_mutate_respects_the_rate(impl):
    genome = [0.0] * 4000
    same = run(impl, "mutate", list(genome), 0.0, 1.0, random.Random(1))
    if list(same) != genome:
        pytest.fail("mutate with rate 0 changed some genes: rate is the probability of a "
                    "change", pytrace=False)  # fmt: skip
    every = run(impl, "mutate", list(genome), 1.0, 1.0, random.Random(1))
    if sum(v != 0.0 for v in every) < 3990:
        pytest.fail("mutate with rate 1 must change every gene", pytrace=False)
    for rate, scale, seed in ((0.2, 0.5, 2), (0.5, 2.0, 3)):
        child = run(impl, "mutate", list(genome), rate, scale, random.Random(seed))
        changes = [v for v in child if v != 0.0]
        share = len(changes) / len(genome)
        if abs(share - rate) > 0.04:
            pytest.fail(
                f"mutate with rate {rate} changed {share:.0%} of the genes: each gene changes "
                "with probability rate, independently of the others",
                pytrace=False,
            )
        spread = statistics.pstdev(changes)
        error = scale / len(changes) ** 0.5  # the standard error of the mean change
        if abs(spread - scale) > 0.1 * scale or abs(statistics.fmean(changes)) > 4 * error:
            pytest.fail(
                f"mutate with scale {scale} changed genes by a mean of "
                f"{statistics.fmean(changes):.3f} and a spread of {spread:.3f}: add "
                "rng.gauss(0, scale), whose mean is 0 and spread scale",
                pytrace=False,
            )
    again = run(impl, "mutate", list(genome), 0.2, 0.5, random.Random(2))
    if list(again) != list(run(impl, "mutate", list(genome), 0.2, 0.5, random.Random(2))):
        pytest.fail("mutate gave different genomes for the same seed: use only the rng you are "
                    "given", pytrace=False)  # fmt: skip


# --- Part B: evolve -----------------------------------------------------------------------


def sphere(genome):
    return sum((g - 3) * (g - 3) for g in genome)


def mutate_first(impl):
    child = run(impl, "mutate", [0.0] * 200, 1.0, 1.0, random.Random(0))
    if not isinstance(child, list | tuple) or sum(v != 0.0 for v in child) < 190:
        pytest.fail("evolve needs your mutate, and it is wrong. Fix it first "
                    "(test_mutate_respects_the_rate).", pytrace=False)  # fmt: skip


def evolve(impl, fitness, size, seed, population_size, generations, rate, scale):
    got = run(impl, "evolve", fitness, size, random.Random(seed), population_size, generations,
              rate, scale)  # fmt: skip
    if not isinstance(got, tuple | list) or len(got) != 2:
        pytest.fail(f"evolve returned {got!r}: return (best genome, history)", pytrace=False)
    best, history = got
    if not isinstance(history, list | tuple) or len(history) != generations + 1:
        got_n = len(history) if isinstance(history, list | tuple) else history
        pytest.fail(
            f"the history has {got_n!r} values, expected {generations + 1}: the smallest loss "
            "of the first population, then of each new one",
            pytrace=False,
        )
    return list(best), list(history)


def test_evolve_counts_evaluations(impl):
    mutate_first(impl)
    calls = []

    def counting(genome):
        calls.append(tuple(genome))
        return sphere(genome)

    evolve(impl, counting, 5, 0, 12, 7, 0.3, 0.5)
    if len(calls) != 12 * 8:
        extra = len(calls) - 12 * 8
        if extra == 7:
            why = " The elite is part of the population: do not evaluate it again."
        elif extra == -7:
            why = " The elite is a member of the new population: evaluate it with the others."
        else:
            why = ""
        pytest.fail(
            f"evolve with 12 genomes and 7 generations called the fitness {len(calls)} times, "
            f"expected 12 · (7 + 1) = 96: each genome of each population once.{why}",
            pytrace=False,
        )
    if any(len(genome) != 5 for genome in calls):
        pytest.fail("evolve evaluated a genome with the wrong number of genes (size is 5)",
                    pytrace=False)  # fmt: skip


def test_evolve_starts_from_gaussian_genes(impl):
    mutate_first(impl)
    genes = []

    def recording(genome):
        genes.extend(genome)
        return sphere(genome)

    _, history = evolve(impl, recording, 20, 8, 200, 0, 0.3, 0.5)
    if len(genes) != 200 * 20:
        pytest.fail(f"with 0 generations evolve must evaluate only the 200 first genomes of 20 "
                    f"genes, but it evaluated {len(genes)} genes", pytrace=False)  # fmt: skip
    mean, spread = statistics.fmean(genes), statistics.pstdev(genes)
    if abs(mean) > 4 / len(genes) ** 0.5 or abs(spread - 1) > 0.1:
        pytest.fail(
            f"the genes of the first population have a mean of {mean:.3f} and a spread of "
            f"{spread:.3f}: draw every gene with rng.gauss(0, 1) (mean 0, spread 1)",
            pytrace=False,
        )


def test_evolve_tournament_uses_its_size(impl):
    mutate_first(impl)
    population = []

    def recording(genome):
        population.append(tuple(genome))
        return sphere(genome)

    got = run(impl, "evolve", recording, 3, random.Random(9), 6, 1, 0.0, 0.5, 6)
    if not isinstance(got, tuple | list) or len(got) != 2:
        pytest.fail(f"evolve returned {got!r}: return (best genome, history)", pytrace=False)
    best = min(population[:6], key=sphere)
    if population[6:] != [best] * 6:
        pytest.fail(
            "with tournament_size equal to the population size and rate 0, every tournament "
            "must pick the best genome, so every child of generation 1 is the best genome. "
            "Draw tournament_size different genomes with rng.sample and keep the one with "
            "the smallest loss.",
            pytrace=False,
        )


def test_evolve_history_never_gets_worse(impl):
    mutate_first(impl)
    for seed in range(5):
        losses = []

        def recording(genome):
            losses.append(sphere(genome))
            return losses[-1]

        best, history = evolve(impl, recording, 4, seed, 10, 15, 0.5, 1.0)
        if abs(history[0] - min(losses[:10])) > 1e-12:
            pytest.fail("history[0] must be the smallest loss of the first population",
                        pytrace=False)  # fmt: skip
        for g, (before, after) in enumerate(zip(history, history[1:]), 1):
            if after > before:
                pytest.fail(
                    f"seed {seed}: the smallest loss rose from {before:.4f} to {after:.4f} in "
                    f"generation {g}. Copy the best genome unchanged into each new population "
                    "(the elite).",
                    pytrace=False,
                )
        if abs(sphere(best) - history[-1]) > 1e-12:
            pytest.fail(
                f"the returned genome has loss {sphere(best):.4f}, but the history ends with "
                f"{history[-1]:.4f}: return the best genome of the last population",
                pytrace=False,
            )


def test_evolve_keeps_the_elite(impl):
    mutate_first(impl)
    population = []

    def recording(genome):
        population.append(tuple(genome))
        return sphere(genome)

    evolve(impl, recording, 4, 3, 10, 5, 0.5, 1.0)
    for g in range(5):
        current = population[10 * g : 10 * (g + 1)]
        following = population[10 * (g + 1) : 10 * (g + 2)]
        elite = min(current, key=sphere)
        if elite not in following:
            pytest.fail(
                f"the best genome of generation {g} is not in generation {g + 1} unchanged. "
                "Keep a copy of it (list(...)), so that crossover or mutation of other "
                "children cannot change it.",
                pytrace=False,
            )


def test_evolve_finds_a_minimum(impl):
    mutate_first(impl)
    _, history = evolve(impl, sphere, 5, 4, 30, 100, 0.3, 0.3)
    if history[-1] > 0.05:
        pytest.fail(
            f"after 100 generations of 30 genomes the smallest loss of Σ(x − 3)² is "
            f"{history[-1]:.3f}; the course's version gets below 0.003. Check the tournament "
            "(the smallest loss wins), the crossover (each gene from either parent) and the "
            "elite.",
            pytrace=False,
        )


def test_evolve_uses_only_the_given_rng(impl):
    mutate_first(impl)
    random.seed(11)
    before = random.getstate()
    first = evolve(impl, sphere, 3, 5, 8, 4, 0.5, 0.5)
    if random.getstate() != before:
        pytest.fail("evolve used Python's global random module: use only the rng you are given",
                    pytrace=False)  # fmt: skip
    if evolve(impl, sphere, 3, 5, 8, 4, 0.5, 0.5) != first:
        pytest.fail("evolve gave different results for the same seed", pytrace=False)
    if evolve(impl, sphere, 3, 6, 8, 4, 0.5, 0.5) == first:
        pytest.fail("evolve gave the same result for different seeds: draw the first "
                    "population and every choice from the rng", pytrace=False)  # fmt: skip


def test_inputs_unchanged(impl):
    genome = [float(i) for i in range(9)]
    actions, labels = ["wait", "full_service"], ["reduce_load", "wait"]
    run(impl, "decode", genome, (2, 2, 1))
    run(impl, "mutate", genome, 1.0, 1.0, random.Random(0))
    run(impl, "minutes_lost", actions, labels)
    if (
        genome != [float(i) for i in range(9)]
        or actions != ["wait", "full_service"]
        or labels != ["reduce_load", "wait"]
    ):
        pytest.fail("a function changed the list it was given: return a new list", pytrace=False)


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
