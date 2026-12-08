"""Reference implementations for module 7.

- 7.1: ``distance``, ``feature_stats``, ``standardize``, ``nearest``, ``knn_classify``;
- 7.2: ``accuracy``, ``confusion_matrix``, ``k_fold_splits``, ``cross_validate``,
  ``choose_k``;
- 7.3: ``perceptron_output``, ``train_perceptron`` (with ``perceptron_steps``, its trace,
  and ``epochs_used``), ``forward``.

An example is a pair ``(features, label)``: a tuple of numbers and a string. Lesson
``task.py`` files never import the function the student writes from here; tests and
notebooks do.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass

Example = tuple[Sequence[float], str]
Knn = Callable[[Sequence[Example], Sequence[float], int], str]

# --- 7.1: kNN ---------------------------------------------------------------------------


def distance(a: Sequence[float], b: Sequence[float]) -> float:
    """The Euclidean distance between two points with the same number of features."""
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b, strict=True)))


def feature_stats(examples: Sequence[Example]) -> tuple[list[float], list[float]]:
    """The mean and the standard deviation (divided by n) of each feature."""
    if len(examples) < 2:
        raise ValueError("feature_stats needs at least 2 examples")
    n = len(examples)
    width = len(examples[0][0])
    means = [sum(f[i] for f, _ in examples) / n for i in range(width)]
    deviations = [
        math.sqrt(sum((f[i] - means[i]) ** 2 for f, _ in examples) / n) for i in range(width)
    ]
    return means, deviations


def standardize(
    features: Sequence[float], means: Sequence[float], deviations: Sequence[float]
) -> tuple[float, ...]:
    """(x − mean) / deviation for each feature; 0.0 where the deviation is 0."""
    return tuple(
        0.0 if s == 0 else (x - m) / s for x, m, s in zip(features, means, deviations, strict=True)
    )


def nearest(examples: Sequence[Example], query: Sequence[float], k: int) -> list[Example]:
    """The ``k`` examples closest to ``query``, closest first; ties keep the input order."""
    if not 1 <= k <= len(examples):
        raise ValueError(f"k must be between 1 and {len(examples)}, got {k}")
    order = sorted(range(len(examples)), key=lambda i: distance(examples[i][0], query))
    return [examples[i] for i in order[:k]]


def vote(neighbours: Sequence[Example]) -> str:
    """The most common label; on a tie, the tied label whose neighbour comes first."""
    counts = Counter(label for _, label in neighbours)
    most = max(counts.values())
    return next(label for _, label in neighbours if counts[label] == most)


def knn_classify(examples: Sequence[Example], query: Sequence[float], k: int) -> str:
    """The majority label among the ``k`` nearest examples (ties: the closest)."""
    return vote(nearest(examples, query, k))


# --- 7.2: evaluation --------------------------------------------------------------------


def accuracy(predicted: Sequence[str], actual: Sequence[str]) -> float:
    """The share of positions where the prediction equals the true label."""
    if len(predicted) != len(actual) or not actual:
        raise ValueError("accuracy needs two non-empty lists of the same length")
    return sum(p == a for p, a in zip(predicted, actual)) / len(actual)


def confusion_matrix(
    predicted: Sequence[str], actual: Sequence[str], labels: Sequence[str]
) -> dict[str, dict[str, int]]:
    """``matrix[true][predicted]``: counts for every pair of ``labels``, zeros included."""
    if len(predicted) != len(actual):
        raise ValueError("predicted and actual must have the same length")
    matrix = {a: {p: 0 for p in labels} for a in labels}
    for p, a in zip(predicted, actual):
        if p not in matrix or a not in matrix:
            raise ValueError(f"unknown label {p if p not in matrix else a!r}")
        matrix[a][p] += 1
    return matrix


def k_fold_splits(n: int, folds: int) -> list[tuple[list[int], list[int]]]:
    """(training indices, validation indices) for each fold; fold j validates the block
    ``j · n // folds`` … ``(j + 1) · n // folds − 1``."""
    if not 2 <= folds <= n:
        raise ValueError(f"folds must be between 2 and n = {n}, got {folds}")
    splits = []
    for j in range(folds):
        start, end = j * n // folds, (j + 1) * n // folds
        splits.append(([*range(start), *range(end, n)], list(range(start, end))))
    return splits


def cross_validate(
    examples: Sequence[Example],
    splits: Sequence[tuple[Sequence[int], Sequence[int]]],
    k: int,
    knn: Knn = knn_classify,
) -> float:
    """The mean, over the splits, of the validation accuracy of ``knn`` trained on the
    training part only."""
    scores = []
    for training, validation in splits:
        part = [examples[i] for i in training]
        guesses = [knn(part, examples[i][0], k) for i in validation]
        scores.append(accuracy(guesses, [examples[i][1] for i in validation]))
    return sum(scores) / len(scores)


def choose_k(
    examples: Sequence[Example],
    splits: Sequence[tuple[Sequence[int], Sequence[int]]],
    ks: Sequence[int],
    knn: Knn = knn_classify,
) -> int:
    """The k with the highest ``cross_validate``; on a tie, the first in ``ks``."""
    best_k, best = None, -1.0
    for k in ks:
        score = cross_validate(examples, splits, k, knn)
        if score > best:
            best_k, best = k, score
    if best_k is None:
        raise ValueError("ks is empty")
    return best_k


# --- 7.3: the perceptron and the forward pass -------------------------------------------


def perceptron_output(weights: Sequence[float], bias: float, x: Sequence[float]) -> int:
    """1 if Σ wᵢxᵢ + b > 0, else 0."""
    return 1 if sum(w * v for w, v in zip(weights, x, strict=True)) + bias > 0 else 0


@dataclass(frozen=True)
class PerceptronStep:
    """One example in one epoch: the sum, the output, and the weights after the step."""

    epoch: int
    x: tuple
    y: int
    total: float
    output: int
    weights: tuple[float, ...]
    bias: float
    updated: bool


def perceptron_steps(
    examples: Sequence[tuple[Sequence[float], int]], epochs: int, rate: float = 1.0
) -> list[PerceptronStep]:
    """The perceptron learning rule step by step (see ``train_perceptron``)."""
    weights = [0.0] * len(examples[0][0])
    bias = 0.0
    steps = []
    for epoch in range(1, epochs + 1):
        mistakes = 0
        for x, y in examples:
            total = sum(w * v for w, v in zip(weights, x, strict=True)) + bias
            output = 1 if total > 0 else 0
            if output != y:
                mistakes += 1
                weights = [w + rate * (y - output) * v for w, v in zip(weights, x)]
                bias += rate * (y - output)
            steps.append(
                PerceptronStep(epoch, tuple(x), y, total, output, tuple(weights), bias, output != y)
            )
        if mistakes == 0:
            break
    return steps


def epochs_used(steps: Sequence[PerceptronStep]) -> int | None:
    """The epoch with no mistakes that ended training, or None if there was none."""
    if not steps:
        return None
    last = steps[-1].epoch
    return None if any(s.updated for s in steps if s.epoch == last) else last


def train_perceptron(
    examples: Sequence[tuple[Sequence[float], int]], epochs: int, rate: float = 1.0
) -> tuple[list[float], float]:
    """Start from zeros; after each wrong example add rate · (y − output) · xᵢ to each
    weight and rate · (y − output) to the bias; stop after an epoch with no mistakes or
    after ``epochs`` epochs."""
    steps = perceptron_steps(examples, epochs, rate)
    if not steps:
        return [0.0] * len(examples[0][0]), 0.0
    return list(steps[-1].weights), steps[-1].bias


Neuron = tuple[Sequence[float], float]


def forward(
    network: Sequence[Sequence[Neuron]], x: Sequence[float], activation: Callable
) -> list[float]:
    """The outputs of the last layer: each neuron gives activation(Σ wᵢ · inputᵢ + b),
    and each layer takes the previous layer's outputs."""
    values = list(x)
    for layer in network:
        outputs = []
        for weights, bias in layer:
            if len(weights) != len(values):
                raise ValueError(
                    f"a neuron has {len(weights)} weights but its layer gets {len(values)} inputs"
                )
            outputs.append(activation(sum(w * v for w, v in zip(weights, values)) + bias))
        values = outputs
    return values
