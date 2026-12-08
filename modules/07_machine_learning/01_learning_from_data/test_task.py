"""Self-check for lesson 7.1: learning from data and kNN.

Run from the repository root:

    uv run pytest modules/07_machine_learning/01_learning_from_data

Part A answers are compared with the course's numbers: robot numbers and labels exactly,
the distance within ±0.002. Part B is compared with the course's reference on small
hand-made robots and on robots of the service log, and checked for properties every
correct implementation has: a distance is symmetric and 0 for the same point, a constant
feature does not divide by zero, the nearest examples come closest first with ties in
the order of the examples, a tie in votes goes to the closest neighbour, and inputs are
not changed.
"""

import copy
import math

import pytest

from introai.learning.examples import knn_exercise
from introai.learning.reference import distance as course_distance
from introai.learning.reference import feature_stats as course_stats
from introai.learning.reference import knn_classify as course_knn
from introai.learning.reference import nearest as course_nearest
from introai.learning.reference import standardize as course_standardize
from introai.learning.robots import measurements_test, measurements_train
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 200_000  # lines executed in task.py during one call
TOLERANCE = 1e-9

ROBOTS = [
    ((44.0, 1.49), "wait"),
    ((61.5, 1.31), "reduce_load"),
    ((57.0, 1.52), "wait"),
    ((55.0, 1.28), "reduce_load"),
    ((60.0, 1.55), "wait"),
    ((47.0, 1.33), "wait"),
]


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
            f"{name} divided by zero. A feature with deviation 0 has the same value for "
            "every robot: standardize gives it 0.0 instead of dividing."
        )
    except (IndexError, KeyError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}). An example is a pair "
            "(features, label), and features is a tuple of numbers."
        )
    except TypeError as error:
        failure = (
            f"{name} raised TypeError ({error}). Features are tuples of numbers; an example "
            "is a pair (features, label)."
        )
    except ValueError as error:
        failure = f"{name} raised ValueError ({error}) on an ordinary case."
    except RecursionError:
        failure = f"{name} recursed too deeply. A loop is all it needs."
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


def numbers(got, call, width):
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the result?", pytrace=False)
    if not isinstance(got, list | tuple) or len(got) != width:
        pytest.fail(f"{call} returned {got!r}: expected {width} numbers", pytrace=False)
    for value in got:
        number(value, call)
    return list(got)


def close(a, b):
    return len(a) == len(b) and all(abs(x - y) <= TOLERANCE for x, y in zip(a, b))


def rows(examples):
    return [(tuple(f), label) for f, label in examples]


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    ex = knn_exercise()
    robots = list(ex.robots)
    scaled = [(course_standardize(f, ex.means, ex.deviations), label) for f, label in robots]
    query = course_standardize(ex.query, ex.means, ex.deviations)

    def robot_number(example, among):
        return among.index(example) + 1

    robot_numbers = {
        "NEAREST_RAW": robot_number(course_nearest(robots, ex.query, 1)[0], robots),
        "NEAREST_SCALED": robot_number(course_nearest(scaled, query, 1)[0], scaled),
    }
    distances = {"SCALED_DISTANCE_TO_3": course_distance(scaled[2][0], query)}
    labels = {
        "LABEL_1NN": course_knn(scaled, query, 1),
        "LABEL_3NN": course_knn(scaled, query, 3),
    }
    names = {label for _, label in robots}
    wrong = 0
    for name, expected in robot_numbers.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 6:
            pytest.fail(f"Part A: {name} is a robot number from 1 to 6", pytrace=False)
        wrong += value != expected
    for name, expected in distances.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int | float) or value < 0:
            pytest.fail(f"Part A: {name} is a distance such as 1.234", pytrace=False)
        wrong += abs(value - expected) > 0.002
    for name, expected in labels.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if not isinstance(value, str) or value not in names:
            pytest.fail(f"Part A: {name} is one of the labels {sorted(names)}", pytrace=False)
        wrong += value != expected
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 5 answers are not right yet. Standardize both "
            "measurements with the given means and deviations, the new robot's too; compute "
            "the distances in measurement units and after standardizing; 3-NN takes the most "
            "common label among the three nearest robots.",
            pytrace=False,
        )


# --- Part B: distance --------------------------------------------------------------------


def check_distance(impl, a, b):
    call = f"distance({a!r}, {b!r})"
    got = number(run(impl, "distance", a, b), call)
    expected = course_distance(a, b)
    if abs(got - expected) <= TOLERANCE:
        return
    squares = sum((x - y) ** 2 for x, y in zip(a, b))
    if abs(got - squares) <= TOLERANCE:
        why = "This is the sum of squares: take its square root."
    elif abs(got - sum(abs(x - y) for x, y in zip(a, b))) <= TOLERANCE:
        why = "This is the sum of absolute differences: the Euclidean distance squares them."
    else:
        why = "The Euclidean distance is the square root of the sum of squared differences."
    pytest.fail(f"{call} returned {got!r}, expected {expected!r}. {why}", pytrace=False)


def test_distance_examples(impl):
    check_distance(impl, (0, 0), (3, 4))
    check_distance(impl, (1.0, 2.0, 3.0, 4.0), (2.0, 0.0, 3.0, 6.0))
    check_distance(impl, (25.1, 60.0, 1.5, 45.0), (24.0, 98.0, 1.3, 61.0))
    same = number(run(impl, "distance", (1.5, 2.5), (1.5, 2.5)), "distance(p, p)")
    if same != 0:
        pytest.fail(f"distance of a point to itself returned {same!r}, expected 0", pytrace=False)
    there = run(impl, "distance", (1.0, 5.0), (4.0, 1.0))
    back = run(impl, "distance", (4.0, 1.0), (1.0, 5.0))
    if there != back:
        pytest.fail(
            f"distance(a, b) = {there!r} but distance(b, a) = {back!r}: it must be symmetric",
            pytrace=False,
        )


# --- Part B: feature_stats and standardize -----------------------------------------------

STATS_ROBOTS = [((1.0, 10.0, 5.0), "a"), ((3.0, 30.0, 5.0), "b"), ((5.0, 20.0, 5.0), "c")]


def stats_pair(got):
    if not isinstance(got, tuple | list) or len(got) != 2:
        pytest.fail(
            f"feature_stats returned {got!r}: return the pair (means, deviations)", pytrace=False
        )
    return got


def test_feature_stats_examples(impl):
    got = stats_pair(run(impl, "feature_stats", copy.deepcopy(STATS_ROBOTS)))
    means = numbers(got[0], "feature_stats(…) means", 3)
    deviations = numbers(got[1], "feature_stats(…) deviations", 3)
    if not close(means, [3.0, 20.0, 5.0]):
        pytest.fail(
            f"feature_stats returned the means {means}, expected [3.0, 20.0, 5.0]: the mean of "
            "each feature over the examples",
            pytrace=False,
        )
    by_n = [math.sqrt(8 / 3), math.sqrt(200 / 3), 0.0]
    by_n_1 = [2.0, 10.0, 0.0]
    if close(deviations, by_n) or close(deviations, by_n_1):
        return
    if close(deviations, [8 / 3, 200 / 3, 0.0]) or close(deviations, [4.0, 100.0, 0.0]):
        why = "These are variances: take the square root."
    else:
        why = "The deviation is the square root of the mean squared difference from the mean."
    pytest.fail(
        f"feature_stats returned the deviations {deviations}, expected "
        f"{[round(v, 4) for v in by_n]} (dividing by n) or {by_n_1} (dividing by n − 1). {why}",
        pytrace=False,
    )


def test_feature_stats_on_the_log(impl):
    train = rows(measurements_train()[:200])
    got = stats_pair(run(impl, "feature_stats", train))
    expected_means, expected = course_stats(train)
    means = numbers(got[0], "feature_stats(…) means", 4)
    deviations = numbers(got[1], "feature_stats(…) deviations", 4)
    sample = [d * math.sqrt(200 / 199) for d in expected]
    if not close(means, expected_means) or not (
        close(deviations, expected) or close(deviations, sample)
    ):
        pytest.fail(
            "feature_stats on 200 robots of the log differs from the reference: check the "
            "means and deviations of each of the four measurements",
            pytrace=False,
        )


def test_feature_stats_needs_two_examples(impl):
    for examples in ([], [((1.0, 2.0), "a")]):
        failure = None
        try:
            with step_budget(impl.__file__, STEP_BUDGET):
                got = impl.feature_stats(examples)
            failure = (
                f"feature_stats({examples!r}) returned {got!r}: with fewer than 2 examples, "
                "raise a ValueError"
            )
        except ValueError:
            continue
        except NotImplementedError as error:
            failure = str(error)
        except (IndexError, ZeroDivisionError) as error:
            failure = (
                f"feature_stats({examples!r}) raised {type(error).__name__}: check the number "
                "of examples first and raise a ValueError"
            )
        except StepBudgetExceeded:
            failure = "feature_stats ran for too long"
        pytest.fail(failure, pytrace=False)


def check_standardize(impl, features, means, deviations):
    call = f"standardize({features!r}, {means!r}, {deviations!r})"
    got = numbers(run(impl, "standardize", features, means, deviations), call, len(features))
    expected = list(course_standardize(features, means, deviations))
    if close(got, expected):
        return
    if close(got, [0.0 if s == 0 else x / s for x, s in zip(features, deviations)]):
        why = "Subtract the mean before dividing by the deviation."
    elif close(got, [x - m for x, m in zip(features, means)]):
        why = "Divide by the deviation after subtracting the mean."
    else:
        why = "Each value becomes (x − mean) / deviation, and 0.0 where the deviation is 0."
    pytest.fail(f"{call} returned {got}, expected {expected}. {why}", pytrace=False)


def test_standardize_examples(impl):
    check_standardize(impl, (3.0, 25.0, 7.0), [2.0, 20.0, 5.0], [1.0, 10.0, 0.0])
    check_standardize(impl, (58.0, 1.30), (47.0, 1.47), (8.0, 0.12))
    check_standardize(impl, [24.3, 66.0], [25.0, 61.0], [0.5, 10.0])
    check_standardize(impl, (2.0,), [2.0], [4.0])


# --- Part B: nearest ---------------------------------------------------------------------


def distance_first(impl, user):
    """Point at distance when it is wrong, instead of blaming the function that uses it."""
    for a, b in [((0, 0), (3, 4)), ((1.0, 2.0, 3.0), (2.0, 0.0, 3.0))]:
        got = run(impl, "distance", a, b)
        if not isinstance(got, int | float) or abs(got - course_distance(a, b)) > TOLERANCE:
            pytest.fail(
                f"{user} is checked with your distance, and distance is wrong. Fix it first "
                "(test_distance_examples).",
                pytrace=False,
            )


def check_nearest(impl, examples, query, k, what):
    call = f"nearest(…, {query!r}, {k}) ({what})"
    got = run(impl, "nearest", copy.deepcopy(examples), query, k)
    expected = course_nearest(examples, query, k)
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the list?", pytrace=False)
    if not isinstance(got, list | tuple) or any(
        not isinstance(e, tuple | list) or len(e) != 2 for e in got
    ):
        pytest.fail(
            f"{call} returned {got!r}: return a list of examples, the pairs (features, label)",
            pytrace=False,
        )
    got = rows(got)
    if got == expected:
        return
    if len(got) != k:
        why = f"Return exactly k = {k} examples."
    elif got == course_nearest(examples, query, len(examples))[::-1][:k]:
        why = "These are the farthest examples: sort by distance from the smallest."
    elif sorted(got, key=lambda e: course_distance(e[0], query)) == expected:
        why = "These are the right examples in the wrong order: closest first."
    else:
        why = "Sort the examples by their distance to the query and take the first k."
    pytest.fail(f"{call} returned {got}, expected {expected}. {why}", pytrace=False)


def test_nearest_examples(impl):
    distance_first(impl, "nearest")
    for k in (1, 3, 6):
        check_nearest(impl, ROBOTS, (58.0, 1.30), k, "six robots")
    check_nearest(impl, ROBOTS, (45.0, 1.40), 2, "six robots, another query")
    line = [((float(x),), str(x)) for x in (5, 1, 9, 3, 7)]
    check_nearest(impl, line, (4.0,), 4, "one feature")


def test_nearest_breaks_ties_by_order(impl):
    distance_first(impl, "nearest")
    twins = [((1.0, 0.0), "first"), ((3.0, 0.0), "far"), ((1.0, 0.0), "second")]
    for examples in (twins, [twins[2], twins[1], twins[0]]):
        got = run(impl, "nearest", copy.deepcopy(examples), (1.0, 0.0), 2)
        expected = course_nearest(examples, (1.0, 0.0), 2)
        if not isinstance(got, list | tuple) or rows(got) != expected:
            pytest.fail(
                f"nearest({examples!r}, (1.0, 0.0), 2) returned {got!r}, expected {expected!r}: "
                "two examples at the same distance keep the order they have in examples",
                pytrace=False,
            )
    sides = [((2.0,), "right"), ((0.0,), "left")]
    got = run(impl, "nearest", copy.deepcopy(sides), (1.0,), 1)
    if not isinstance(got, list | tuple) or rows(got) != [((2.0,), "right")]:
        pytest.fail(
            f"nearest({sides!r}, (1.0,), 1) returned {got!r}: both are at distance 1, so the "
            "one that comes first in examples wins",
            pytrace=False,
        )


def test_nearest_rejects_bad_k(impl):
    for k in (0, len(ROBOTS) + 1):
        failure = None
        try:
            with step_budget(impl.__file__, STEP_BUDGET):
                got = impl.nearest(copy.deepcopy(ROBOTS), (50.0, 1.4), k)
            failure = (
                f"nearest(six robots, …, k={k}) returned {got!r}: k must be between 1 and the "
                "number of examples, otherwise raise a ValueError"
            )
        except ValueError:
            continue
        except NotImplementedError as error:
            failure = str(error)
        except IndexError:
            failure = f"nearest(…, k={k}) raised IndexError: check k first and raise a ValueError"
        except StepBudgetExceeded:
            failure = "nearest ran for too long"
        pytest.fail(failure, pytrace=False)


# --- Part B: knn_classify ----------------------------------------------------------------


def nearest_first(impl):
    """Point at nearest when it is wrong, instead of blaming knn_classify."""
    distance_first(impl, "knn_classify")
    for k in (1, 3):
        got = run(impl, "nearest", copy.deepcopy(ROBOTS), (58.0, 1.30), k)
        if not isinstance(got, list | tuple) or rows(got) != course_nearest(
            ROBOTS, (58.0, 1.30), k
        ):
            pytest.fail(
                "knn_classify needs your nearest, and nearest is wrong. Fix it first "
                "(test_nearest_examples).",
                pytrace=False,
            )


def check_knn(impl, examples, query, k, what):
    got = run(impl, "knn_classify", copy.deepcopy(examples), query, k)
    expected = course_knn(examples, query, k)
    if got != expected:
        votes = [label for _, label in course_nearest(examples, query, k)]
        pytest.fail(
            f"knn_classify(…, {query!r}, {k}) ({what}) returned {got!r}, expected {expected!r}. "
            f"The labels of the {k} nearest, closest first, are {votes}: take the most common "
            "one; on a tie, the tied label whose neighbour is closest.",
            pytrace=False,
        )


def test_knn_classify_examples(impl):
    nearest_first(impl)
    check_knn(impl, ROBOTS, (58.0, 1.30), 1, "raw units")
    check_knn(impl, ROBOTS, (58.0, 1.30), 3, "raw units")
    check_knn(impl, ROBOTS, (45.0, 1.40), 5, "raw units")
    train = rows(measurements_train()[:300])
    means, deviations = course_stats(train)
    scaled = [(course_standardize(f, means, deviations), label) for f, label in train]
    picks = [r for r in measurements_test() if r[1] != "wait"][:15] + measurements_test()[:15]
    for features, _ in picks:
        query = course_standardize(features, means, deviations)
        for k in (1, 5, 15):
            check_knn(impl, scaled, query, k, "300 standardized robots of the log")


def test_knn_classify_breaks_vote_ties(impl):
    nearest_first(impl)
    line = [((0.0,), "wait"), ((1.0,), "fix"), ((2.0,), "fix"), ((3.0,), "wait")]
    for query in ((0.4,), (2.6,), (1.4,)):
        check_knn(impl, line, query, 4, "a 2 : 2 vote")
    swapped = [((0.0,), "fix"), ((1.0,), "wait"), ((2.0,), "wait"), ((3.0,), "fix")]
    for query in ((0.4,), (1.4,)):
        check_knn(impl, swapped, query, 4, "a 2 : 2 vote, labels swapped")
    # 1 : 2 : 2 — the nearest neighbour's label is not one of the tied labels
    three = [((0.0,), "a"), ((1.0,), "b"), ((2.0,), "b"), ((3.0,), "c"), ((4.0,), "c")]
    check_knn(impl, three, (0.0,), 5, "a 1 : 2 : 2 vote: only the tied labels compete")
    check_knn(impl, three, (4.0,), 5, "a 1 : 2 : 2 vote, from the other end")


def test_inputs_unchanged(impl):
    examples = copy.deepcopy(ROBOTS)
    query = [50.0, 1.40]
    run(impl, "feature_stats", examples)
    run(impl, "nearest", examples, query, 3)
    run(impl, "knn_classify", examples, query, 3)
    means, deviations = [47.0, 1.47], [8.0, 0.12]
    run(impl, "standardize", query, means, deviations)
    if examples != ROBOTS:
        pytest.fail(
            "feature_stats, nearest or knn_classify changed the examples (their order or "
            "values): sort a copy, e.g. with sorted(...)",
            pytrace=False,
        )
    if query != [50.0, 1.40] or means != [47.0, 1.47] or deviations != [8.0, 0.12]:
        pytest.fail("standardize, nearest or knn_classify changed its arguments", pytrace=False)


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
