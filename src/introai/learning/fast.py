"""Fast kNN sweeps for the notebooks of module 7 (NumPy).

They give the same answers as ``introai.learning.reference`` — the same distances, equal
distances in the order of the examples, a tie in votes to the closest neighbour's label —
but compute each query's neighbours once for every k, so a curve over many k takes
seconds instead of minutes.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence

import numpy as np

from introai.learning.reference import Example, accuracy, vote

_CHUNK = 200


def _orders(train: Sequence[Example], queries: Sequence[Sequence[float]], most: int):
    """For each query, the indices of its ``most`` nearest examples, closest first."""
    points = np.asarray([f for f, _ in train], dtype=float)
    for start in range(0, len(queries), _CHUNK):
        block = np.asarray(queries[start : start + _CHUNK], dtype=float)
        squared = ((block[:, None, :] - points[None, :, :]) ** 2).sum(axis=2)
        order = np.argsort(np.sqrt(squared), axis=1, kind="stable")[:, :most]
        yield from order


def knn_curve(
    train: Sequence[Example], queries: Sequence[Sequence[float]], ks: Sequence[int]
) -> dict[int, list[str]]:
    """``knn_classify(train, q, k)`` for every query ``q`` and every k in ``ks``."""
    if not ks or not all(1 <= k <= len(train) for k in ks):
        raise ValueError(f"every k must be between 1 and {len(train)}")
    labels = [label for _, label in train]
    curve: dict[int, list[str]] = {k: [] for k in ks}
    for order in _orders(train, queries, max(ks)):
        for k in ks:
            neighbours = [(None, labels[i]) for i in order[:k]]
            curve[k].append(vote(neighbours))
    return curve


def cv_curve(
    examples: Sequence[Example],
    splits: Sequence[tuple[Sequence[int], Sequence[int]]],
    ks: Sequence[int],
) -> dict[int, float]:
    """``cross_validate(examples, splits, k, knn_classify)`` for every k in ``ks``."""
    scores: dict[int, list[float]] = {k: [] for k in ks}
    for training, validation in splits:
        part = [examples[i] for i in training]
        truth = [examples[i][1] for i in validation]
        curve = knn_curve(part, [examples[i][0] for i in validation], ks)
        for k in ks:
            scores[k].append(accuracy(curve[k], truth))
    return {k: sum(s) / len(s) for k, s in scores.items()}


def label_counts(rows: Sequence[Example]) -> Counter:
    """How many examples have each label."""
    return Counter(label for _, label in rows)
