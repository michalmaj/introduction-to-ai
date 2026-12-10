import copy

import pytest

from introai.learning.examples import regression_exercise, regression_worked
from introai.learning.reference import (
    feature_stats,
    fit_line,
    gradient_descent,
    mse,
    predict,
    regression_steps,
    standardize,
)
from introai.learning.routes import routes_train

THREE = [((1.0,), 2.0), ((2.0,), 3.0), ((3.0,), 5.0)]


def test_predict():
    assert predict([], 1.5, ()) == 1.5
    assert predict([2.0], 1.0, (3.0,)) == 7.0
    assert predict([1.0, -2.0, 0.5], 0.0, (4.0, 1.0, 2.0)) == 3.0


def test_mse():
    assert mse([1.0], 1.0, [((1.0,), 2.0), ((2.0,), 3.0)]) == 0.0
    assert mse([0.0], 0.0, THREE) == pytest.approx((4 + 9 + 25) / 3)
    assert mse([1.0], 0.0, [((1.0,), 3.0), ((2.0,), 1.0)]) == pytest.approx((4 + 1) / 2)


def test_fit_line_worked_and_exercise():
    xs, ys = zip(*regression_worked().points)
    slope, intercept = fit_line(list(xs), list(ys))
    assert slope == pytest.approx(1.1) and intercept == pytest.approx(0.2)
    xs, ys = zip(*regression_exercise().points)
    slope, intercept = fit_line(list(xs), list(ys))
    assert slope == pytest.approx(1.5) and intercept == pytest.approx(1 / 3)
    assert mse([slope], intercept, [((x,), y) for x, y in zip(xs, ys)]) == pytest.approx(1 / 18)


def test_fit_line_exact_and_flat_lines():
    assert fit_line([0.0, 1.0, 2.0], [1.0, 3.0, 5.0]) == pytest.approx((2.0, 1.0))
    assert fit_line([1.0, 2.0, 3.0], [4.0, 4.0, 4.0]) == pytest.approx((0.0, 4.0))
    assert fit_line([3.0, 1.0, 2.0], [5.0, 2.0, 3.0]) == pytest.approx((1.5, 1 / 3))
    with pytest.raises(ValueError):
        fit_line([2.0, 2.0, 2.0], [1.0, 2.0, 3.0])


def test_gradient_descent_two_epochs_by_hand():
    weights, bias, history = gradient_descent(THREE, 0.1, 2)
    # epoch 1 from zeros: dw = (2/3)(-23), db = (2/3)(-10)
    # epoch 2 from (23/15, 2/3): errors 0.2, 0.7333…, 0.2666…
    w1, b1 = 0.1 * 2 / 3 * 23, 0.1 * 2 / 3 * 10
    errors = [w1 * x + b1 - y for (x,), y in THREE]
    w2 = w1 - 0.1 * 2 / 3 * sum(e * x for e, ((x,), _) in zip(errors, THREE))
    b2 = b1 - 0.1 * 2 / 3 * sum(errors)
    assert weights == pytest.approx([w2]) and bias == pytest.approx(b2)
    assert w1 == pytest.approx(1.5333, abs=1e-4) and w2 == pytest.approx(1.3689, abs=1e-4)
    assert b2 == pytest.approx(0.5867, abs=1e-4)
    assert history == pytest.approx([38 / 3, mse([w1], b1, THREE), mse([w2], b2, THREE)])


def test_gradient_descent_zero_epochs_and_the_worked_step():
    assert gradient_descent(THREE, 0.1, 0) == ([0.0], 0.0, [pytest.approx(38 / 3)])
    worked = regression_worked()
    examples = [((x,), y) for x, y in worked.points]
    weights, bias, _ = gradient_descent(examples, worked.rate, 1)
    assert weights == pytest.approx([1.325]) and bias == pytest.approx(0.35)
    ex = regression_exercise()
    weights, bias, _ = gradient_descent([((x,), y) for x, y in ex.points], ex.rate, 1)
    assert weights == pytest.approx([23 / 15]) and bias == pytest.approx(2 / 3)


def test_gradient_descent_updates_all_parameters_at_once():
    # With the bias updated from the new weight, epoch 2 would differ.
    examples = [((1.0, 2.0), 3.0), ((2.0, -1.0), 1.0), ((0.5, 0.5), 2.0)]
    weights, bias, _ = gradient_descent(examples, 0.05, 3)
    w, b = [0.0, 0.0], 0.0
    for _ in range(3):
        errors = [w[0] * x0 + w[1] * x1 + b - y for (x0, x1), y in examples]
        grads = [2 / 3 * sum(e * f[j] for e, (f, _) in zip(errors, examples)) for j in (0, 1)]
        gb = 2 / 3 * sum(errors)
        w = [w[0] - 0.05 * grads[0], w[1] - 0.05 * grads[1]]
        b -= 0.05 * gb
    assert weights == pytest.approx(w) and bias == pytest.approx(b)


def test_gradient_descent_agrees_with_fit_line_and_keeps_inputs():
    rows = routes_train()[:50]
    lengths = [((f[0],), e) for f, e in rows]
    mean, deviation = feature_stats(lengths)
    standard = [(tuple(standardize(f, mean, deviation)), e) for f, e in lengths]
    before = copy.deepcopy(standard)
    weights, bias, history = gradient_descent(standard, 0.1, 400)
    assert standard == before
    slope, intercept = fit_line([f[0] for f, _ in standard], [e for _, e in standard])
    assert weights == pytest.approx([slope], abs=1e-6)
    assert bias == pytest.approx(intercept, abs=1e-6)
    assert all(a >= b - 1e-12 for a, b in zip(history, history[1:]))


def test_regression_steps_trace():
    steps = regression_steps(THREE, 0.1, 2)
    assert len(steps) == 2
    first = steps[0]
    assert first.weights == [0.0] and first.bias == 0.0
    assert first.gradients == pytest.approx([-46 / 3])
    assert first.bias_gradient == pytest.approx(-20 / 3)
    assert first.mse == pytest.approx(38 / 3)
    assert steps[1].weights == pytest.approx([23 / 15]) and steps[1].bias == pytest.approx(2 / 3)
