"""Lesson 7.5: decision trees.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: the entropy of eight robots and the gain of two splits, by hand.
Part B: implement entropy, information_gain, best_split and build_tree.

Check your work from the repository root:

    uv run pytest modules/07_machine_learning/05_decision_trees
"""

from introai.learning.tree import Leaf, Split  # noqa: F401 (build_tree returns them)

# ---------------------------------------------------------------------------------------
# Part A: the robots in "Your turn". Numbers rounded to three decimal places, e.g. 0.125;
# the feature as its name, e.g. "speed".
# ---------------------------------------------------------------------------------------

ENTROPY_ROOT: float | None = None  # the entropy of the eight labels, in bits
GAIN_TEMP: float | None = None  # the gain of the split on motor_temp
GAIN_VOLTAGE: float | None = None  # the gain of the split on voltage
BEST_FEATURE: str | None = None  # the feature of the better of the two splits


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - an example is a pair (features, label), as in lesson 7.1;
#   - a split asks features[feature] <= threshold: yes goes left, no goes right;
#   - a tree is Leaf(label) or Split(feature, threshold, left, right), from
#     introai.learning.tree;
#   - no function changes its arguments.
# ---------------------------------------------------------------------------------------


def entropy(labels: list) -> float:
    """−Σ p · log2(p) over the labels' shares; 0.0 for an empty list."""
    raise NotImplementedError(
        "TODO: implement entropy in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def information_gain(examples: list, feature: int, threshold: float) -> float:
    """H(all) − (|L| / n · H(L) + |R| / n · H(R)), L: features[feature] <= threshold."""
    raise NotImplementedError(
        "TODO: implement information_gain in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def best_split(examples: list) -> tuple | None:
    """(feature, threshold, gain) of the split with the largest gain, or None.

    Thresholds are the midpoints between consecutive distinct values of a feature. Try
    the features in order and the thresholds from the smallest; replace the best only
    for a strictly larger gain. Return None when no split has a gain above 0.
    """
    raise NotImplementedError(
        "TODO: implement best_split in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def build_tree(examples: list, max_depth: int):
    """A Leaf or a Split, grown greedily with best_split.

    Return a Leaf when max_depth is 0, all labels are equal or best_split finds nothing;
    its label is the most common one, on a tie the one that appears first in examples.
    Otherwise split and build both sides with max_depth − 1. With no examples, raise a
    ValueError.
    """
    raise NotImplementedError(
        "TODO: implement build_tree in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
