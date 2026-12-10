import random
import statistics

import numpy as np
import pytest

from introai.learning.evolution import (
    DOWNTIME,
    MINUTES,
    REPAIR_COSTS,
    as_arrays,
    fast_minutes_lost,
    linear_actions,
    minutes_table,
    train_softmax,
    xor_loss,
)
from introai.learning.examples import (
    genome_exercise,
    genome_worked,
    minutes_exercise,
    minutes_worked,
)
from introai.learning.network import XOR_INPUTS, XOR_TARGETS, step
from introai.learning.reference import (
    decode,
    evolve,
    feature_stats,
    forward,
    genome_length,
    minutes_lost,
    mutate,
)
from introai.learning.robots import LABELS, measurements_test, measurements_train


def identity(z):
    return z


# --- decode -----------------------------------------------------------------------------


def test_decode_orders_weights_then_bias():
    assert decode(list(range(9)), (2, 2, 1)) == [
        [((0, 1), 2), ((3, 4), 5)],
        [((6, 7), 8)],
    ]
    network = decode(list(range(25)), (4, 5))
    assert len(network) == 1 and len(network[0]) == 5
    assert network[0][0] == ((0, 1, 2, 3), 4) and network[0][4] == ((20, 21, 22, 23), 24)
    assert len(decode([0.0] * 13, (2, 3, 1))[0]) == 3


def test_decode_rejects_a_wrong_length():
    for genome in ([0.0] * 8, [0.0] * 10):
        with pytest.raises(ValueError):
            decode(genome, (2, 2, 1))


def test_genome_examples():
    worked = genome_worked()
    outputs = [forward(decode(list(worked.genome), worked.sizes), x, step)[0] for x in XOR_INPUTS]
    assert outputs == [0, 1, 1, 1]
    ex = genome_exercise()
    outputs = [forward(decode(list(ex.genome), ex.sizes), x, step)[0] for x in XOR_INPUTS]
    assert outputs == [0, 0, 1, 1]
    assert sum(o != t for o, t in zip(outputs, XOR_TARGETS)) == 2


# --- minutes ----------------------------------------------------------------------------


def test_minutes_table():
    assert REPAIR_COSTS == {
        "wait": 0,
        "replace_battery": 30,
        "repair_charger": 60,
        "reduce_load": 5,
        "full_service": 150,
    }
    assert DOWNTIME == 200
    for action in LABELS:
        for label in LABELS:
            cost = REPAIR_COSTS[action]
            fixed = label == "wait" or action == "full_service" or action == label
            assert MINUTES[action][label] == cost + (0 if fixed else DOWNTIME)
            assert minutes_lost([action], [label]) == MINUTES[action][label]


def test_minutes_lost_exercise_and_errors():
    actions, labels = zip(*minutes_worked().pairs)
    assert minutes_lost(list(actions), list(labels)) == pytest.approx((30 + 60 + 200 + 150) / 4)
    pairs = minutes_exercise().pairs
    actions, labels = zip(*pairs)
    assert minutes_lost(list(actions), list(labels)) == pytest.approx(118.0)
    with pytest.raises(ValueError):
        minutes_lost(["wait"], ["wait", "wait"])
    with pytest.raises(ValueError):
        minutes_lost([], [])


def test_fast_minutes_lost_and_linear_actions_agree_with_the_slow_ones():
    train, test = measurements_train(), measurements_test()
    mean, deviation = feature_stats(train)
    x, y = as_arrays(test, mean, deviation)
    rng = random.Random(5)
    for _ in range(5):
        genome = [rng.gauss(0, 1) for _ in range(25)]
        actions = linear_actions(genome, x)
        network = decode(genome, (4, 5))
        slow = []
        for row in x[:200]:
            scores = forward(network, list(row), identity)
            slow.append(LABELS[max(range(5), key=lambda i: (scores[i], -i))])
        assert actions[:200] == slow
        labels = [LABELS[i] for i in y]
        assert fast_minutes_lost(genome, x, y) == pytest.approx(minutes_lost(actions, labels))


def test_train_softmax_is_a_good_baseline():
    train, test = measurements_train(), measurements_test()
    mean, deviation = feature_stats(train)
    x, y = as_arrays(train, mean, deviation)
    genome = train_softmax(x, y, 3000, 1.0)
    assert len(genome) == 25
    xt, yt = as_arrays(test, mean, deviation)
    actions = linear_actions(genome, xt)
    accuracy = np.mean([a == LABELS[i] for a, i in zip(actions, yt)])
    assert accuracy > 0.9
    assert fast_minutes_lost(genome, xt, yt) < fast_minutes_lost([0.0] * 25, xt, yt)


def test_xor_loss():
    good = decode([20, 20, -10, -20, -20, 30, 20, 20, -30], (2, 2, 1))
    assert xor_loss(good) < 0.01
    flat = decode([0.0] * 9, (2, 2, 1))
    assert xor_loss(flat) == pytest.approx(4 * 0.25)


# --- mutate -----------------------------------------------------------------------------


def test_mutate_respects_the_rate_and_the_scale():
    genome = [0.0] * 4000
    assert mutate(genome, 0.0, 1.0, random.Random(1)) == genome
    assert all(v != 0.0 for v in mutate(genome, 1.0, 1.0, random.Random(1)))
    child = mutate(genome, 0.2, 0.5, random.Random(2))
    changed = [v for v in child if v != 0.0]
    assert 0.17 < len(changed) / len(genome) < 0.23
    assert 0.45 < statistics.pstdev(changed) < 0.55
    assert genome == [0.0] * 4000
    assert mutate(genome, 0.2, 0.5, random.Random(2)) == child


# --- evolve -----------------------------------------------------------------------------


def sphere(genome):
    return sum((g - 3) ** 2 for g in genome)


def test_evolve_counts_evaluations_and_history():
    calls = []

    def counting(genome):
        calls.append(list(genome))
        return sphere(genome)

    best, history = evolve(counting, 5, random.Random(0), 12, 7, 0.3, 0.5)
    assert len(calls) == 12 * 8
    assert len(history) == 8
    assert sphere(best) == history[-1]
    assert all(a >= b for a, b in zip(history, history[1:]))


def test_evolve_keeps_the_elite_unchanged():
    populations = []

    def recording(genome):
        populations.append(tuple(genome))
        return sphere(genome)

    evolve(recording, 4, random.Random(3), 10, 5, 0.5, 1.0)
    for g in range(5):
        current = populations[10 * g : 10 * (g + 1)]
        following = populations[10 * (g + 1) : 10 * (g + 2)]
        elite = min(current, key=sphere)
        assert elite in following


def test_evolve_finds_a_minimum_and_is_deterministic():
    best, history = evolve(sphere, 5, random.Random(4), 30, 100, 0.3, 0.3)
    assert history[-1] < 0.05
    assert evolve(sphere, 5, random.Random(4), 30, 100, 0.3, 0.3) == (best, history)


def test_minutes_table_with_other_costs():
    assert minutes_table(REPAIR_COSTS, DOWNTIME) == MINUTES
    cheap = minutes_table(REPAIR_COSTS, 50)
    assert cheap["wait"]["reduce_load"] == 50 and cheap["full_service"]["wait"] == 150
    train = measurements_train()
    mean, deviation = feature_stats(train)
    x, y = as_arrays(measurements_test(), mean, deviation)
    genome = [0.0] * 25  # every score 0: always the first label, wait
    assert fast_minutes_lost(genome, x, y, cheap) == pytest.approx(50 * np.mean(y != 0))
    assert fast_minutes_lost(genome, x, y) == pytest.approx(200 * np.mean(y != 0))


def test_genome_length():
    assert genome_length((2, 2, 1)) == 9
    assert genome_length((4, 5)) == 25
    assert genome_length((2, 3, 1)) == 13
    assert genome_length((3,)) == 0
