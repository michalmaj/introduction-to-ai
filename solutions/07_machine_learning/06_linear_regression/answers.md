**English** | [Polski](answers.pl.md)

# Lesson 7.6 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/07_machine_learning/06_linear_regression/README.md).

## Part A

```python
SLOPE = 1.5
INTERCEPT = 0.333
MSE_LINE = 0.056
W_AFTER_STEP = 1.533
B_AFTER_STEP = 0.667
```

<!-- generated:regression-steps example=regression_exercise lang=en -->
Points (*x*, *y*):

| Point | *x* | *y* |
|---|---|---|
| 1 | 1 | 2 |
| 2 | 2 | 3 |
| 3 | 3 | 5 |

Learning rate: 0.1.

**The line from the formula.** x̄ = (1 + 2 + 3) / 3 = 2, ȳ = (2 + 3 + 5) / 3 ≈ 3.3333.

| Point | *x* − x̄ | *y* − ȳ | (*x* − x̄)(*y* − ȳ) | (*x* − x̄)² |
|---|---|---|---|---|
| 1 | −1 | ≈ −1.3333 | ≈ 1.3333 | 1 |
| 2 | 0 | ≈ −0.3333 | 0 | 0 |
| 3 | 1 | ≈ 1.6667 | ≈ 1.6667 | 1 |
| sum | | | 3 | 2 |

Slope = 3 / 2 = 1.5. Intercept = 3.3333 − 1.5 · 2 ≈ 0.3333.

| Point | Prediction | Error (prediction − *y*) | Error² |
|---|---|---|---|
| 1 | ≈ 1.8333 | ≈ −0.1667 | ≈ 0.0278 |
| 2 | ≈ 3.3333 | ≈ 0.3333 | ≈ 0.1111 |
| 3 | ≈ 4.8333 | ≈ −0.1667 | ≈ 0.0278 |

MSE = (0.0278 + 0.1111 + 0.0278) / 3 ≈ 0.0556.

**One gradient step.** Start: *w* = 0, *b* = 0, so every prediction is 0 and the error is −*y*.

- gradient of *w*: 2/3 · ((−2) · 1 + (−3) · 2 + (−5) · 3) = 2/3 · (−23) ≈ −15.3333;
- gradient of *b*: 2/3 · ((−2) + (−3) + (−5)) = 2/3 · (−10) ≈ −6.6667.

After the step: *w* = 0 − 0.1 · (−15.3333) ≈ 1.5333, *b* = 0 − 0.1 · (−6.6667) ≈ 0.6667.
<!-- /generated -->

The means are *x̄* = 2 and *ȳ* = 10/3, so the line 1.5 · *x* + 1/3 goes through the point (2, 10/3). The middle point lies 1/3 below the line and the outer ones 1/6 above it, so the MSE is (1/36 + 1/9 + 1/36) / 3 = 1/18 ≈ 0.056. The gradient step from zero: with *w* = *b* = 0 every error is −*y*, so the gradient of *w* is 2/3 · (−23) and the gradient of *b* is 2/3 · (−10). After a step of 0.1, *w* = 23/15 ≈ 1.533 and *b* = 2/3 ≈ 0.667. After one step *w* is close to the best line's slope, but *b* is still twice too large.

## Part B

The reference solution follows the lesson's pseudocode. `predict` sums the products of weights and features. `mse` computes the list of errors and the mean of their squares `e * e`. `fit_line` computes the means, then the two sums, checks that the spread of *x* is not zero, and returns the slope and the intercept. `gradient_descent` first computes one list of errors in each epoch, then all gradients from it, and only then changes the weights and the bias.

Alternatives:

- [fit_line_from_sums.py](alternatives/fit_line_from_sums.py) computes the line from the four sums Σ*x*, Σ*y*, Σ*xy* and Σ*x*², without the means;
- [gradient_descent_in_one_pass.py](alternatives/gradient_descent_in_one_pass.py) goes through the examples once per epoch and adds the terms of all gradients at once.

## Review questions

### 1. Why squares

If errors up and down cancelled, the mean error would not pick one line. Every line through the point of the means (*x̄*, *ȳ*) has a mean error of zero, whatever its slope, a horizontal one included. The square makes every error cost, and large errors much more than small ones. That gives the MSE a single minimum, and it is smooth, so it has a gradient. One can also measure the mean absolute error, but then the derivative does not exist where an error is zero, and the result is less sensitive to outliers.

A good answer includes:

- that without squares errors cancel and many lines have the same mean error (for example every line through the means);
- that the square punishes large errors more and gives a smooth function with one minimum.

### 2. The learning rate on raw features

On raw features the MSE is a very elongated bowl. The length is around 100 m, so in the direction of the length's weight the walls are about 130,000 times steeper than in the flattest direction, which is mostly about the bias. The rate must be below about 6.5 · 10⁻⁵, otherwise descent overshoots the bottom in the steep direction and diverges. In the flat direction such a rate is too small: the bias hardly changes, even after 2000 epochs. No single rate suits both directions. After standardizing all directions are about equally steep (curvature about 2), so rates from 0.01 to 0.9 converge, and rate 0.1 reaches the best result in about 20 epochs.

A good answer includes:

- that features on different scales give different steepness: a rate good for one weight is too large or too small for another;
- that standardizing evens out the scales, so one rate suits every parameter.

### 3. Whether to look for better features

An RMSE of 2.70 Wh on the test routes is close to the measurement noise (2.5 Wh), which no model can predict. Little is left to gain, so more features will hardly help on new routes. They can hurt, though: every new feature is a new weight the model can fit to the noise of the training routes. The training RMSE goes down, while the test RMSE stops falling or rises. That is the overfitting of lesson 7.2. Features are worth adding when the residuals show a shape, and they should be checked on validation data, not on the test data.

A good answer includes:

- a comparison of the RMSE with the noise: little is left to gain;
- the risk of overfitting with many features, and choosing features by validation.

### 4. The shape of the residuals

The residuals of the model "length, load" against the product are not a random cloud. For large products (a long route with a heavy load) they are clearly positive, so the model predicts too little energy. In the middle range they are more often negative, so the model predicts too much. The plane tries to approximate a relation that grows faster for large products, and it misses systematically. It follows that a feature related to the product is missing, and indeed, once it is added, the residuals become a cloud. If the residuals have a shape against a quantity that is not in the data (say the time of day or the slope of a ramp), it has to be measured and added to the log. A model cannot learn a dependence on something it does not see.

A good answer includes:

- a description of the systematic error (too little for large products);
- that a shape in the residuals points at a missing feature, and when it is not in the data, it has to be measured.

### 5. Will the robot make it

The prediction of 40.5 Wh is already larger than the 40 Wh in the battery, so the robot should charge first. Even if the model predicted 38 Wh, the margin of two RMSEs (about 5.4 Wh) would bring it above 43 Wh, and the decision would be the same. The costs of mistakes are unequal. Charging when it was not needed costs a few minutes. A robot that stops halfway blocks an aisle, delivers late and has to be towed. That is why the margin comes from the spread of the residuals, not the prediction alone. Two RMSEs cover most errors if they are roughly normal. A larger margin means fewer breakdowns at the price of more charging, as with the expected-utility decisions of lesson 6.3.

A good answer includes:

- the decision "charge first", with a numeric reason;
- that the margin follows from the unequal costs of mistakes and the spread of the residuals.

## Measurements from the notebook

The reference version, the same computer as for the previous lessons.

| Measurement | Result |
|---|---|
| Data | 300 training and 200 test routes, length 20–200 m, load 0–30 kg, energy 1.5–51.4 Wh; measurement noise 2.5 Wh |
| Experiment 1, the line for the length | energy ≈ 0.1114 Wh/m · length + 8.08 Wh; RMSE 7.75 Wh (training), 8.06 Wh (test) |
| Experiment 2, raw features, 2000 epochs | rate 10⁻⁶: 5.99 Wh; 10⁻⁵: 3.87 Wh, bias about 0; 7 · 10⁻⁵: diverges |
| Experiment 3, standardized features, 300 epochs | 3.58 Wh for rates 0.01, 0.1 and 0.9 (within 0.01 Wh of the final result after 221, 21 and 20 epochs); 1.1: diverges |
| Experiment 4, RMSE training / test | length 7.75 / 8.06 Wh; length and load 3.58 / 3.92 Wh; with the product 2.51 / 2.70 Wh |
| Experiment 6, 180 m, 25 kg, 40 Wh | prediction 40.5 Wh, 45.9 Wh with the margin: charge first |
| Curvature of the MSE (eigenvalues of the matrix of second derivatives) | raw features: from 0.23 to 30,905, rate limit 6.5 · 10⁻⁵; standardized: 1.91–2.09, rate limit 0.96 |
| Notebook running time | about 12 s per language version |

The rate limits are 2 divided by the largest eigenvalue. They agree with the measurements: on raw features rate 7 · 10⁻⁵ diverges, while 6 · 10⁻⁵ (checked outside the notebook) still converges. After standardizing 0.9 converges and 1.0 (also outside the notebook) does not.
