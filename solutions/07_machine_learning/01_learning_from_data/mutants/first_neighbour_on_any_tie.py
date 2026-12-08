"""Mutant: on any tie in votes, knn_classify returns the label of the nearest neighbour,
even when that label is not one of the tied labels.

Violated requirement: a tie is decided among the tied labels only: the tied label whose
neighbour is closest wins.
Common mistake in the lesson: "The nearest neighbour's label on any tie".
"""

import math

CAUGHT_BY = ("test_knn_classify_breaks_vote_ties",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

NEAREST_RAW: int | None = 4
NEAREST_SCALED: int | None = 3
SCALED_DISTANCE_TO_3: float | None = 0.583
LABEL_1NN: str | None = "replace_battery"
LABEL_3NN: str | None = "wait"


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def distance(a: tuple, b: tuple) -> float:
    """The Euclidean distance: the square root of the sum of (a_i − b_i)² over features."""
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def feature_stats(examples: list) -> tuple[list, list]:
    """(means, deviations) of each feature; the deviation divides by n."""
    if len(examples) < 2:
        raise ValueError("feature_stats needs at least 2 examples")
    n = len(examples)
    width = len(examples[0][0])
    means = [sum(features[i] for features, _ in examples) / n for i in range(width)]
    deviations = []
    for i in range(width):
        squares = sum((features[i] - means[i]) ** 2 for features, _ in examples)
        deviations.append(math.sqrt(squares / n))
    return means, deviations


def standardize(features: tuple, means: list, deviations: list) -> tuple:
    """(x − mean) / deviation for each feature; 0.0 where the deviation is 0."""
    return tuple(0.0 if s == 0 else (x - m) / s for x, m, s in zip(features, means, deviations))


def nearest(examples: list, query: tuple, k: int) -> list:
    """The k examples closest to query, closest first; ties keep the order of examples."""
    if not 1 <= k <= len(examples):
        raise ValueError(f"k must be between 1 and {len(examples)}, got {k}")
    ordered = sorted(examples, key=lambda example: distance(example[0], query))
    return ordered[:k]


def knn_classify(examples: list, query: tuple, k: int) -> str:
    """The most common label among the k nearest; on a tie, the closest one's label."""
    neighbours = nearest(examples, query, k)
    votes = {}
    for _, label in neighbours:
        votes[label] = votes.get(label, 0) + 1
    most = max(votes.values())
    if list(votes.values()).count(most) > 1:
        return neighbours[0][1]  # any tie: the first neighbour's label
    for _, label in neighbours:
        if votes[label] == most:
            return label
