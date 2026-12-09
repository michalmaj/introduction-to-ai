"""Self-check for lesson 7.5: decision trees.

Run from the repository root:

    uv run pytest modules/07_machine_learning/05_decision_trees

Part A answers are compared with the course's numbers within ±0.002 and the feature
name exactly. Part B is compared with the course's reference on hand-made robots and on
robots of the service log, and checked for properties every correct implementation has:
entropy is in bits, a gain weighs both sides, thresholds lie halfway between values, a
value exactly at a threshold goes left, ties go to the earlier feature and the smaller
threshold, a leaf's tie to the label seen first, and inputs are not changed. Robots of
the log are used only where the best split wins by a clear margin, so that rounding
cannot change the choice.
"""

import copy
import math

import pytest

from introai.learning.examples import split_exercise, split_worked
from introai.learning.reference import best_split as course_best_split
from introai.learning.reference import build_tree as course_build_tree
from introai.learning.reference import entropy as course_entropy
from introai.learning.reference import information_gain as course_gain
from introai.learning.reference import thresholds
from introai.learning.robots import measurements_train
from introai.learning.tree import Leaf, Split
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 3_000_000  # lines executed in task.py during one call
TOLERANCE = 1e-9

LINE = [((1.0,), "a"), ((2.0,), "a"), ((3.0,), "b"), ((4.0,), "b")]
XOR = [((0.0, 0.0), "no"), ((0.0, 1.0), "yes"), ((1.0, 0.0), "yes"), ((1.0, 1.0), "no")]


def run(impl, name, *args):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except ZeroDivisionError:
        failure = (
            f"{name} divided by zero: one side of a split can be empty, and an empty list "
            "has entropy 0."
        )
    except ValueError as error:
        failure = (
            f"{name} raised ValueError ({error}) on an ordinary case. math.log2(0) fails: a "
            "label that does not occur contributes nothing."
        )
    except (IndexError, KeyError, TypeError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}). An example is a pair (features, "
            "label); a tree is a Leaf(label) or a Split(feature, threshold, left, right)."
        )
    except RecursionError:
        failure = f"{name} recursed too deeply. Does build_tree pass max_depth − 1 down?"
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). Is "
            "there a loop that never ends?"
        )
    pytest.fail(failure, pytrace=False)


def number(got, call):
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the result?", pytrace=False)
    if isinstance(got, bool) or not isinstance(got, int | float):
        pytest.fail(f"{call} returned {got!r}: expected a number", pytrace=False)
    return got


def clear_margin(examples):
    """True when the best gain beats every other candidate by more than 1e-6."""
    gains = sorted(
        (course_gain(examples, f, t) for f in range(len(examples[0][0]))
         for t in thresholds(examples, f)),
        reverse=True,
    )  # fmt: skip
    return len(gains) < 2 or gains[0] - gains[1] > 1e-6


def clear_margins(examples, max_depth):
    """True when every split of the course's tree (to max_depth) wins by a clear margin."""
    split = course_best_split(examples) if max_depth > 0 else None
    if split is None or len({label for _, label in examples}) == 1:
        return True
    feature, threshold, _ = split
    left = [e for e in examples if e[0][feature] <= threshold]
    right = [e for e in examples if e[0][feature] > threshold]
    return (
        clear_margin(examples)
        and clear_margins(left, max_depth - 1)
        and clear_margins(right, max_depth - 1)
    )


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    ex = split_exercise()
    examples = list(ex.examples)
    gains = [course_gain(examples, f, t) for f, t in ex.candidates]
    numbers = {
        "ENTROPY_ROOT": course_entropy([label for _, label in examples]),
        "GAIN_TEMP": gains[0],
        "GAIN_VOLTAGE": gains[1],
    }
    wrong = 0
    for name, expected in numbers.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int | float):
            pytest.fail(f"Part A: {name} is a number such as 0.125", pytrace=False)
        wrong += abs(value - expected) > 0.002
    feature = impl.BEST_FEATURE
    if feature is None:
        pytest.fail("Part A: fill in BEST_FEATURE", pytrace=False)
    if not isinstance(feature, str) or feature not in ex.feature_names:
        pytest.fail(f"Part A: BEST_FEATURE is one of {list(ex.feature_names)}", pytrace=False)
    wrong += feature != ex.feature_names[ex.candidates[gains.index(max(gains))][0]]
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 4 answers are not right yet. Entropy uses log base 2; "
            "a gain is the node's entropy minus the weighted mean of both sides' entropies, "
            "each weighted by its share of the robots.",
            pytrace=False,
        )


# --- Part B: entropy ------------------------------------------------------------------------


def check_entropy(impl, labels, what):
    call = f"entropy({labels!r})" if len(labels) < 9 else f"entropy(…) ({what})"
    got = number(run(impl, "entropy", list(labels)), call)
    expected = course_entropy(labels)
    if abs(got - expected) <= TOLERANCE:
        return
    if expected and abs(got - expected * math.log(2)) <= TOLERANCE:
        why = "This is in nats (math.log): entropy here is in bits, use math.log2."
    elif expected and abs(got + expected) <= TOLERANCE:
        why = "The sign is wrong: H = −Σ p · log₂ p, which is never negative."
    else:
        why = "H = −Σ p · log₂ p over the labels, where p is each label's share."
    pytest.fail(f"{call} returned {got!r}, expected {expected!r}. {why}", pytrace=False)


def test_entropy_examples(impl):
    check_entropy(impl, ["a", "a", "a"], "one label")
    check_entropy(impl, ["a", "b"], "two halves")
    check_entropy(impl, ["a", "b", "c", "d"], "four quarters")
    check_entropy(impl, ["a", "a", "b", "c"], "a half and two quarters")
    check_entropy(impl, [], "no labels")
    check_entropy(impl, [label for _, label in measurements_train()], "the 2000 robots of the log")


# --- Part B: information_gain ---------------------------------------------------------------


def entropy_first(impl, user):
    for labels in (["a", "b"], ["a", "a", "b", "c"], []):
        got = run(impl, "entropy", list(labels))
        if (
            isinstance(got, bool)
            or not isinstance(got, int | float)
            or abs(got - course_entropy(labels)) > TOLERANCE
        ):
            pytest.fail(
                f"{user} needs your entropy, and entropy is wrong. Fix it first "
                "(test_entropy_examples).",
                pytrace=False,
            )


def check_gain(impl, examples, feature, threshold, what):
    call = f"information_gain(…, {feature}, {threshold}) ({what})"
    got = number(run(impl, "information_gain", copy.deepcopy(examples), feature, threshold),
                 call)  # fmt: skip
    expected = course_gain(examples, feature, threshold)
    if abs(got - expected) <= TOLERANCE:
        return
    left = [label for f, label in examples if f[feature] <= threshold]
    right = [label for f, label in examples if f[feature] > threshold]
    whole = course_entropy([label for _, label in examples])
    plain = whole - (course_entropy(left) + course_entropy(right)) / 2
    strict = [label for f, label in examples if f[feature] < threshold]
    if abs(got - plain) <= TOLERANCE:
        why = "Weigh each side by its share of the robots: |L| / n · H(L) + |R| / n · H(R)."
    elif len(strict) != len(left):
        why = "A robot exactly at the threshold goes left: compare with <=."
    else:
        why = (
            "gain = H(all) − (|L| / n · H(L) + |R| / n · H(R)), L: features[feature] <= threshold."
        )
    pytest.fail(f"{call} returned {got!r}, expected {expected!r}. {why}", pytrace=False)


def test_information_gain_examples(impl):
    entropy_first(impl, "information_gain")
    check_gain(impl, LINE, 0, 2.5, "a clean split")
    check_gain(impl, LINE, 0, 1.0, "a robot exactly at the threshold goes left")
    check_gain(impl, LINE, 0, 10.0, "everything on one side")
    worked = list(split_worked().examples)
    for feature, threshold in split_worked().candidates:
        check_gain(impl, worked, feature, threshold, "the worked example")
    check_gain(impl, worked, 1, 63.0, "a split with uneven sides")


# --- Part B: best_split ---------------------------------------------------------------------


def gain_first(impl, user):
    entropy_first(impl, user)
    for feature, threshold in ((0, 2.5), (0, 1.5)):
        got = run(impl, "information_gain", list(LINE), feature, threshold)
        if (
            not isinstance(got, int | float)
            or abs(got - course_gain(LINE, feature, threshold)) > TOLERANCE
        ):
            pytest.fail(
                f"{user} needs your information_gain, and it is wrong. Fix it first "
                "(test_information_gain_examples).",
                pytrace=False,
            )


def check_best_split(impl, examples, what):
    call = f"best_split(…) ({what})"
    got = run(impl, "best_split", copy.deepcopy(examples))
    expected = course_best_split(examples)
    if expected is None:
        if got is not None:
            pytest.fail(f"{call} returned {got!r}: no split has a gain above 0, return None",
                        pytrace=False)  # fmt: skip
        return
    if not isinstance(got, tuple | list) or len(got) != 3:
        pytest.fail(f"{call} returned {got!r}: return (feature, threshold, gain)", pytrace=False)
    feature, threshold, gain = got
    if (feature, threshold) == expected[:2] and abs(gain - expected[2]) <= TOLERANCE:
        return
    values = sorted({f[expected[0]] for f, _ in examples})
    if feature == expected[0] and threshold in values:
        why = "Thresholds lie halfway between two consecutive distinct values, not at a value."
    elif abs(gain - expected[2]) <= TOLERANCE:
        why = (
            "The gain is right but another split has it too: try features in order and "
            "thresholds from the smallest, and replace the best only for a larger gain."
        )
    else:
        why = "Try every feature and every midpoint, and keep the split with the largest gain."
    pytest.fail(f"{call} returned {got!r}, expected {expected!r}. {why}", pytrace=False)


def test_best_split_examples(impl):
    gain_first(impl, "best_split")
    check_best_split(impl, LINE, "four robots on a line")
    check_best_split(impl, list(split_worked().examples), "the worked example")
    rows = measurements_train()
    for start, n in ((0, 50), (100, 50), (0, 80), (200, 120)):
        subset = rows[start : start + n]
        assert clear_margin(subset), "course data problem: no clear best split"
        check_best_split(impl, subset, f"robots {start}–{start + n - 1} of the log")


def test_best_split_breaks_ties_by_order(impl):
    gain_first(impl, "best_split")
    twins = [((v, v), label) for (v,), label in LINE]
    check_best_split(impl, twins, "two identical features: the first one wins")
    mirrored = [((1.0,), "a"), ((2.0,), "b"), ((3.0,), "a")]
    check_best_split(impl, mirrored, "equal gains at 1.5 and 2.5: the smaller threshold")
    swapped = [((v, -v), label) for (v,), label in LINE]
    check_best_split(impl, swapped, "the same partition by two features: the first one wins")


def test_best_split_returns_none_without_gain(impl):
    gain_first(impl, "best_split")
    check_best_split(impl, [((1.0, 2.0), "a"), ((3.0, 4.0), "a")], "one label")
    check_best_split(impl, [((1.0, 2.0), "a"), ((1.0, 2.0), "b")], "identical robots")
    check_best_split(impl, XOR, "XOR: two labels, but every split has a gain of 0")


# --- Part B: build_tree ---------------------------------------------------------------------


def best_split_first(impl):
    gain_first(impl, "build_tree")
    for examples in (LINE, list(split_worked().examples)):
        got = run(impl, "best_split", copy.deepcopy(examples))
        expected = course_best_split(examples)
        if not isinstance(got, tuple | list) or len(got) != 3 or tuple(got[:2]) != expected[:2]:
            pytest.fail(
                "build_tree needs your best_split, and it is wrong. Fix it first "
                "(test_best_split_examples).",
                pytrace=False,
            )


def shape(tree):
    if isinstance(tree, Leaf):
        return tree.label
    if isinstance(tree, Split):
        return (tree.feature, tree.threshold, shape(tree.left), shape(tree.right))
    return f"<{type(tree).__name__}>"


def check_tree(impl, examples, max_depth, what):
    call = f"build_tree(…, {max_depth}) ({what})"
    got = run(impl, "build_tree", copy.deepcopy(examples), max_depth)
    expected = course_build_tree(examples, max_depth)
    if got == expected:
        return
    if not isinstance(got, Leaf | Split):
        pytest.fail(f"{call} returned {got!r}: return a Leaf or a Split from introai.learning.tree",
                    pytrace=False)  # fmt: skip
    pytest.fail(
        f"{call} returned {shape(got)}, expected {shape(expected)} (a split is written as "
        "(feature, threshold, left, right)). Stop at max_depth 0, at a single label or when "
        "best_split finds nothing; a leaf takes the most common label, on a tie the one "
        "seen first.",
        pytrace=False,
    )


def test_build_tree_examples(impl):
    best_split_first(impl)
    check_tree(impl, LINE, 0, "depth 0 is a leaf")
    check_tree(impl, LINE, 1, "four robots on a line")
    worked = list(split_worked().examples)
    for depth in (1, 2, 3):
        check_tree(impl, worked, depth, "the worked example")
    rows = measurements_train()
    for start in (0, 100):
        subset = rows[start : start + 50]
        assert clear_margins(subset, 3), "course data problem: a split without a clear margin"
        for depth in (1, 2, 3):
            check_tree(impl, subset, depth, f"robots {start}–{start + 49} of the log")
    check_tree(impl, [((1.0,), "b"), ((1.0,), "a")], 2, "a 1 : 1 leaf: the label seen first")
    check_tree(impl, [((1.0,), "a"), ((1.0,), "b")], 2, "a 1 : 1 leaf, the other order")
    check_tree(impl, [((1.0,), "x"), ((1.0,), "y"), ((1.0,), "y"), ((1.0,), "x")], 2,
               "a 2 : 2 leaf")  # fmt: skip
    check_tree(impl, XOR, 2, "XOR: no split has a gain, so a single leaf")


def test_build_tree_needs_examples(impl):
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = impl.build_tree([], 2)
        failure = f"build_tree([], 2) returned {got!r}: with no examples, raise a ValueError"
    except ValueError:
        return
    except NotImplementedError as error:
        failure = str(error)
    except (IndexError, ZeroDivisionError, TypeError) as error:
        failure = (
            f"build_tree([], 2) raised {type(error).__name__}: check for an empty list first "
            "and raise a ValueError"
        )
    except StepBudgetExceeded:
        failure = "build_tree ran for too long"
    pytest.fail(failure, pytrace=False)


def test_inputs_unchanged(impl):
    examples = copy.deepcopy(LINE)
    labels = ["a", "b", "a"]
    run(impl, "entropy", labels)
    run(impl, "information_gain", examples, 0, 2.5)
    run(impl, "best_split", examples)
    run(impl, "build_tree", examples, 2)
    if examples != LINE or labels != ["a", "b", "a"]:
        pytest.fail("a function changed the examples or the labels it was given", pytrace=False)


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
