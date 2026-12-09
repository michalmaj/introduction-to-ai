"""Mutant: best_split puts each threshold at a value of the data instead of halfway to the
next one.

Violated requirement: thresholds are the midpoints between consecutive distinct values.
The robots are split the same way, but a new robot between the two values goes the
other way.
Common mistake in the lesson: "A threshold at a value".
"""

import math

from introai.learning.tree import Leaf, Split

CAUGHT_BY = ("test_best_split_examples",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

ENTROPY_ROOT: float | None = 1.5
GAIN_TEMP: float | None = 0.549
GAIN_VOLTAGE: float | None = 0.811
BEST_FEATURE: str | None = "voltage"


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def entropy(labels: list) -> float:
    """−Σ p · log2(p) over the labels' shares; 0.0 for an empty list."""
    n = len(labels)
    if n == 0:
        return 0.0
    counts = {}
    for label in labels:
        counts[label] = counts.get(label, 0) + 1
    return -sum(c / n * math.log2(c / n) for c in counts.values())


def information_gain(examples: list, feature: int, threshold: float) -> float:
    """H(all) − (|L| / n · H(L) + |R| / n · H(R)), L: features[feature] <= threshold."""
    left = [label for features, label in examples if features[feature] <= threshold]
    right = [label for features, label in examples if features[feature] > threshold]
    n = len(examples)
    whole = entropy([label for _, label in examples])
    return whole - (len(left) / n * entropy(left) + len(right) / n * entropy(right))


def best_split(examples: list) -> tuple | None:
    """(feature, threshold, gain) of the split with the largest gain, or None."""
    best = None
    for feature in range(len(examples[0][0])):
        values = sorted({features[feature] for features, _ in examples})
        for a, b in zip(values, values[1:]):
            threshold = a
            gain = information_gain(examples, feature, threshold)
            if gain > 0 and (best is None or gain > best[2]):
                best = (feature, threshold, gain)
    return best


def majority(labels: list) -> str:
    counts = {}
    for label in labels:
        counts[label] = counts.get(label, 0) + 1
    most = max(counts.values())
    for label in labels:
        if counts[label] == most:
            return label


def build_tree(examples: list, max_depth: int):
    """A Leaf or a Split, grown greedily with best_split."""
    if not examples:
        raise ValueError("build_tree needs at least one example")
    labels = [label for _, label in examples]
    if max_depth == 0 or len(set(labels)) == 1:
        return Leaf(majority(labels))
    split = best_split(examples)
    if split is None:
        return Leaf(majority(labels))
    feature, threshold, _ = split
    left = [e for e in examples if e[0][feature] <= threshold]
    right = [e for e in examples if e[0][feature] > threshold]
    return Split(feature, threshold, build_tree(left, max_depth - 1),
                 build_tree(right, max_depth - 1))  # fmt: skip
