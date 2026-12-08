"""Small neural networks trained by gradient descent (lesson 7.3, NumPy).

The student writes the forward pass of a network; training is ready here, so that the
notebook can show what training does. A network is a list of layers, a layer a list of
neurons, a neuron a pair ``(weights, bias)``: the format of ``forward`` in lesson 7.3.

``train_network`` builds a network with one hidden layer, a sigmoid on every neuron
(the output layer too), and minimizes the cross-entropy summed over the outputs and
averaged over the examples, by full-batch gradient descent. The gradient comes from
backpropagation, which lesson 7.3 names but does not derive.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np

XOR_INPUTS = [(0, 0), (0, 1), (1, 0), (1, 1)]
XOR_TARGETS = [0, 1, 1, 0]


def step(z: float) -> int:
    """1 if z > 0, else 0."""
    return 1 if z > 0 else 0


def sigmoid(z: float) -> float:
    """1 / (1 + e^(−z)), without overflow for large |z|."""
    if z >= 0:
        return 1 / (1 + math.exp(-z))
    e = math.exp(z)
    return e / (1 + e)


def one_hot(label: str, labels: Sequence[str]) -> list[float]:
    """1.0 at the position of ``label`` in ``labels``, 0.0 elsewhere."""
    if label not in labels:
        raise ValueError(f"unknown label {label!r}")
    return [1.0 if lab == label else 0.0 for lab in labels]


@dataclass(frozen=True)
class NetworkRun:
    """The trained layers, the loss after each epoch, and the final outputs."""

    layers: list
    losses: list[float]
    outputs: list


def _layers(w1: np.ndarray, b1: np.ndarray, w2: np.ndarray, b2: np.ndarray) -> list:
    hidden = [(tuple(float(v) for v in w1[:, j]), float(b1[j])) for j in range(w1.shape[1])]
    output = [(tuple(float(v) for v in w2[:, j]), float(b2[j])) for j in range(w2.shape[1])]
    return [hidden, output]


def _sig(z: np.ndarray) -> np.ndarray:
    return 0.5 * (1 + np.tanh(0.5 * z))


def train_network(
    inputs: Sequence[Sequence[float]],
    targets: Sequence[Sequence[float]],
    hidden: int,
    epochs: int,
    rate: float,
    seed: int,
    stop_error: float | None = None,
) -> NetworkRun:
    """Train a network inputs → ``hidden`` sigmoid neurons → one sigmoid per target.

    Weights start from ``numpy.random.default_rng(seed)`` normal(0, 1), biases from 0.
    With ``stop_error``, training stops after the first epoch whose outputs are all
    within ``stop_error`` of their targets.
    """
    x = np.asarray(inputs, dtype=float)
    y = np.asarray(targets, dtype=float)
    if y.ndim == 1:
        y = y[:, None]
    rng = np.random.default_rng(seed)
    w1 = rng.normal(0, 1, (x.shape[1], hidden))
    b1 = np.zeros(hidden)
    w2 = rng.normal(0, 1, (hidden, y.shape[1]))
    b2 = np.zeros(y.shape[1])
    n = len(x)
    losses = []
    for _ in range(epochs):
        h = _sig(x @ w1 + b1)
        out = _sig(h @ w2 + b2)
        clipped = np.clip(out, 1e-12, 1 - 1e-12)
        losses.append(float(-np.sum(y * np.log(clipped) + (1 - y) * np.log(1 - clipped)) / n))
        if stop_error is not None and np.all(np.abs(out - y) < stop_error):
            break
        d_out = (out - y) / n
        d_h = (d_out @ w2.T) * h * (1 - h)
        w2 -= rate * (h.T @ d_out)
        b2 -= rate * d_out.sum(axis=0)
        w1 -= rate * (x.T @ d_h)
        b1 -= rate * d_h.sum(axis=0)
    layers = _layers(w1, b1, w2, b2)
    final = _sig(_sig(x @ w1 + b1) @ w2 + b2)
    outputs = [float(v) for v in final[:, 0]] if final.shape[1] == 1 else final.tolist()
    return NetworkRun(layers, losses, outputs)


def solves_xor(layers: list, tolerance: float = 0.1) -> bool:
    """Whether every XOR output is within ``tolerance`` of its target (and so on its side
    of 0.5)."""
    from introai.learning.reference import forward

    return all(
        abs(forward(layers, x, sigmoid)[0] - t) < tolerance for x, t in zip(XOR_INPUTS, XOR_TARGETS)
    )


def predict_label(
    layers: list, features: Sequence[float], labels: Sequence[str], forward: Callable
) -> str:
    """The label of the largest output of ``forward(layers, features, sigmoid)``; the
    first on a tie."""
    outputs = forward(layers, features, sigmoid)
    return labels[max(range(len(labels)), key=lambda i: (outputs[i], -i))]
