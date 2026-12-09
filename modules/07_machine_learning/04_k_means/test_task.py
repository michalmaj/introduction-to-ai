"""Self-check for lesson 7.4: k-means clustering.

Run from the repository root:

    uv run pytest modules/07_machine_learning/04_k_means

Part A answers are compared with the course's numbers: the count and the yes/no answer
exactly, the stations and the SSE within ±0.002. Part B is compared with the course's
reference on hand-made points and on the 600 picks, and checked for properties every
correct implementation has: each point goes to its nearest station (ties to the smaller
index), a station is the mean of its points, a station without points stays put, k-means
stops on an unchanged assignment and counts its updates, the result is stable, and
inputs are not changed.
"""

import copy
import random

import pytest

from introai.learning.clustering import k_means_plus_plus
from introai.learning.examples import kmeans_exercise, kmeans_worked
from introai.learning.reference import assign as course_assign
from introai.learning.reference import k_means as course_k_means
from introai.learning.reference import kmeans_steps as course_kmeans_steps
from introai.learning.reference import sse as course_sse
from introai.learning.reference import update_centroids as course_update
from introai.learning.stations import picks
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 3_000_000  # lines executed in task.py during one call
TOLERANCE = 1e-9

STATIONS = [(0.0, 0.0), (4.0, 0.0), (0.0, 4.0)]
POINTS = [(1.0, 1.0), (3.0, 0.5), (0.5, 3.0), (4.0, 1.0), (0.0, 0.5)]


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
            f"{name} divided by zero: a station with no points has no mean. It keeps the "
            "place it had."
        )
    except (IndexError, KeyError, TypeError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}). A point is a tuple of numbers, "
            "centroids is a list of points, labels is a list of station indices (0, 1, …)."
        )
    except ValueError as error:
        failure = f"{name} raised ValueError ({error}) on an ordinary case."
    except RecursionError:
        failure = f"{name} recursed too deeply. A loop is all it needs."
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). "
            "Does k_means stop when the assignment no longer changes?"
        )
    pytest.fail(failure, pytrace=False)


def points_of(got, call, count):
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the result?", pytrace=False)
    if not isinstance(got, list | tuple) or len(got) != count:
        pytest.fail(f"{call} returned {got!r}: expected a list of {count} points", pytrace=False)
    for point in got:
        if not isinstance(point, list | tuple) or any(
            isinstance(v, bool) or not isinstance(v, int | float) for v in point
        ):
            pytest.fail(f"{call} returned {got!r}: each point is a tuple of numbers",
                        pytrace=False)  # fmt: skip
    return [tuple(p) for p in got]


def same_points(a, b):
    return len(a) == len(b) and all(
        len(p) == len(q) and all(abs(x - y) <= TOLERANCE for x, y in zip(p, q))
        for p, q in zip(a, b)
    )


def number(value):
    return f"{value:.4f}".rstrip("0").rstrip(".")


def show(points):
    return "[" + ", ".join("(" + ", ".join(number(v) for v in p) + ")" for p in points) + "]"


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    ex = kmeans_exercise()
    points, start = list(ex.points), list(ex.centroids)
    first = course_assign(points, start)
    stations = course_update(points, first, start)
    expected_points = {"FIRST_STATION": stations[0], "SECOND_STATION": stations[1]}
    wrong = 0
    count = impl.AT_FIRST_STATION
    if count is None:
        pytest.fail("Part A: fill in AT_FIRST_STATION", pytrace=False)
    if isinstance(count, bool) or not isinstance(count, int):
        pytest.fail("Part A: AT_FIRST_STATION is a whole number", pytrace=False)
    wrong += count != first.count(0)
    for name, expected in expected_points.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if (
            not isinstance(value, tuple | list)
            or len(value) != 2
            or any(isinstance(v, bool) or not isinstance(v, int | float) for v in value)
        ):
            pytest.fail(f"Part A: {name} is a tuple of two numbers (row, col)", pytrace=False)
        wrong += any(abs(v - e) > 0.002 for v, e in zip(value, expected))
    value = impl.SSE_AFTER
    if value is None:
        pytest.fail("Part A: fill in SSE_AFTER", pytrace=False)
    if isinstance(value, bool) or not isinstance(value, int | float):
        pytest.fail("Part A: SSE_AFTER is a number such as 12.5", pytrace=False)
    wrong += abs(value - course_sse(points, stations, first)) > 0.002
    changes = impl.ASSIGNMENT_CHANGES
    if changes is None:
        pytest.fail("Part A: fill in ASSIGNMENT_CHANGES", pytrace=False)
    if not isinstance(changes, bool):
        pytest.fail("Part A: ASSIGNMENT_CHANGES is True or False", pytrace=False)
    wrong += changes != (course_assign(points, stations) != first)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 5 answers are not right yet. Compare squared distances "
            "to both stations for every point; a new station is the mean of the rows and the "
            "mean of the columns of its points; the SSE uses the new stations.",
            pytrace=False,
        )


# --- Part B: assign -----------------------------------------------------------------------


def check_assign(impl, points, centroids, what):
    call = f"assign(…) ({what})"
    got = run(impl, "assign", copy.deepcopy(points), copy.deepcopy(centroids))
    expected = course_assign(points, centroids)
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the list?", pytrace=False)
    if not isinstance(got, list | tuple) or len(got) != len(points):
        pytest.fail(f"{call} returned {got!r}: one station index per point", pytrace=False)
    got = list(got)
    if got == expected:
        return
    if got == [i + 1 for i in expected]:
        why = "These are station numbers from 1: return indices from 0, as in centroids."
    else:
        why = (
            "Each point goes to the station with the smallest (squared) distance; on a tie, "
            "to the smaller index."
        )
    pytest.fail(f"{call} returned {got}, expected {expected}. {why}", pytrace=False)


def test_assign_examples(impl):
    check_assign(impl, POINTS, STATIONS, "three stations")
    check_assign(impl, [(2.0, 2.0)], STATIONS[1:], "one point")
    check_assign(impl, list(kmeans_worked().points), list(kmeans_worked().centroids),
                 "the worked example")  # fmt: skip
    check_assign(impl, [(2.0, 0.0), (0.0, 2.0), (2.0, 2.0)], STATIONS,
                 "points equally far from two or three stations")  # fmt: skip
    check_assign(impl, [(2.0, 2.0)], [STATIONS[2], STATIONS[1]],
                 "equally far, the stations in the other order")  # fmt: skip


# --- Part B: update_centroids --------------------------------------------------------------


def check_update(impl, points, labels, centroids, what):
    call = f"update_centroids(…) ({what})"
    got = points_of(run(impl, "update_centroids", copy.deepcopy(points), list(labels),
                        copy.deepcopy(centroids)), call, len(centroids))  # fmt: skip
    expected = course_update(points, labels, centroids)
    if same_points(got, expected):
        return
    empty = [j for j in range(len(centroids)) if j not in labels]
    with_old = [
        tuple(
            (sum(p[a] for p, label in zip(points, labels) if label == j) + c[a])
            / (labels.count(j) + 1)
            for a in range(len(c))
        )
        for j, c in enumerate(centroids)
    ]
    if empty and any(got[j] != tuple(centroids[j]) for j in empty):
        why = "A station with no points keeps the place it had."
    elif same_points(got, with_old):
        why = "Average only the points of the station; the old station is not one of them."
    else:
        why = "A station moves to the mean of its points: the mean row and the mean column."
    pytest.fail(f"{call} returned {show(got)}, expected {show(expected)}. {why}", pytrace=False)


def test_update_centroids_examples(impl):
    check_update(impl, POINTS, [0, 1, 2, 1, 0], STATIONS, "three stations")
    check_update(impl, POINTS, [2, 2, 2, 2, 2], STATIONS, "two empty stations")
    check_update(impl, [(3.0, 1.0)], [1], [(9.0, 9.0), (0.0, 0.0)], "one point")
    check_update(impl, [(1.0, 2.0, 3.0), (3.0, 2.0, 1.0)], [0, 0], [(5.0, 5.0, 5.0)],
                 "three coordinates")  # fmt: skip


# --- Part B: sse ----------------------------------------------------------------------------


def check_sse(impl, points, centroids, labels, what):
    call = f"sse(…) ({what})"
    got = run(impl, "sse", copy.deepcopy(points), copy.deepcopy(centroids), list(labels))
    if isinstance(got, bool) or not isinstance(got, int | float):
        pytest.fail(f"{call} returned {got!r}: expected a number", pytrace=False)
    expected = course_sse(points, centroids, labels)
    if abs(got - expected) <= TOLERANCE:
        return
    plain = sum(
        sum((a - b) ** 2 for a, b in zip(p, centroids[label])) ** 0.5
        for p, label in zip(points, labels)
    )
    nearest = sum(min(sum((a - b) ** 2 for a, b in zip(p, c)) for c in centroids) for p in points)
    if abs(got - plain) <= TOLERANCE:
        why = "These are plain distances: SSE adds the squared distances."
    elif abs(got - nearest) <= TOLERANCE:
        why = (
            "This measures each point to the nearest station. Use labels: a point counts "
            "with its own station, even when another one is nearer."
        )
    else:
        why = "Add the squared distance from each point to its own station."
    pytest.fail(f"{call} returned {got!r}, expected {expected!r}. {why}", pytrace=False)


def test_sse_examples(impl):
    check_sse(impl, [(0.0, 0.0), (2.0, 0.0), (4.0, 4.0)], [(1.0, 0.0), (4.0, 4.0)], [0, 0, 1],
              "hand case")  # fmt: skip
    check_sse(impl, [(0.0, 3.0), (4.0, 0.0)], [(0.0, 0.0)], [0, 0], "one station")
    check_sse(impl, [(1.0, 1.0)], [(1.0, 1.0)], [0], "a point on its station")
    check_sse(impl, [(0.0, 0.0), (3.0, 0.0)], [(0.0, 0.0), (4.0, 0.0)], [0, 0],
              "a point labelled to the farther station")  # fmt: skip
    worked = kmeans_worked()
    step = course_kmeans_steps(list(worked.points), list(worked.centroids))[0]
    check_sse(impl, list(worked.points), step.centroids, step.labels,
              "the worked example after update 1: point 8 is still with station 2")  # fmt: skip


# --- Part B: k_means ------------------------------------------------------------------------


def parts_first(impl):
    """Point at assign or update_centroids when wrong, instead of blaming k_means."""
    if run(impl, "assign", list(POINTS), list(STATIONS)) != course_assign(POINTS, STATIONS):
        pytest.fail(
            "k_means needs your assign, and assign is wrong. Fix it first (test_assign_examples).",
            pytrace=False,
        )
    labels = [0, 1, 2, 1, 0]
    got = run(impl, "update_centroids", list(POINTS), labels, list(STATIONS))
    if not isinstance(got, list | tuple) or not same_points(
        [tuple(p) for p in got], course_update(POINTS, labels, STATIONS)
    ):
        pytest.fail(
            "k_means needs your update_centroids, and it is wrong. Fix it first "
            "(test_update_centroids_examples).",
            pytrace=False,
        )


def check_k_means(impl, points, start, what, max_iterations=100):
    call = f"k_means(…) ({what})"
    got = run(impl, "k_means", copy.deepcopy(points), copy.deepcopy(start), max_iterations)
    if not isinstance(got, tuple | list) or len(got) != 3:
        pytest.fail(f"{call} returned {got!r}: return (centroids, labels, updates)", pytrace=False)
    centroids = points_of(got[0], call + " centroids", len(start))
    labels, updates = got[1], got[2]
    expected_c, expected_l, expected_u = course_k_means(points, start, max_iterations)
    if not isinstance(labels, list | tuple) or list(labels) != list(expected_l):
        if isinstance(labels, list | tuple) and list(labels) == course_assign(points, expected_c):
            why = (
                "These are the nearest stations of the final stations. When k_means stops "
                "after max_iterations updates, return the assignment that the last update "
                "used: assign, then update, and the loop ends."
            )
        elif any(j not in expected_l for j in range(len(start))):
            why = (
                "A station that gets no points keeps its place (update_centroids copies it); "
                "it must not vanish or move."
            )
        else:
            why = "Return the last assignment, the one the last update used."
        pytest.fail(f"{call}: the labels differ from the reference. {why}", pytrace=False)
    if not same_points(centroids, expected_c):
        pytest.fail(f"{call} returned the stations {show(centroids)}, expected "
                    f"{show(expected_c)}", pytrace=False)  # fmt: skip
    if updates != expected_u:
        if updates == expected_u + 1:
            why = "The last assignment, the unchanged one, is not an update: do not count it."
        elif updates == expected_u - 1:
            why = "Count every update of the stations, the first one too."
        else:
            why = "Count how many times the stations were updated."
        pytest.fail(f"{call} reported {updates!r} updates, expected {expected_u}. {why}",
                    pytrace=False)  # fmt: skip


def test_k_means_examples(impl):
    parts_first(impl)
    worked = kmeans_worked()
    check_k_means(impl, list(worked.points), list(worked.centroids), "the worked example")
    line = [(0.0, 0.0), (2.0, 0.0), (10.0, 0.0), (12.0, 0.0)]
    check_k_means(impl, line, [(1.0, 0.0), (11.0, 0.0)], "stations already at the means")
    check_k_means(impl, line, [(0.0, 0.0), (2.0, 0.0)], "two updates on a line")
    check_k_means(impl, line, [(1.0, 0.0), (11.0, 0.0), (100.0, 100.0)],
                  "a station far from all points stays where it is")  # fmt: skip
    rows = picks()
    for seed, k in ((0, 3), (1, 4)):
        start = k_means_plus_plus(rows, k, random.Random(seed))
        check_k_means(impl, rows, start, f"the 600 picks, k = {k}")


def test_k_means_respects_max_iterations(impl):
    parts_first(impl)
    line = [(0.0, 0.0), (2.0, 0.0), (10.0, 0.0), (12.0, 0.0)]
    check_k_means(impl, line, [(0.0, 0.0), (2.0, 0.0)], "max_iterations = 1", max_iterations=1)
    rows = picks()
    start = k_means_plus_plus(rows, 5, random.Random(3))
    check_k_means(impl, rows, start, "the picks, max_iterations = 2", max_iterations=2)


def test_k_means_result_is_stable(impl):
    parts_first(impl)
    rows = picks()
    start = k_means_plus_plus(rows, 4, random.Random(5))
    got = run(impl, "k_means", list(rows), list(start), 100)
    if not isinstance(got, tuple | list) or len(got) != 3:
        pytest.fail(f"k_means returned {got!r}: return (centroids, labels, updates)", pytrace=False)
    centroids, labels, _ = got
    if course_assign(rows, [tuple(c) for c in centroids]) != list(labels):
        pytest.fail(
            "k_means returned labels that are not the nearest stations of the returned "
            "stations: stop only when a new assignment equals the previous one",
            pytrace=False,
        )


def test_inputs_unchanged(impl):
    points = copy.deepcopy(POINTS)
    stations = copy.deepcopy(STATIONS)
    labels = [0, 1, 2, 1, 0]
    run(impl, "assign", points, stations)
    run(impl, "update_centroids", points, labels, stations)
    run(impl, "sse", points, stations, labels)
    run(impl, "k_means", points, stations, 100)
    if points != POINTS or stations != STATIONS or labels != [0, 1, 2, 1, 0]:
        pytest.fail(
            "a function changed the points, the stations or the labels it was given: build "
            "new lists instead",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
