import math

import numpy as np
import pytest

from introai.learning.network import (
    NetworkRun,
    one_hot,
    predict_label,
    sigmoid,
    solves_xor,
    step,
    train_network,
)
from introai.learning.reference import feature_stats, forward, standardize
from introai.learning.robots import LABELS, measurements_test, measurements_train

XOR_INPUTS = [(0, 0), (0, 1), (1, 0), (1, 1)]
XOR_TARGETS = [[0], [1], [1], [0]]


def test_activations():
    assert step(0) == 0 and step(1e-9) == 1 and step(-3) == 0
    assert sigmoid(0) == 0.5
    assert sigmoid(800) == 1.0 and sigmoid(-800) == pytest.approx(0.0)
    assert sigmoid(2) == pytest.approx(1 / (1 + math.exp(-2)))


def test_one_hot():
    assert one_hot("repair_charger", LABELS) == [0.0, 0.0, 1.0, 0.0, 0.0]
    with pytest.raises(ValueError):
        one_hot("fix", LABELS)


def test_train_network_shapes_and_loss():
    run = train_network(XOR_INPUTS, XOR_TARGETS, hidden=3, epochs=200, rate=2.0, seed=1)
    assert isinstance(run, NetworkRun)
    hidden, output = run.layers
    assert len(hidden) == 3 and all(len(w) == 2 for w, _ in hidden)
    assert len(output) == 1 and len(output[0][0]) == 3
    assert len(run.losses) == 200
    assert run.losses[-1] < run.losses[0]
    again = train_network(XOR_INPUTS, XOR_TARGETS, hidden=3, epochs=200, rate=2.0, seed=1)
    assert again.losses == run.losses


def test_train_network_layers_match_forward():
    run = train_network(XOR_INPUTS, XOR_TARGETS, hidden=4, epochs=3000, rate=2.0, seed=0)
    outputs = [forward(run.layers, x, sigmoid)[0] for x in XOR_INPUTS]
    assert outputs == pytest.approx(run.outputs, abs=1e-12)
    assert solves_xor(run.layers)


def test_train_network_stops_early():
    run = train_network(XOR_INPUTS, XOR_TARGETS, 4, 5000, 2.0, 0, stop_error=0.1)
    assert len(run.losses) < 5000
    assert solves_xor(run.layers)


def test_solves_xor_needs_every_output_close():
    good = [[((6.0, 6.0), -3.0), ((6.0, 6.0), -9.0)], [((8.0, -8.0), -4.0)]]
    assert solves_xor(good)
    weak = [[((1.0, 1.0), -0.5), ((1.0, 1.0), -1.5)], [((1.0, -1.0), -0.2)]]
    assert not solves_xor(weak)


def test_two_hidden_neurons_sometimes_get_stuck():
    def solved(hidden):
        runs = [
            train_network(XOR_INPUTS, XOR_TARGETS, hidden, 5000, 2.0, s, stop_error=0.1)
            for s in range(40)
        ]
        return sum(solves_xor(r.layers) for r in runs)

    with_two = solved(2)
    assert 20 <= with_two < 40
    assert solved(4) >= 38


def test_network_on_the_service_log():
    train = measurements_train()
    test = measurements_test()
    means, deviations = feature_stats(train)
    inputs = [standardize(f, means, deviations) for f, _ in train]
    targets = [one_hot(label, LABELS) for _, label in train]
    run = train_network(inputs, targets, hidden=4, epochs=3000, rate=1.0, seed=0)
    queries = [standardize(f, means, deviations) for f, _ in test]
    labels = [predict_label(run.layers, q, LABELS, forward) for q in queries]
    right = sum(p == t for p, (_, t) in zip(labels, test)) / len(test)
    assert right > 0.91
    # NumPy forward pass of the same weights gives the same labels
    w1 = np.array([w for w, _ in run.layers[0]]).T
    b1 = np.array([b for _, b in run.layers[0]])
    w2 = np.array([w for w, _ in run.layers[1]]).T
    b2 = np.array([b for _, b in run.layers[1]])
    hidden = 1 / (1 + np.exp(-(np.array(queries) @ w1 + b1)))
    numpy_labels = [LABELS[i] for i in np.argmax(hidden @ w2 + b2, axis=1)]
    assert labels == numpy_labels


def test_predict_label_takes_the_first_of_equal_outputs():
    layers = [[((0.0,), 0.0), ((0.0,), 0.0)]]
    assert predict_label(layers, (1.0,), ["a", "b"], forward) == "a"
