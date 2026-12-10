"""Alternative: gradient_descent goes through the examples once per epoch and adds every
gradient as it goes.
"""

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

SLOPE: float | None = 1.5
INTERCEPT: float | None = 0.333
MSE_LINE: float | None = 0.056
W_AFTER_STEP: float | None = 1.533
B_AFTER_STEP: float | None = 0.667


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def predict(weights: list, bias: float, features: tuple) -> float:
    """Σ wⱼ · xⱼ + b."""
    return sum(w * x for w, x in zip(weights, features)) + bias


def mse(weights: list, bias: float, examples: list) -> float:
    """The mean of (prediction − target)² over the examples."""
    errors = [predict(weights, bias, features) - target for features, target in examples]
    return sum(e * e for e in errors) / len(errors)


def fit_line(xs: list, ys: list) -> tuple:
    """(slope, intercept) of the least-squares line through the points (x, y)."""
    n = len(xs)
    x_mean = sum(xs) / n
    y_mean = sum(ys) / n
    spread = sum((x - x_mean) * (x - x_mean) for x in xs)
    if spread == 0:
        raise ValueError("fit_line needs at least two different x values")
    together = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    slope = together / spread
    return slope, y_mean - slope * x_mean


def gradient_descent(examples: list, rate: float, epochs: int) -> tuple:
    """(weights, bias, history): full-batch gradient descent on the MSE."""
    n = len(examples)
    m = len(examples[0][0])
    weights = [0.0] * m
    bias = 0.0
    history = [mse(weights, bias, examples)]
    for _ in range(epochs):
        gradients = [0.0] * m
        bias_gradient = 0.0
        for features, target in examples:
            error = predict(weights, bias, features) - target
            for j in range(m):
                gradients[j] += 2 / n * error * features[j]
            bias_gradient += 2 / n * error
        weights = [w - rate * g for w, g in zip(weights, gradients)]
        bias = bias - rate * bias_gradient
        history.append(mse(weights, bias, examples))
    return weights, bias, history
