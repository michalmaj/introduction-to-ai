"""Lesson 7.6: linear regression.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: a line through three points and one step of gradient descent, by hand.
Part B: implement predict, mse, fit_line and gradient_descent.

Check your work from the repository root:

    uv run pytest modules/07_machine_learning/06_linear_regression
"""

# ---------------------------------------------------------------------------------------
# Part A: the points in "Your turn". Numbers rounded to three decimal places, e.g. 0.125.
# ---------------------------------------------------------------------------------------

SLOPE: float | None = None  # the slope of the least-squares line
INTERCEPT: float | None = None  # its intercept
MSE_LINE: float | None = None  # the MSE of that line on the three points
W_AFTER_STEP: float | None = None  # w after one gradient step from w = 0, b = 0
B_AFTER_STEP: float | None = None  # b after the same step


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - an example is a pair (features, target): a tuple of numbers and a number;
#   - weights is a list with one number per feature;
#   - compute a square as e * e (e ** 2 fails for very large numbers);
#   - no function changes its arguments.
# ---------------------------------------------------------------------------------------


def predict(weights: list, bias: float, features: tuple) -> float:
    """Σ wⱼ · xⱼ + b."""
    raise NotImplementedError(
        "TODO: implement predict in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def mse(weights: list, bias: float, examples: list) -> float:
    """The mean of (prediction − target)² over the examples."""
    raise NotImplementedError(
        "TODO: implement mse in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def fit_line(xs: list, ys: list) -> tuple:
    """(slope, intercept) of the least-squares line through the points (x, y).

    slope = Σ(x − x̄)(y − ȳ) / Σ(x − x̄)², intercept = ȳ − slope · x̄. When all x are
    equal, raise a ValueError.
    """
    raise NotImplementedError(
        "TODO: implement fit_line in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def gradient_descent(examples: list, rate: float, epochs: int) -> tuple:
    """(weights, bias, history): full-batch gradient descent on the MSE.

    The weights and the bias start at 0. In each epoch compute, from the current
    parameters, ∂MSE/∂wⱼ = (2/n) Σ (ŷ − y) · xⱼ and ∂MSE/∂b = (2/n) Σ (ŷ − y), then
    change all of them at once: parameter ← parameter − rate · gradient. history holds
    the MSE before the first epoch and after each epoch (epochs + 1 values).
    """
    raise NotImplementedError(
        "TODO: implement gradient_descent in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
