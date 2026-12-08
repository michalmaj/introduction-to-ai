"""Self-check for lesson 7.2: generalization and overfitting.

Run from the repository root:

    uv run pytest modules/07_machine_learning/02_generalization

Part A answers are compared with the course's numbers: counts and k exactly, shares
within ±0.002. Part B is compared with the course's reference on hand-made labels and on
robots of the service log, and checked for properties every correct implementation has:
an accuracy is a share, a confusion matrix has a row for every true label, folds cover
every robot once, cross-validation never trains on the robots it validates on, ties in
the choice of k go to the first k, and inputs are not changed.
"""

import copy

import pytest

from introai.learning.examples import cv_exercise, evaluation_exercise
from introai.learning.reference import accuracy as course_accuracy
from introai.learning.reference import choose_k as course_choose_k
from introai.learning.reference import confusion_matrix as course_confusion
from introai.learning.reference import cross_validate as course_cross_validate
from introai.learning.reference import feature_stats, knn_classify, standardize
from introai.learning.reference import k_fold_splits as course_splits
from introai.learning.robots import measurements_train
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 400_000  # lines executed in task.py during one call
TOLERANCE = 1e-9

PREDICTED = ["wait", "reduce_load", "wait", "replace_battery", "wait", "wait", "reduce_load"]
ACTUAL = ["wait", "reduce_load", "reduce_load", "replace_battery", "wait", "repair_charger",
          "wait"]  # fmt: skip


def log_robots(n):
    """The first n robots of the training log, standardized."""
    rows = measurements_train()[:n]
    means, deviations = feature_stats(rows)
    return [(standardize(f, means, deviations), label) for f, label in rows]


def run(impl, name, *args):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except KeyError as error:
        failure = (
            f"{name} looked up the key {error}, which is not there. A confusion matrix has "
            "a row and a column for every label in labels."
        )
    except (IndexError, TypeError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}). An example is a pair (features, "
            "label); a split is a pair (training indices, validation indices)."
        )
    except ValueError as error:
        failure = f"{name} raised ValueError ({error}) on an ordinary case."
    except ZeroDivisionError:
        failure = f"{name} divided by zero on an ordinary case: no list here is empty."
    except RecursionError:
        failure = f"{name} recursed too deeply. A loop is all it needs."
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). Is "
            "there a loop that never ends?"
        )
    pytest.fail(failure, pytrace=False)


def raises_value_error(impl, name, *args, why):
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = getattr(impl, name)(*args)
        failure = f"{name}{args!r} returned {got!r}: {why}, raise a ValueError"
    except ValueError:
        return
    except NotImplementedError as error:
        failure = str(error)
    except (IndexError, KeyError, ZeroDivisionError, TypeError) as error:
        failure = (
            f"{name}{args!r} raised {type(error).__name__}: {why}; check this first and raise "
            "a ValueError"
        )
    except StepBudgetExceeded:
        failure = f"{name} ran for too long"
    pytest.fail(failure, pytrace=False)


def share(got, call):
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the result?", pytrace=False)
    if isinstance(got, bool) or not isinstance(got, int | float):
        pytest.fail(f"{call} returned {got!r}: expected a number", pytrace=False)
    return got


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    ex = evaluation_exercise()
    actual, predicted = list(ex.actual), list(ex.predicted)
    broken = [(p, a) for p, a in zip(predicted, actual) if a != "wait"]
    best_k, best_mean = cv_exercise().best()
    shares = {
        "ACCURACY": course_accuracy(predicted, actual),
        "ACCURACY_ON_BROKEN": sum(p == a for p, a in broken) / len(broken),
        "ALWAYS_WAIT": course_accuracy(["wait"] * len(actual), actual),
        "BEST_MEAN": best_mean,
    }
    counts = {"MISSED_BROKEN": sum(p == "wait" for p, _ in broken), "BEST_K": best_k}
    wrong = 0
    for name, expected in shares.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int | float) or not 0 <= value <= 1:
            pytest.fail(f"Part A: {name} is a share such as 0.125", pytrace=False)
        wrong += abs(value - expected) > 0.002
    for name, expected in counts.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int):
            pytest.fail(f"Part A: {name} is a whole number", pytrace=False)
        wrong += value != expected
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 6 answers are not right yet. Count the robots: all of "
            "them for the accuracy, only those whose true label is not wait for the broken "
            "ones; the mean of a row of the table is the sum of its folds divided by 3.",
            pytrace=False,
        )


# --- Part B: accuracy and the confusion matrix -------------------------------------------


def check_accuracy(impl, predicted, actual):
    call = f"accuracy({predicted!r}, {actual!r})"
    got = share(run(impl, "accuracy", list(predicted), list(actual)), call)
    expected = course_accuracy(predicted, actual)
    if abs(got - expected) <= TOLERANCE:
        return
    right = sum(p == a for p, a in zip(predicted, actual))
    if got == right:
        why = "This is the number of right answers: divide it by the number of robots."
    elif abs(got - (1 - expected)) <= TOLERANCE:
        why = "This is the share of mistakes: count the positions where the labels are equal."
    else:
        why = "Accuracy is the share of positions where the prediction equals the true label."
    pytest.fail(f"{call} returned {got!r}, expected {expected!r}. {why}", pytrace=False)


def test_accuracy_examples(impl):
    check_accuracy(impl, PREDICTED, ACTUAL)
    check_accuracy(impl, ["wait", "wait"], ["wait", "wait"])
    check_accuracy(impl, ["fix", "fix", "fix"], ["wait", "wait", "wait"])
    check_accuracy(impl, ["a", "b", "a", "b"], ["a", "a", "a", "a"])


def test_accuracy_rejects_bad_lists(impl):
    raises_value_error(impl, "accuracy", ["a"], ["a", "b"], why="the lists differ in length")
    raises_value_error(impl, "accuracy", [], [], why="with no robots there is no accuracy")


def check_confusion(impl, predicted, actual, labels):
    call = f"confusion_matrix({predicted!r}, {actual!r}, {labels!r})"
    got = run(impl, "confusion_matrix", list(predicted), list(actual), list(labels))
    expected = course_confusion(predicted, actual, labels)
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the matrix?", pytrace=False)
    if not isinstance(got, dict) or any(not isinstance(row, dict) for row in got.values()):
        pytest.fail(
            f"{call} returned {got!r}: return a dict {{true label: {{predicted label: count}}}}",
            pytrace=False,
        )
    if got == expected and list(got) == list(labels):
        if all(list(row) == list(labels) for row in got.values()):
            return
    if set(got) != set(labels) or any(set(row) != set(labels) for row in got.values()):
        why = "Every label of labels needs a row and a column, with zeros where nothing fell."
    elif got == {p: {a: expected[a][p] for a in labels} for p in labels}:
        why = "Rows and columns are swapped: matrix[true label][predicted label]."
    elif got == expected:
        why = "Keep the rows and the columns in the order of labels."
    else:
        why = "For each robot add 1 to matrix[true label][predicted label]."
    pytest.fail(f"{call} returned {got!r}, expected {expected!r}. {why}", pytrace=False)


def test_confusion_matrix_examples(impl):
    labels = ["wait", "replace_battery", "repair_charger", "reduce_load"]
    check_confusion(impl, PREDICTED, ACTUAL, labels)
    check_confusion(impl, PREDICTED, ACTUAL, list(reversed(labels)))
    check_confusion(impl, ["a", "a"], ["b", "b"], ["a", "b", "c"])
    matrix = run(impl, "confusion_matrix", list(PREDICTED), list(ACTUAL), labels)
    diagonal = sum(matrix[label][label] for label in labels)
    right = sum(p == a for p, a in zip(PREDICTED, ACTUAL))
    if diagonal != right:
        pytest.fail(
            f"the diagonal of the confusion matrix sums to {diagonal}, but {right} answers are "
            "right: the diagonal counts the robots whose prediction equals the true label",
            pytrace=False,
        )


def test_confusion_matrix_rejects_unknown_labels(impl):
    raises_value_error(impl, "confusion_matrix", ["x"], ["a"], ["a", "b"],
                       why="a predicted label is not in labels")  # fmt: skip
    raises_value_error(impl, "confusion_matrix", ["a"], ["x"], ["a", "b"],
                       why="a true label is not in labels")  # fmt: skip


# --- Part B: k_fold_splits ---------------------------------------------------------------


def check_splits(impl, n, folds):
    call = f"k_fold_splits({n}, {folds})"
    got = run(impl, "k_fold_splits", n, folds)
    if not isinstance(got, list | tuple) or any(
        not isinstance(s, list | tuple) or len(s) != 2 for s in got
    ):
        pytest.fail(
            f"{call} returned {got!r}: return a list of pairs (training indices, validation "
            "indices)",
            pytrace=False,
        )
    if len(got) != folds:
        pytest.fail(f"{call} returned {len(got)} splits, expected {folds}", pytrace=False)
    validated = []
    for training, validation in got:
        training, validation = list(training), list(validation)
        if training != sorted(training) or validation != sorted(validation):
            pytest.fail(f"{call}: keep each list of indices in increasing order", pytrace=False)
        if sorted(training + validation) != list(range(n)):
            pytest.fail(
                f"{call} gave a split with training {training} and validation {validation}: "
                f"together they must be every index from 0 to {n - 1} exactly once",
                pytrace=False,
            )
        validated += validation
    if sorted(validated) != list(range(n)):
        missing = sorted(set(range(n)) - set(validated))
        twice = sorted({i for i in validated if validated.count(i) > 1})
        why = (
            f"the indices {missing} are never validated: the last fold takes the rest"
            if missing
            else f"the indices {twice} are validated more than once: the folds must not overlap"
        )
        pytest.fail(f"{call}: {why}", pytrace=False)
    sizes = [len(v) for _, v in got]
    if max(sizes) - min(sizes) > 1:
        pytest.fail(
            f"{call} gave validation folds of sizes {sizes}: they may differ by at most 1",
            pytrace=False,
        )


def test_k_fold_splits_cover_everything(impl):
    for n in (10, 11, 12, 23):
        for folds in (2, 3, 4, 5):
            check_splits(impl, n, folds)


def test_k_fold_splits_rejects_bad_folds(impl):
    raises_value_error(impl, "k_fold_splits", 5, 1, why="one fold leaves nothing to validate on")
    raises_value_error(impl, "k_fold_splits", 5, 6, why="more folds than robots")


# --- Part B: cross_validate and choose_k -------------------------------------------------


def accuracy_first(impl, user):
    """Point at accuracy when it is wrong, instead of blaming the function that uses it."""
    got = run(impl, "accuracy", list(PREDICTED), list(ACTUAL))
    if not isinstance(got, int | float) or abs(got - course_accuracy(PREDICTED, ACTUAL)) > 1e-9:
        pytest.fail(
            f"{user} needs your accuracy, and accuracy is wrong. Fix it first "
            "(test_accuracy_examples).",
            pytrace=False,
        )


def check_cross_validate(impl, examples, splits, k, what):
    call = f"cross_validate(…, k={k}) ({what})"
    got = share(run(impl, "cross_validate", copy.deepcopy(examples), splits, k, knn_classify),
                call)  # fmt: skip
    expected = course_cross_validate(examples, splits, k, knn_classify)
    if abs(got - expected) > TOLERANCE:
        pytest.fail(
            f"{call} returned {got!r}, expected {expected!r}. For each split, classify every "
            "validation robot with knn trained on the training robots only, take the "
            "accuracy of that fold, and return the mean over the folds.",
            pytrace=False,
        )


def test_cross_validate_examples(impl):
    accuracy_first(impl, "cross_validate")
    robots = log_robots(60)
    for folds in (3, 4):
        splits = course_splits(60, folds)
        for k in (1, 5):
            check_cross_validate(impl, robots, splits, k, f"60 robots, {folds} equal folds")


def test_cross_validate_trains_only_on_the_training_part(impl):
    accuracy_first(impl, "cross_validate")
    examples = [((float(i),), "a" if i % 3 else "b") for i in range(12)]
    splits = course_splits(12, 3)
    calls = []

    def spy(training, features, k):
        calls.append((list(training), tuple(features), k))
        return "a"

    run(impl, "cross_validate", copy.deepcopy(examples), splits, 5, spy)
    if len(calls) != 12:
        pytest.fail(
            f"cross_validate called knn {len(calls)} times for 12 robots in 3 folds: call it "
            "once for every validation robot of every split",
            pytrace=False,
        )
    for training, features, k in calls:
        if any(tuple(f) == features for f, _ in training):
            pytest.fail(
                f"cross_validate asked knn about the robot {features} with that robot in the "
                "training list: the training part of a split must not contain its validation "
                "robots, or 1-NN will find each robot itself",
                pytrace=False,
            )
        if len(training) != 8 or [f for f, _ in training] != sorted(f for f, _ in training):
            pytest.fail(
                "cross_validate passed knn a training list that is not the split's training "
                "robots in the order of examples",
                pytrace=False,
            )
        if k != 5:
            pytest.fail(f"cross_validate passed knn k = {k}, not the k it was given", pytrace=False)


def test_choose_k_examples(impl):
    accuracy_first(impl, "choose_k")
    robots = log_robots(60)
    splits = course_splits(60, 3)
    for k in (1, 3):
        check_cross_validate(impl, robots, splits, k, "checked before choose_k")
    for ks in ([1, 3, 5, 9], [9, 5, 3, 1], [1, 15]):
        got = run(impl, "choose_k", copy.deepcopy(robots), splits, list(ks), knn_classify)
        expected = course_choose_k(robots, splits, ks, knn_classify)
        if got != expected:
            scores = {k: round(course_cross_validate(robots, splits, k, knn_classify), 4)
                      for k in ks}  # fmt: skip
            pytest.fail(
                f"choose_k(…, {ks}) returned {got!r}, expected {expected!r}. The mean "
                f"validation accuracies are {scores}: take the k with the highest one.",
                pytrace=False,
            )


def test_choose_k_breaks_ties_by_order(impl):
    accuracy_first(impl, "choose_k")
    examples = [((float(i),), "a") for i in range(6)]
    splits = course_splits(6, 2)

    def always_right(training, features, k):
        return "a"

    for ks in ([7, 3, 5], [3, 5, 7]):
        got = run(impl, "choose_k", copy.deepcopy(examples), splits, list(ks), always_right)
        if got != ks[0]:
            pytest.fail(
                f"choose_k(…, {ks}) returned {got!r} although every k scores the same: on a "
                f"tie take the first k in ks ({ks[0]})",
                pytrace=False,
            )


def test_inputs_unchanged(impl):
    predicted, actual = list(PREDICTED), list(ACTUAL)
    labels = ["wait", "replace_battery", "repair_charger", "reduce_load"]
    run(impl, "accuracy", predicted, actual)
    run(impl, "confusion_matrix", predicted, actual, labels)
    robots = log_robots(30)
    kept = copy.deepcopy(robots)
    splits = course_splits(30, 3)
    splits_kept = copy.deepcopy(splits)
    ks = [5, 1, 3]
    run(impl, "cross_validate", robots, splits, 1, knn_classify)
    run(impl, "choose_k", robots, splits, ks, knn_classify)
    if (predicted, actual) != (PREDICTED, ACTUAL) or labels[0] != "wait":
        pytest.fail("accuracy or confusion_matrix changed its arguments", pytrace=False)
    if robots != kept or splits != splits_kept or ks != [5, 1, 3]:
        pytest.fail(
            "cross_validate or choose_k changed the examples, the splits or ks it was given",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
