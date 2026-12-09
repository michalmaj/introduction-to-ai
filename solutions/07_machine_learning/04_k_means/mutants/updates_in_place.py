"""Mutant: update_centroids writes the new stations into the list it was given.

Violated requirement: no function changes its arguments; the caller's stations stay.
Common mistake in the lesson: "Stations changed in place".
"""

CAUGHT_BY = ("test_inputs_unchanged",)
# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

AT_FIRST_STATION: int | None = 3
FIRST_STATION: tuple | None = (1.333, 2.0)
SECOND_STATION: tuple | None = (4.8, 5.4)
SSE_AFTER: float | None = 30.667
ASSIGNMENT_CHANGES: bool | None = False


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def squared_distance(a: tuple, b: tuple) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b))


def assign(points: list, centroids: list) -> list:
    """For each point, the index of the nearest centroid; on a tie, the smaller index."""
    labels = []
    for point in points:
        best = 0
        for j in range(1, len(centroids)):
            if squared_distance(point, centroids[j]) < squared_distance(point, centroids[best]):
                best = j
        labels.append(best)
    return labels


def update_centroids(points: list, labels: list, centroids: list) -> list:
    """The mean of each cluster's points; a cluster without points keeps its centroid."""
    result = centroids
    for j, old in enumerate(list(centroids)):
        members = [p for p, label in zip(points, labels) if label == j]
        if members:
            result[j] = tuple(sum(p[axis] for p in members) / len(members)
                              for axis in range(len(old)))  # fmt: skip
        else:
            result[j] = tuple(old)
    return result


def sse(points: list, centroids: list, labels: list) -> float:
    """The sum of squared distances from each point to its own centroid."""
    return sum(squared_distance(p, centroids[label]) for p, label in zip(points, labels))


def k_means(points: list, centroids: list, max_iterations: int = 100) -> tuple:
    """(centroids, labels, updates): Lloyd's algorithm from the given centroids."""
    current = [tuple(c) for c in centroids]
    labels = None
    updates = 0
    while updates < max_iterations:
        new = assign(points, current)
        if new == labels:
            break
        labels = new
        current = update_centroids(points, labels, current)
        updates += 1
    if labels is None:
        labels = assign(points, current)
    return current, labels, updates
