"""Self-check for lesson 6.4: robot localization with a Bayes filter.

Run from the repository root:

    uv run pytest modules/06_uncertainty/04_bayes_filter

Part A beliefs are compared with the course's numbers cell by cell, within ±0.002.
Part B is compared with the course's reference on hand-made beliefs, and checked for
properties every correct implementation has: a prediction keeps the total probability
and goes around the loop, an update sums to 1, inputs are not changed, and both steps
together track a simulated robot exactly as the reference filter does.
"""

import random

import pytest

from introai.probability.corridor import Sensor, simulate, warehouse_loop
from introai.probability.examples import PROBABILITY_EXAMPLES
from introai.probability.reference import predict as course_predict
from introai.probability.reference import update as course_update
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 200_000  # lines executed in task.py during one call
TOLERANCE = 1e-9


def run(impl, name, *args):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except IndexError:
        failure = (
            f"{name} looked past the end of a list. On the loop, the cell after n − 1 is "
            "cell 0: a robot in cell i that moves `step` cells lands in (i + step) % n."
        )
    except KeyError as error:
        failure = (
            f"{name} looked up the key {error}, which is not there. A motion model maps "
            "steps to probabilities; read its pairs with motion.items()."
        )
    except RecursionError:
        failure = f"{name} recursed too deeply. A loop over the cells is all it needs."
    except ZeroDivisionError:
        failure = (
            f"{name} divided by zero on an ordinary case: the products sum to more than 0 "
            "here. Divide by their sum."
        )
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). Is "
            "there a loop that never ends, or a loop over far more cases than it needs?"
        )
    pytest.fail(failure, pytrace=False)


def checked(got, call, n):
    """Fail with a hint unless got is a list of n numbers."""
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the list?", pytrace=False)
    if not isinstance(got, list):
        pytest.fail(f"{call} returned {got!r}: it must return a list of numbers",
                    pytrace=False)  # fmt: skip
    if len(got) != n:
        pytest.fail(f"{call} returned {len(got)} numbers; expected {n}, one per cell",
                    pytrace=False)  # fmt: skip
    if any(isinstance(v, bool) or not isinstance(v, int | float) for v in got):
        pytest.fail(f"{call} returned {got!r}: every value must be a number", pytrace=False)
    return got


def same(got, expected):
    return all(abs(a - b) <= TOLERANCE for a, b in zip(got, expected))


def rounded(values, other=None):
    """The list with 4 decimal places, or in full when that would hide a difference."""
    short = [round(v, 4) for v in values]
    if other is not None and short == [round(v, 4) for v in other]:
        return list(values)
    return short


# --- Part A -----------------------------------------------------------------------------

BELIEFS = ["AFTER_READING", "AFTER_MOVE", "AFTER_SECOND_READING"]


def belief_constant(impl, name):
    value = getattr(impl, name)
    if value is None:
        pytest.fail(f"Part A: fill in {name}", pytrace=False)
    if (
        not isinstance(value, list | tuple)
        or len(value) != 5
        or any(isinstance(v, bool) or not isinstance(v, int | float) for v in value)
    ):
        pytest.fail(
            f"Part A: {name} is a list of five numbers, one per cell, such as "
            "[0.125, 0.5, 0.125, 0.125, 0.125]",
            pytrace=False,
        )
    if not all(0 <= v <= 1 for v in value):
        pytest.fail(f"Part A: {name} holds probabilities, so each lies between 0 and 1",
                    pytrace=False)  # fmt: skip
    return list(value)


def test_part_a_beliefs(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    given = {name: belief_constant(impl, name) for name in BELIEFS}
    expected = dict(zip(BELIEFS, PROBABILITY_EXAMPLES["corridor_exercise"]().beliefs()[1:]))
    wrong = sum(
        any(abs(a - b) > 0.002 for a, b in zip(given[name], expected[name])) for name in BELIEFS
    )
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 3 beliefs are not right yet. A reading multiplies each "
            "cell by P(reading | cell) and normalizes; a move sends each cell's probability "
            "forward by every step of the motion model, around the loop.",
            pytrace=False,
        )


def test_part_a_most_likely_cell(impl):
    value = impl.MOST_LIKELY_CELL
    if value is None:
        pytest.fail("Part A: fill in MOST_LIKELY_CELL", pytrace=False)
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 4:
        pytest.fail("Part A: MOST_LIKELY_CELL is a cell number, 0 to 4", pytrace=False)
    final = PROBABILITY_EXAMPLES["corridor_exercise"]().beliefs()[-1]
    if value != max(range(5), key=final.__getitem__):
        pytest.fail(
            "Part A: MOST_LIKELY_CELL is not right yet. It is the cell with the largest "
            "probability after the second reading.",
            pytrace=False,
        )


# --- Part B: predict ---------------------------------------------------------------------


def backwards(belief, motion):
    return course_predict(belief, {-step: p for step, p in motion.items()})


def overwritten(belief, motion):
    n = len(belief)
    new = [0.0] * n
    for i, b in enumerate(belief):
        for step, p in motion.items():
            new[(i + step) % n] = b * p
    return new


def without_the_loop(belief, motion):
    n = len(belief)
    new = [0.0] * n
    for i, b in enumerate(belief):
        for step, p in motion.items():
            if i + step < n:
                new[i + step] += b * p
    return new


def check_predict(impl, belief, motion, what):
    call = f"predict({belief!r}, {motion!r})"
    got = checked(run(impl, "predict", list(belief), dict(motion)), call, len(belief))
    expected = course_predict(belief, motion)
    if same(got, expected):
        return
    if same(got, backwards(belief, motion)):
        why = "The robot moved backwards: belief[i] goes to cell i + step, not i − step."
    elif same(got, overwritten(belief, motion)):
        why = (
            "When two cells move into the same cell, add their shares (+=) instead of "
            "overwriting the first with the second."
        )
    elif same(got, without_the_loop(belief, motion)):
        why = (
            "Probability fell off the end of the corridor. It is a loop: a robot in cell i "
            "that moves `step` cells lands in (i + step) % n."
        )
    elif abs(sum(got) - sum(belief)) > TOLERANCE:
        why = (
            f"The result sums to {sum(got):.4g}, but a move only shifts probability: it must "
            f"still sum to {sum(belief):.4g}."
        )
    else:
        why = "Each belief[i] goes to cell (i + step) % n with probability motion[step]."
    pytest.fail(
        f"{call} ({what}) returned {rounded(got, expected)}, expected "
        f"{rounded(expected, got)}. {why}",
        pytrace=False,
    )


def test_predict_examples(impl):
    check_predict(impl, [1.0, 0.0, 0.0, 0.0], {1: 1.0}, "a certain step of one cell")
    check_predict(impl, [0.2, 0.5, 0.3, 0.0, 0.0], {2: 1.0}, "a certain step of two cells")
    check_predict(impl, [0.2, 0.3, 0.5, 0.0], {0: 1.0}, "the robot stays")
    check_predict(impl, [0.5, 0.5, 0.0, 0.0], {0: 0.5, 1: 0.5},
                  "two cells move into the same cell")  # fmt: skip
    check_predict(impl, [0.6, 0.4, 0.0, 0.0, 0.0], {0: 0.1, 1: 0.8, 2: 0.1},
                  "the belief spreads out")  # fmt: skip
    check_predict(impl, [0.25, 0.75, 0.0, 0.0, 0.0, 0.0], {1: 0.7, 2: 0.3},
                  "a step of one or two cells")  # fmt: skip


def test_predict_wraps_around_the_loop(impl):
    check_predict(impl, [0.0, 0.0, 0.0, 1.0], {1: 1.0}, "from the last cell to cell 0")
    check_predict(impl, [0.0, 0.0, 1.0, 0.0], {2: 1.0}, "two cells past the end")
    check_predict(impl, [0.0, 1.0, 0.0, 0.0], {5: 1.0}, "a step longer than the loop")
    check_predict(impl, [0.1, 0.0, 0.0, 0.0, 0.9], {0: 0.2, 1: 0.8},
                  "most of the belief in the last cell")  # fmt: skip
    check_predict(impl, [0.4, 0.1, 0.2, 0.3], {0: 0.1, 1: 0.8, 2: 0.1},
                  "every cell, around the loop")  # fmt: skip
    check_predict(impl, [1.0], {1: 1.0}, "a loop of one cell")


# --- Part B: update ----------------------------------------------------------------------


def check_update(impl, belief, likelihood, what):
    call = f"update({belief!r}, {likelihood!r})"
    got = checked(run(impl, "update", list(belief), list(likelihood)), call, len(belief))
    expected = course_update(belief, likelihood)
    if same(got, expected):
        return
    products = [b * lik for b, lik in zip(belief, likelihood)]
    if abs(sum(got) - 1) > TOLERANCE:
        why = (
            f"The result sums to {sum(got):.4g}, not 1: divide each product by the sum of "
            "the products."
        )
    elif sum(likelihood) > 0 and same(got, [lik / sum(likelihood) for lik in likelihood]):
        why = "This is the normalized likelihood alone: multiply by the belief first."
    elif max(products) > 0 and same(got, [x / max(products) for x in products]):
        why = "Divide by the sum of the products, not by the largest one."
    else:
        why = "Multiply belief[i] by likelihood[i] for each cell, then normalize."
    pytest.fail(
        f"{call} ({what}) returned {rounded(got, expected)}, expected "
        f"{rounded(expected, got)}. {why}",
        pytrace=False,
    )


def test_update_examples(impl):
    check_update(impl, [0.25, 0.25, 0.25, 0.25], [0.9, 0.1, 0.1, 0.9],
                 "a station in cells 0 and 3")  # fmt: skip
    check_update(impl, [0.5, 0.3, 0.1, 0.1], [0.2, 0.2, 0.9, 0.2],
                 "a reading that favours an unlikely cell")  # fmt: skip
    check_update(impl, [0.4, 0.4, 0.2, 0.0], [0.1, 0.0, 0.9, 0.9],
                 "zeros in the belief and in the likelihood")  # fmt: skip
    check_update(impl, [0.1, 0.2, 0.3, 0.4], [0.6, 0.6, 0.6, 0.6],
                 "the same likelihood everywhere changes nothing")  # fmt: skip
    check_update(impl, [0.2, 0.2, 0.6], [0.3, 0.6, 0.9], "likelihoods need not sum to 1")


def test_update_rejects_an_impossible_reading(impl):
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = impl.update([0.5, 0.5, 0.0], [0.0, 0.0, 0.9])
        failure = (
            f"update([0.5, 0.5, 0.0], [0.0, 0.0, 0.9]) returned {got!r}. Every product is 0, "
            "so the reading is impossible under this belief: raise a ValueError (or let the "
            "division by zero raise ZeroDivisionError)."
        )
    except (ValueError, ZeroDivisionError):
        return
    except NotImplementedError as error:
        failure = str(error)
    except StepBudgetExceeded:
        failure = (
            f"update ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). Is "
            "there a loop that never ends, or a loop over far more cases than it needs?"
        )
    pytest.fail(failure, pytrace=False)


def test_functions_do_not_change_their_input(impl):
    belief, motion = [0.1, 0.6, 0.3], {0: 0.2, 1: 0.8}
    run(impl, "predict", belief, motion)
    if belief != [0.1, 0.6, 0.3] or motion != {0: 0.2, 1: 0.8}:
        pytest.fail(
            f"predict changed its arguments into {belief} and {motion}. Build a new list: the "
            "caller may still need the old belief.",
            pytrace=False,
        )
    belief, likelihood = [0.1, 0.6, 0.3], [0.9, 0.2, 0.2]
    run(impl, "update", belief, likelihood)
    if belief != [0.1, 0.6, 0.3] or likelihood != [0.9, 0.2, 0.2]:
        pytest.fail(
            f"update changed its arguments into {belief} and {likelihood}. Build a new list: "
            "the caller may still need the old belief.",
            pytrace=False,
        )


# --- Part B: the whole filter ------------------------------------------------------------

PREDICT_PROBES = [
    ([0.5, 0.5, 0.0, 0.0], {0: 0.5, 1: 0.5}),
    ([0.0, 0.0, 0.0, 1.0], {1: 0.9, 2: 0.1}),
]
UPDATE_PROBES = [
    ([0.25, 0.25, 0.25, 0.25], [0.9, 0.1, 0.1, 0.9]),
    ([0.5, 0.3, 0.1, 0.1], [0.2, 0.2, 0.9, 0.2]),
]


def steps_first(impl):
    """Point at predict or update when one is wrong, instead of blaming the filter."""
    for belief, motion in PREDICT_PROBES:
        got = checked(run(impl, "predict", list(belief), dict(motion)), "predict", len(belief))
        if not same(got, course_predict(belief, motion)):
            pytest.fail(
                "The filter runs your predict, and predict is wrong. Fix predict first "
                "(test_predict_examples, test_predict_wraps_around_the_loop).",
                pytrace=False,
            )
    for belief, likelihood in UPDATE_PROBES:
        got = checked(run(impl, "update", list(belief), list(likelihood)), "update", len(belief))
        if not same(got, course_update(belief, likelihood)):
            pytest.fail(
                "The filter runs your update, and update is wrong. Fix update first "
                "(test_update_examples).",
                pytrace=False,
            )


def test_filter_tracks_the_robot(impl):
    steps_first(impl)
    corridor, motion, sensor = warehouse_loop(), {0: 0.05, 1: 0.9, 2: 0.05}, Sensor(0.9, 0.05)
    for seed in (1, 2):
        mine = simulate(
            corridor, motion, sensor, 60, random.Random(seed),
            lambda belief, m: checked(run(impl, "predict", belief, m), "predict", corridor.n),
            lambda belief, lik: checked(run(impl, "update", belief, lik), "update", corridor.n),
        )  # fmt: skip
        course = simulate(corridor, motion, sensor, 60, random.Random(seed))
        for t, (got, expected) in enumerate(zip(mine.beliefs, course.beliefs)):
            if not same(got, expected):
                pytest.fail(
                    f"On the warehouse loop (seed {seed}) your filter's belief after step {t} "
                    f"differs from the reference: {rounded(got, expected)} instead of "
                    f"{rounded(expected, got)}. Each step is predict with the motion model, "
                    "then update with the reading's likelihood.",
                    pytrace=False,
                )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
