"""Alternative: best_split sorts the robots by each feature once and moves them from the
right side to the left one by one, updating the label counts, instead of recounting
both sides for every threshold.
"""

import math

from introai.learning.tree import Leaf, Split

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
    n = len(examples)
    whole = entropy([label for _, label in examples])
    best = None
    for feature in range(len(examples[0][0])):
        ordered = sorted(examples, key=lambda e: e[0][feature])
        left, right = {}, {}
        for _, label in ordered:
            right[label] = right.get(label, 0) + 1
        for i in range(n - 1):
            label = ordered[i][1]
            left[label] = left.get(label, 0) + 1
            right[label] -= 1
            a, b = ordered[i][0][feature], ordered[i + 1][0][feature]
            if a == b:
                continue
            m = i + 1
            gain = whole - (m / n * _entropy_of(left, m) + (n - m) / n * _entropy_of(right, n - m))
            if gain > 0 and (best is None or gain > best[2]):
                best = (feature, (a + b) / 2, gain)
    return best


def _entropy_of(counts: dict, n: int) -> float:
    return -sum(c / n * math.log2(c / n) for c in counts.values() if c)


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
