"""Starting points and restarts for k-means (lesson 7.4).

k-means only improves the stations it starts from, so where it starts matters. Two
ways to start:

- ``random_centroids``: k different points of the data, chosen uniformly;
- ``k_means_plus_plus``: the first point uniformly, each next one with probability
  proportional to its squared distance from the nearest station chosen so far (Arthur
  and Vassilvitskii, 2007), so the stations start spread out.

``best_of`` runs k-means from several starts and keeps the run with the smallest SSE.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Sequence

from introai.learning import reference

Point = tuple[float, ...]


def random_centroids(points: Sequence[Point], k: int, rng: random.Random) -> list[Point]:
    """``k`` points of the data, drawn without replacement from the list (two of them can
    share a cell when the data repeat a point)."""
    if not 1 <= k <= len(points):
        raise ValueError(f"k must be between 1 and {len(points)}, got {k}")
    return [tuple(points[i]) for i in rng.sample(range(len(points)), k)]


def _squared(a: Sequence[float], b: Sequence[float]) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b))


def k_means_plus_plus(points: Sequence[Point], k: int, rng: random.Random) -> list[Point]:
    """k-means++: each next station drawn with weight D², the squared distance to the
    nearest station so far (uniformly if every weight is 0)."""
    if not 1 <= k <= len(points):
        raise ValueError(f"k must be between 1 and {len(points)}, got {k}")
    centroids = [tuple(points[rng.randrange(len(points))])]
    nearest = [_squared(p, centroids[0]) for p in points]
    while len(centroids) < k:
        if sum(nearest) == 0:
            chosen = tuple(points[rng.randrange(len(points))])
        else:
            chosen = tuple(rng.choices(points, nearest)[0])
        centroids.append(chosen)
        nearest = [min(d, _squared(p, chosen)) for p, d in zip(points, nearest)]
    return centroids


def best_of(
    points: Sequence[Point],
    k: int,
    starts: int,
    rng: random.Random,
    init: Callable = k_means_plus_plus,
    k_means: Callable = reference.k_means,
) -> tuple[list[Point], list[int], int, float]:
    """The run with the smallest SSE of ``starts`` runs (the first on a tie):
    (centroids, labels, updates, SSE)."""
    best = None
    for _ in range(starts):
        centroids, labels, updates = k_means(points, init(points, k, rng))
        value = reference.sse(points, centroids, labels)
        if best is None or value < best[3]:
            best = (centroids, labels, updates, value)
    return best
