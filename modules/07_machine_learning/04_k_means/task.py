"""Lesson 7.4: k-means clustering.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: one round of k-means by hand: assign eight picks, move the two stations.
Part B: implement assign, update_centroids, sse and k_means.

Check your work from the repository root:

    uv run pytest modules/07_machine_learning/04_k_means
"""

# ---------------------------------------------------------------------------------------
# Part A: the picks in "Your turn". A count as an integer, e.g. 6; a station as a tuple
# (row, col) rounded to three decimal places, e.g. (2.5, 7.25); the SSE rounded to three
# decimal places, e.g. 12.5; the last answer True or False.
# ---------------------------------------------------------------------------------------

AT_FIRST_STATION: int | None = None  # picks assigned to station 1 in the first assignment
FIRST_STATION: tuple | None = None  # station 1 after the first update
SECOND_STATION: tuple | None = None  # station 2 after the first update
SSE_AFTER: float | None = None  # the SSE after the first update
ASSIGNMENT_CHANGES: bool | None = None  # does the second assignment differ from the first?


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a point is a tuple of numbers, e.g. (3.0, 12.0) for row 3, column 12;
#   - centroids is a list of points: centroids[0] is station 1, centroids[1] station 2;
#   - labels is a list with the index of each point's station (0, 1, ...);
#   - no function changes its arguments.
# ---------------------------------------------------------------------------------------


def assign(points: list, centroids: list) -> list:
    """For each point, the index of the nearest centroid (Euclidean distance).

    On a tie, the smaller index.
    """
    raise NotImplementedError(
        "TODO: implement assign in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def update_centroids(points: list, labels: list, centroids: list) -> list:
    """The new centroids: the mean of the points of each cluster.

    A cluster without points keeps its centroid. Return a new list of tuples.
    """
    raise NotImplementedError(
        "TODO: implement update_centroids in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def sse(points: list, centroids: list, labels: list) -> float:
    """The sum of squared distances from each point to its own centroid."""
    raise NotImplementedError(
        "TODO: implement sse in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def k_means(points: list, centroids: list, max_iterations: int = 100) -> tuple:
    """(centroids, labels, updates): Lloyd's algorithm from the given centroids.

    Repeat: assign the points; if the assignment equals the previous one, stop;
    otherwise update the centroids. updates is the number of updates made. Stop also
    after max_iterations updates; labels is then the assignment the last update used.
    """
    raise NotImplementedError(
        "TODO: implement k_means in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
