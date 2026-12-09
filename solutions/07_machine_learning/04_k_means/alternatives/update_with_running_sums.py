"""Alternative: update_centroids adds up each cluster's coordinates and counts its points
in one pass over the points, then divides.
"""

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
    sums = [[0.0] * len(c) for c in centroids]
    counts = [0] * len(centroids)
    for point, label in zip(points, labels):
        counts[label] += 1
        for axis, value in enumerate(point):
            sums[label][axis] += value
    return [
        tuple(s / counts[j] for s in sums[j]) if counts[j] else tuple(centroids[j])
        for j in range(len(centroids))
    ]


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
