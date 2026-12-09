"""Reference implementations for module 7.

- 7.1: ``distance``, ``feature_stats``, ``standardize``, ``nearest``, ``knn_classify``;
- 7.2: ``accuracy``, ``confusion_matrix``, ``k_fold_splits``, ``cross_validate``,
  ``choose_k``;
- 7.3: ``perceptron_output``, ``train_perceptron`` (with ``perceptron_steps``, its trace,
  and ``epochs_used``), ``forward``;
- 7.4: ``assign``, ``update_centroids``, ``sse``, ``k_means`` (with ``kmeans_steps``, its
  trace);
- 7.5: ``entropy``, ``information_gain``, ``thresholds``, ``best_split``, ``build_tree``.

An example is a pair ``(features, label)``: a tuple of numbers and a string. Lesson
``task.py`` files never import the function the student writes from here; tests and
notebooks do.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from introai.learning.tree import Leaf, Split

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


# --- 7.4: k-means -----------------------------------------------------------------------

Point = Sequence[float]


def _squared(a: Point, b: Point) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b, strict=True))


def assign(points: Sequence[Point], centroids: Sequence[Point]) -> list[int]:
    """For each point, the index of the nearest centroid; on a tie, the smaller index."""
    return [
        min(range(len(centroids)), key=lambda j: (_squared(p, centroids[j]), j)) for p in points
    ]


def update_centroids(
    points: Sequence[Point], labels: Sequence[int], centroids: Sequence[Point]
) -> list[tuple[float, ...]]:
    """The mean of each cluster's points; a cluster without points keeps its centroid."""
    result = []
    for j, old in enumerate(centroids):
        members = [p for p, label in zip(points, labels) if label == j]
        if members:
            result.append(tuple(sum(values) / len(members) for values in zip(*members)))
        else:
            result.append(tuple(old))
    return result


def sse(points: Sequence[Point], centroids: Sequence[Point], labels: Sequence[int]) -> float:
    """The sum of squared distances from each point to its cluster's centroid."""
    return sum(_squared(p, centroids[label]) for p, label in zip(points, labels))


@dataclass(frozen=True)
class KMeansStep:
    """One update: the assignment it used, the new centroids and their SSE."""

    labels: list[int]
    centroids: list[tuple[float, ...]]
    sse: float


def kmeans_steps(
    points: Sequence[Point], centroids: Sequence[Point], max_iterations: int = 100
) -> list[KMeansStep]:
    """Lloyd's algorithm step by step (see ``k_means``)."""
    current = [tuple(c) for c in centroids]
    previous = None
    steps = []
    for _ in range(max_iterations):
        labels = assign(points, current)
        if labels == previous:
            break
        current = update_centroids(points, labels, current)
        steps.append(KMeansStep(labels, current, sse(points, current, labels)))
        previous = labels
    return steps


def k_means(
    points: Sequence[Point], centroids: Sequence[Point], max_iterations: int = 100
) -> tuple[list[tuple[float, ...]], list[int], int]:
    """Assign, and stop if the assignment did not change; otherwise update the centroids.
    Returns (centroids, labels, number of updates)."""
    steps = kmeans_steps(points, centroids, max_iterations)
    if not steps:
        current = [tuple(c) for c in centroids]
        return current, assign(points, current), 0
    return steps[-1].centroids, steps[-1].labels, len(steps)


# --- 7.5: decision trees ----------------------------------------------------------------


def entropy(labels: Sequence[str]) -> float:
    """In bits; 0.0 for an empty list. Summed over the counts in increasing order."""
    n = len(labels)
    if n == 0:
        return 0.0
    counts = sorted(Counter(labels).values())
    return -sum(c / n * math.log2(c / n) for c in counts)


def information_gain(examples: Sequence[Example], feature: int, threshold: float) -> float:
    """H(all) − (|L| / n · H(L) + |R| / n · H(R)), with L: features[feature] <= threshold."""
    left = [label for f, label in examples if f[feature] <= threshold]
    right = [label for f, label in examples if f[feature] > threshold]
    n = len(examples)
    whole = entropy([label for _, label in examples])
    return whole - (len(left) / n * entropy(left) + len(right) / n * entropy(right))


def thresholds(examples: Sequence[Example], feature: int) -> list[float]:
    """The midpoints between consecutive distinct values of a feature, increasing."""
    values = sorted({f[feature] for f, _ in examples})
    return [(a + b) / 2 for a, b in zip(values, values[1:])]


def best_split(examples: Sequence[Example]) -> tuple[int, float, float] | None:
    """(feature, threshold, gain) with the largest gain; features in order, thresholds from
    the smallest, only a strictly larger gain replaces the best. None if no gain is > 0."""
    best = None
    for feature in range(len(examples[0][0])):
        for threshold in thresholds(examples, feature):
            gain = information_gain(examples, feature, threshold)
            if gain > 0 and (best is None or gain > best[2]):
                best = (feature, threshold, gain)
    return best


def _majority(labels: Sequence[str]) -> str:
    counts = Counter(labels)
    most = max(counts.values())
    return next(label for label in labels if counts[label] == most)


def build_tree(examples: Sequence[Example], max_depth: int) -> Leaf | Split:
    """A leaf when max_depth is 0, all labels are equal or no split helps; otherwise a
    split on ``best_split`` with both children built one level shallower."""
    if not examples:
        raise ValueError("build_tree needs at least one example")
    labels = [label for _, label in examples]
    if max_depth == 0 or len(set(labels)) == 1:
        return Leaf(_majority(labels))
    split = best_split(examples)
    if split is None:
        return Leaf(_majority(labels))
    feature, threshold, _ = split
    left = [e for e in examples if e[0][feature] <= threshold]
    right = [e for e in examples if e[0][feature] > threshold]
    return Split(
        feature,
        threshold,
        build_tree(left, max_depth - 1),
        build_tree(right, max_depth - 1),
    )
