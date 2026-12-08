"""Lesson 7.1: learning from data and kNN.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: find the nearest robots by hand, in measurement units and after standardizing.
Part B: implement distance, feature_stats, standardize, nearest and knn_classify.

Check your work from the repository root:

    uv run pytest modules/07_machine_learning/01_learning_from_data
"""

# ---------------------------------------------------------------------------------------
# Part A: the robots in "Your turn". Robot numbers as integers, e.g. 2; the distance
# rounded to three decimal places, e.g. 1.234; labels as strings, e.g. "full_service".
# ---------------------------------------------------------------------------------------

NEAREST_RAW: int | None = None  # the nearest robot in measurement units
NEAREST_SCALED: int | None = None  # the nearest robot after standardizing
SCALED_DISTANCE_TO_3: float | None = None  # the standardized distance to robot 3
LABEL_1NN: str | None = None  # 1-NN after standardizing
LABEL_3NN: str | None = None  # 3-NN after standardizing


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - features are a tuple of numbers, e.g. (25.1, 60.0, 1.48, 44.7);
#   - an example is a pair (features, label), e.g. ((25.1, 60.0, 1.48, 44.7), "wait");
#   - no function changes its arguments.
# ---------------------------------------------------------------------------------------


def distance(a: tuple, b: tuple) -> float:
    """The Euclidean distance: the square root of the sum of (a_i − b_i)² over features."""
    raise NotImplementedError(
        "TODO: implement distance in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def feature_stats(examples: list) -> tuple[list, list]:
    """(means, deviations): the mean and the standard deviation of each feature.

    The deviation is the square root of the mean squared difference from the mean;
    dividing by n or by n − 1 are both accepted. With fewer than 2 examples, raise a
    ValueError. Do not change the examples.
    """
    raise NotImplementedError(
        "TODO: implement feature_stats in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def standardize(features: tuple, means: list, deviations: list) -> tuple:
    """(x − mean) / deviation for each feature; 0.0 where the deviation is 0."""
    raise NotImplementedError(
        "TODO: implement standardize in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def nearest(examples: list, query: tuple, k: int) -> list:
    """The k examples closest to query, closest first.

    Examples at the same distance keep the order they have in examples. If k is not
    between 1 and len(examples), raise a ValueError. Do not change the examples.
    """
    raise NotImplementedError(
        "TODO: implement nearest in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def knn_classify(examples: list, query: tuple, k: int) -> str:
    """The most common label among the k nearest examples.

    On a tie in votes, the tied label whose neighbour comes first in the list of
    neighbours (the closest one) wins.
    """
    raise NotImplementedError(
        "TODO: implement knn_classify in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
