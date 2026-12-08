"""Lesson 7.2: generalization and overfitting.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: evaluate twelve robots by hand and choose k from a cross-validation table.
Part B: implement accuracy, confusion_matrix, k_fold_splits, cross_validate and choose_k.

Check your work from the repository root:

    uv run pytest modules/07_machine_learning/02_generalization
"""

# ---------------------------------------------------------------------------------------
# Part A: the robots and the table in "Your turn". Shares rounded to three decimal
# places, e.g. 0.125; counts and k as integers, e.g. 4.
# ---------------------------------------------------------------------------------------

ACCURACY: float | None = None  # the share of the twelve robots with the right label
ACCURACY_ON_BROKEN: float | None = None  # the same share among the broken robots only
MISSED_BROKEN: int | None = None  # broken robots that were predicted wait
ALWAYS_WAIT: float | None = None  # the accuracy of the answer "always wait"
BEST_K: int | None = None  # the k with the highest mean validation accuracy
BEST_MEAN: float | None = None  # that mean


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - an example is a pair (features, label), as in lesson 7.1;
#   - a split is a pair (training indices, validation indices), e.g. ([2, 3], [0, 1]);
#   - knn is a function knn(examples, features, k) -> label, e.g. knn_classify of
#     lesson 7.1; the tests and the notebook pass it in;
#   - no function changes its arguments.
# ---------------------------------------------------------------------------------------


def accuracy(predicted: list, actual: list) -> float:
    """The share of positions where predicted equals actual.

    If the lists differ in length or are empty, raise a ValueError.
    """
    raise NotImplementedError(
        "TODO: implement accuracy in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def confusion_matrix(predicted: list, actual: list, labels: list) -> dict:
    """matrix[true label][predicted label] = the number of robots.

    Rows and columns follow the order of labels, and every pair of labels is there, with
    0 where no robot fell. If a label is not in labels, raise a ValueError.
    """
    raise NotImplementedError(
        "TODO: implement confusion_matrix in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def k_fold_splits(n: int, folds: int) -> list:
    """folds pairs (training indices, validation indices) for the indices 0 … n − 1.

    The validation sets do not overlap and cover every index; their sizes differ by at
    most 1; the training indices are all the others; both lists are increasing. If folds
    is below 2 or above n, raise a ValueError.
    """
    raise NotImplementedError(
        "TODO: implement k_fold_splits in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def cross_validate(examples: list, splits: list, k: int, knn) -> float:
    """The mean, over the splits, of the accuracy on the validation examples.

    For each split, classify every validation example with knn(training examples,
    features, k), where the training examples are those of the training indices, in the
    order of examples.
    """
    raise NotImplementedError(
        "TODO: implement cross_validate in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def choose_k(examples: list, splits: list, ks: list, knn) -> int:
    """The k of ks with the highest cross_validate; on a tie, the one that comes first."""
    raise NotImplementedError(
        "TODO: implement choose_k in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
