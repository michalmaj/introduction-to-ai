"""Alternative: confusion_matrix counts the (true, predicted) pairs with collections.Counter
and then fills a table of every pair of labels.
"""

from collections import Counter

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

ACCURACY: float | None = 0.667
ACCURACY_ON_BROKEN: float | None = 0.400
MISSED_BROKEN: int | None = 3
ALWAYS_WAIT: float | None = 0.583
BEST_K: int | None = 9
BEST_MEAN: float | None = 0.913


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def accuracy(predicted: list, actual: list) -> float:
    """The share of positions where predicted equals actual."""
    if len(predicted) != len(actual) or not actual:
        raise ValueError("accuracy needs two non-empty lists of the same length")
    right = sum(1 for p, a in zip(predicted, actual) if p == a)
    return right / len(actual)


def confusion_matrix(predicted: list, actual: list, labels: list) -> dict:
    """matrix[true label][predicted label] = the number of robots."""
    if not set(predicted) | set(actual) <= set(labels):
        raise ValueError("a label outside labels")
    pairs = Counter(zip(actual, predicted))
    return {true: {guess: pairs[true, guess] for guess in labels} for true in labels}


def k_fold_splits(n: int, folds: int) -> list:
    """Fold j validates the block of indices j · n // folds … (j + 1) · n // folds − 1."""
    if not 2 <= folds <= n:
        raise ValueError(f"folds must be between 2 and {n}, got {folds}")
    splits = []
    for j in range(folds):
        start = j * n // folds
        end = (j + 1) * n // folds
        validation = list(range(start, end))
        training = list(range(start)) + list(range(end, n))
        splits.append((training, validation))
    return splits


def cross_validate(examples: list, splits: list, k: int, knn) -> float:
    """The mean, over the splits, of the accuracy on the validation examples."""
    scores = []
    for training, validation in splits:
        part = [examples[i] for i in training]
        guesses = [knn(part, examples[i][0], k) for i in validation]
        truth = [examples[i][1] for i in validation]
        scores.append(accuracy(guesses, truth))
    return sum(scores) / len(scores)


def choose_k(examples: list, splits: list, ks: list, knn) -> int:
    """The k with the highest cross_validate; on a tie, the first one."""
    best_k = ks[0]
    best = cross_validate(examples, splits, best_k, knn)
    for k in ks[1:]:
        score = cross_validate(examples, splits, k, knn)
        if score > best:
            best_k, best = k, score
    return best_k
