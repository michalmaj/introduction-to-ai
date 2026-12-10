"""Self-check for lesson 7.6: linear regression.

Run from the repository root:

    uv run pytest modules/07_machine_learning/06_linear_regression

Part A answers are compared with the course's numbers within ±0.002. Part B is compared
with the course's reference on hand-made points and on routes of the training file, and
checked for properties every correct implementation has: the MSE squares the errors and
divides by their number, the line goes through the means, gradient descent starts at 0,
uses the gradient (2/n) Σ (ŷ − y) · x, moves all parameters at once, records the MSE
before the first epoch and after each one, and inputs are not changed.
"""

import copy
import math

import pytest

from introai.learning.examples import regression_exercise, regression_worked
from introai.learning.reference import feature_stats, standardize
from introai.learning.reference import fit_line as course_fit_line
from introai.learning.reference import gradient_descent as course_gradient_descent
from introai.learning.reference import mse as course_mse
from introai.learning.reference import predict as course_predict
from introai.learning.routes import routes_train
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 3_000_000  # lines executed in task.py during one call
TOLERANCE = 1e-9

THREE = [((1.0,), 2.0), ((2.0,), 3.0), ((3.0,), 5.0)]


def run(impl, name, *args):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except ZeroDivisionError:
        failure = f"{name} divided by zero on an ordinary case. How many examples are there?"
    except OverflowError:
        failure = (
            f"{name} raised OverflowError: compute a square as e * e, not e ** 2, which fails "
            "for very large numbers."
        )
    except (IndexError, KeyError, TypeError, ValueError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}). An example is a pair (features, "
            "target): a tuple of numbers and a number."
        )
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


def close(a, b, tolerance=TOLERANCE):
    return abs(a - b) <= tolerance * max(1.0, abs(b))


def standardized_routes(n, features):
    rows = [(tuple(f[i] for i in features), e) for f, e in routes_train()[:n]]
    mean, deviation = feature_stats(rows)
    return [(tuple(standardize(f, mean, deviation)), e) for f, e in rows]


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    ex = regression_exercise()
    xs, ys = [x for x, _ in ex.points], [y for _, y in ex.points]
    slope, intercept = course_fit_line(xs, ys)
    examples = [((x,), y) for x, y in ex.points]
    weights, bias, _ = course_gradient_descent(examples, ex.rate, 1)
    expected = {
        "SLOPE": slope,
        "INTERCEPT": intercept,
        "MSE_LINE": course_mse([slope], intercept, examples),
        "W_AFTER_STEP": weights[0],
        "B_AFTER_STEP": bias,
    }
    wrong = 0
    for name, value in expected.items():
        got = getattr(impl, name)
        if got is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(got, bool) or not isinstance(got, int | float):
            pytest.fail(f"Part A: {name} is a number such as 0.125", pytrace=False)
        wrong += abs(got - value) > 0.002
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 5 answers are not right yet. The slope is "
            "Σ(x − x̄)(y − ȳ) / Σ(x − x̄)², the line goes through (x̄, ȳ), the MSE is the mean "
            "of the squared errors, and one step from 0 moves each parameter by −rate times "
            "its gradient (2/n) Σ (ŷ − y) · x.",
            pytrace=False,
        )


# --- Part B: predict and mse --------------------------------------------------------------


def check_predict(impl, weights, bias, features):
    call = f"predict({weights!r}, {bias!r}, {features!r})"
    got = number(run(impl, "predict", list(weights), bias, tuple(features)), call)
    expected = course_predict(weights, bias, features)
    if not close(got, expected):
        pytest.fail(f"{call} returned {got!r}, expected {expected!r}: Σ wⱼ · xⱼ + b",
                    pytrace=False)  # fmt: skip


def test_predict_examples(impl):
    check_predict(impl, [], 1.5, ())
    check_predict(impl, [2.0], 1.0, (3.0,))
    check_predict(impl, [1.0, -2.0, 0.5], 0.0, (4.0, 1.0, 2.0))
    check_predict(impl, [0.03, 0.1], 6.0, (120.0, 12.5))


def predict_first(impl, user):
    got = run(impl, "predict", [2.0, -1.0], 0.5, (3.0, 4.0))
    if not isinstance(got, int | float) or not close(got, 2.5):
        pytest.fail(f"{user} needs your predict, and it is wrong. Fix it first "
                    "(test_predict_examples).", pytrace=False)  # fmt: skip


def check_mse(impl, weights, bias, examples, what):
    call = f"mse(…) ({what})"
    got = number(run(impl, "mse", list(weights), bias, copy.deepcopy(examples)), call)
    expected = course_mse(weights, bias, examples)
    if close(got, expected):
        return
    errors = [course_predict(weights, bias, f) - y for f, y in examples]
    if close(got, sum(errors) / len(errors)):
        why = "This is the mean error: square each error first, so that + and − cannot cancel."
    elif close(got, sum(e * e for e in errors)):
        why = "This is the sum of the squared errors: divide it by the number of examples."
    elif close(got, math.sqrt(expected)):
        why = "This is the RMSE (the square root of the MSE): return the MSE itself."
    else:
        why = "The MSE is the mean of (prediction − target)² over the examples."
    pytest.fail(f"{call} returned {got!r}, expected {expected!r}. {why}", pytrace=False)


def test_mse_examples(impl):
    predict_first(impl, "mse")
    check_mse(impl, [1.0], 1.0, [((1.0,), 2.0), ((2.0,), 3.0)], "a perfect line")
    check_mse(impl, [0.0], 0.0, THREE, "everything predicted as 0")
    check_mse(impl, [1.0], 0.0, [((1.0,), 2.0), ((3.0,), 2.0)], "errors −1 and +1")
    check_mse(impl, [0.5, 0.25], 1.0, [((2.0, 4.0), 1.0), ((0.0, 0.0), 3.0)], "two features")


# --- Part B: fit_line ---------------------------------------------------------------------


def check_fit_line(impl, xs, ys, what):
    call = f"fit_line(…) ({what})"
    got = run(impl, "fit_line", list(xs), list(ys))
    if not isinstance(got, tuple | list) or len(got) != 2:
        pytest.fail(f"{call} returned {got!r}: return (slope, intercept)", pytrace=False)
    slope, intercept = number(got[0], call), number(got[1], call)
    expected = course_fit_line(xs, ys)
    if close(slope, expected[0], 1e-7) and close(intercept, expected[1], 1e-7):
        return
    x_mean, y_mean = sum(xs) / len(xs), sum(ys) / len(ys)
    sxy = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    syy = sum((y - y_mean) ** 2 for y in ys)
    if syy and close(slope, sxy / syy, 1e-7):
        why = "Divide by Σ(x − x̄)², the spread of x, not by the spread of y."
    elif close(slope, expected[0], 1e-7):
        why = "The slope is right; the intercept is ȳ − slope · x̄: the line goes through (x̄, ȳ)."
    else:
        why = "The slope is Σ(x − x̄)(y − ȳ) / Σ(x − x̄)², the intercept ȳ − slope · x̄."
    pytest.fail(f"{call} returned {tuple(got)!r}, expected {expected!r}. {why}", pytrace=False)


def test_fit_line_examples(impl):
    worked = regression_worked()
    check_fit_line(impl, [x for x, _ in worked.points], [y for _, y in worked.points],
                   "the worked example")  # fmt: skip
    check_fit_line(impl, [0.0, 1.0, 2.0], [1.0, 3.0, 5.0], "points on a line")
    check_fit_line(impl, [1.0, 2.0, 3.0], [4.0, 4.0, 4.0], "a horizontal line")
    check_fit_line(impl, [3.0, 1.0, 2.0], [5.0, 2.0, 3.0], "points in another order")
    rows = routes_train()
    check_fit_line(impl, [f[0] for f, _ in rows], [e for _, e in rows],
                   "energy against length, 300 routes")  # fmt: skip


def test_fit_line_needs_two_x_values(impl):
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = impl.fit_line([2.0, 2.0, 2.0], [1.0, 2.0, 3.0])
        failure = (
            f"fit_line([2.0, 2.0, 2.0], …) returned {got!r}: when all x are equal no line is "
            "best, so raise a ValueError"
        )
    except ValueError:
        return
    except NotImplementedError as error:
        failure = str(error)
    except ZeroDivisionError:
        failure = (
            "fit_line([2.0, 2.0, 2.0], …) divided by zero: check that the x values differ and "
            "raise a ValueError"
        )
    except StepBudgetExceeded:
        failure = "fit_line ran for too long"
    pytest.fail(failure, pytrace=False)


# --- Part B: gradient_descent -------------------------------------------------------------


def mse_first(impl):
    predict_first(impl, "gradient_descent")
    got = run(impl, "mse", [1.0], 0.0, [((1.0,), 2.0), ((3.0,), 2.0)])
    if not isinstance(got, int | float) or not close(got, 1.0):
        pytest.fail("gradient_descent needs your mse, and it is wrong. Fix it first "
                    "(test_mse_examples).", pytrace=False)  # fmt: skip


def variant(examples, rate, epochs, factor=2.0, sequential=False):
    """Gradient descent with the usual wrong turns, to name them in hints."""
    n, m = len(examples), len(examples[0][0])
    w, b = [0.0] * m, 0.0
    for _ in range(epochs):
        errors = [course_predict(w, b, f) - y for f, y in examples]
        w = [w[j] - rate * factor / n * sum(e * f[j] for e, (f, _) in zip(errors, examples))
             for j in range(m)]  # fmt: skip
        if sequential:
            errors = [course_predict(w, b, f) - y for f, y in examples]
        b -= rate * factor / n * sum(errors)
    return w, b


def check_gradient_descent(impl, examples, rate, epochs, what, tolerance=TOLERANCE):
    call = f"gradient_descent(…, {rate}, {epochs}) ({what})"
    got = run(impl, "gradient_descent", copy.deepcopy(examples), rate, epochs)
    if not isinstance(got, tuple | list) or len(got) != 3:
        pytest.fail(f"{call} returned {got!r}: return (weights, bias, history)", pytrace=False)
    weights, bias, history = got
    expected_w, expected_b, expected_h = course_gradient_descent(examples, rate, epochs)
    if not isinstance(weights, list | tuple) or len(weights) != len(expected_w):
        pytest.fail(f"{call}: weights must be a list with one weight per feature", pytrace=False)
    if not isinstance(history, list | tuple) or len(history) != len(expected_h):
        got_n = len(history) if isinstance(history, list | tuple) else history
        pytest.fail(
            f"{call}: the history has {got_n!r} values, expected {len(expected_h)}: the MSE "
            "before the first epoch, then after each epoch",
            pytrace=False,
        )
    same_w = all(close(a, b, tolerance) for a, b in zip(weights, expected_w))
    same_h = all(close(a, b, tolerance) for a, b in zip(history, expected_h))
    bias_ok = close(bias, expected_b, tolerance)
    if same_w and bias_ok and same_h:
        return
    if same_w and bias_ok:
        late = all(close(a, b, tolerance) for a, b in zip(history[:-1], expected_h[1:]))
        if late:
            why = (
                "the weights and the bias are right, but the history starts one epoch late: "
                "record the MSE before the first epoch, then after each epoch"
            )
        else:
            why = (
                "the final weights and bias are right, but the MSE along the way differs from "
                "the course's, so the steps differ: check the factor 2/n in both gradients and "
                "that all parameters move at once (test_gradient_descent_by_hand follows the "
                "first epochs)"
            )
        pytest.fail(f"{call}: {why}", pytrace=False)
    half = variant(examples, rate, epochs, 1.0)[0]
    if epochs and all(close(a, b, 1e-9) for a, b in zip(weights, half)):
        why = "The gradient of the MSE is (2/n) Σ (ŷ − y) · x: the factor is 2/n, not 1/n."
    elif same_w and epochs and close(bias, variant(examples, rate, epochs, sequential=True)[1]):
        why = (
            "The bias moved with the errors of the new weights. Compute every gradient from "
            "the same, current parameters, then change them all at once."
        )
    else:
        why = (
            "Start at 0; in each epoch compute (2/n) Σ (ŷ − y) · xⱼ for every weight and "
            "(2/n) Σ (ŷ − y) for the bias from the current parameters, then subtract rate × "
            "gradient from each."
        )
    pytest.fail(
        f"{call} returned weights {list(weights)!r} and bias {bias!r}, expected "
        f"{expected_w!r} and {expected_b!r}. {why}",
        pytrace=False,
    )


def test_gradient_descent_by_hand(impl):
    mse_first(impl)
    check_gradient_descent(impl, THREE, 0.1, 0, "no epochs: only the starting MSE")
    check_gradient_descent(impl, THREE, 0.1, 1, "one epoch")
    check_gradient_descent(impl, THREE, 0.1, 2, "two epochs")
    worked = regression_worked()
    check_gradient_descent(impl, [((x,), y) for x, y in worked.points], worked.rate, 1,
                           "the worked step")  # fmt: skip
    two = [((1.0, 2.0), 3.0), ((2.0, -1.0), 1.0), ((0.5, 0.5), 2.0)]
    check_gradient_descent(impl, two, 0.05, 3, "two features, three epochs")


def test_gradient_descent_on_routes(impl):
    mse_first(impl)
    check_gradient_descent(impl, standardized_routes(50, (0, 1)), 0.1, 200,
                           "50 standardized routes, length and load", 1e-6)  # fmt: skip


def test_gradient_descent_matches_fit_line(impl):
    mse_first(impl)
    rows = standardized_routes(50, (0,))
    got = run(impl, "gradient_descent", copy.deepcopy(rows), 0.1, 400)
    if not isinstance(got, tuple | list) or len(got) != 3:
        pytest.fail("gradient_descent must return (weights, bias, history)", pytrace=False)
    slope, intercept = course_fit_line([f[0] for f, _ in rows], [e for _, e in rows])
    weights, bias, _ = got
    if not (close(weights[0], slope, 1e-6) and close(bias, intercept, 1e-6)):
        pytest.fail(
            f"after 400 epochs on one standardized feature gradient_descent gave w = "
            f"{weights[0]!r}, b = {bias!r}, but the best line has slope {slope!r} and "
            f"intercept {intercept!r}: both methods minimize the same MSE",
            pytrace=False,
        )


def test_inputs_unchanged(impl):
    examples = copy.deepcopy(THREE)
    weights = [1.0]
    xs, ys = [1.0, 2.0, 3.0], [2.0, 3.0, 5.0]
    run(impl, "predict", weights, 0.0, (1.0,))
    run(impl, "mse", weights, 0.0, examples)
    run(impl, "fit_line", xs, ys)
    run(impl, "gradient_descent", examples, 0.1, 3)
    if examples != THREE or weights != [1.0] or xs != [1.0, 2.0, 3.0] or ys != [2.0, 3.0, 5.0]:
        pytest.fail("a function changed the lists it was given", pytrace=False)


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
