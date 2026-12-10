**English** | [Polski](README.pl.md)

# Lesson 7.6 — Linear regression

**Optional** · Prerequisites: 7.3 The perceptron and a small neural network (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- tell regression (predicting a number) from classification (predicting a label);
- fit a line by least squares from the formula and compute its mean squared error;
- implement gradient descent for a linear model with many features;
- explain why too small a learning rate crawls, too large a one diverges, and why standardizing the features lets one rate suit every weight;
- recognize from the residuals that a model lacks a feature, and add a derived feature.

## The problem

Before it sets off, a delivery robot must know whether its battery will last. If not, it had better go to the charger first than stop halfway with a parcel. The service recorded 500 routes: the length in metres, the load in kilograms and the energy the robot used, in watt-hours (Wh). 300 routes are for learning, 200 for checking.

This time the answer is not a label, like the repair in lessons 7.1–7.3 and 7.5, but a number: how many watt-hours a route will take. Such a task is **regression**.

## Intuition

In a plot of energy against length the points form a band that rises with the length. A line through the middle of the band gives a reasonable forecast. The band is wide, though, because at the same length a robot with a heavy load uses more. A better model takes both quantities into account at once. The questions are: how to choose the "best" line (or plane), and how to find it when there are several features?

## The linear model and its error

A linear model predicts

$$\hat{y} = w_1 x_1 + w_2 x_2 + \dots + w_m x_m + b,$$

where *x*<sub>1</sub>, …, *x*<sub>*m*</sub> are the features (here length and load), *w*<sub>1</sub>, …, *w*<sub>*m*</sub> the weights, and *b* the bias (the intercept). It is the same computation as in the neuron of lesson 7.3, only without the step function: the result is a number, not a decision 0 or 1.

The model's quality is measured by the **mean squared error** (MSE): the mean of the squared errors over *n* examples,

$$\text{MSE} = \frac{1}{n} \sum_{i=1}^{n} (\hat{y}_i - y_i)^2.$$

The square keeps errors up and down from cancelling, and makes large errors cost much more than small ones. The MSE is in "watt-hours squared", so to describe results we take its square root, the **RMSE**, in watt-hours. An RMSE of 3 Wh means the model typically misses by about 3 Wh.

## The line from the formula

For one feature the MSE depends on two numbers, the slope *a* and the intercept *b*. As a function of those two numbers it is shaped like a bowl: one lowest point and walls rising in every direction. At the lowest point both derivatives are zero, and those two equations give the **least-squares** formula:

$$a = \frac{\sum_i (x_i - \bar{x})(y_i - \bar{y})}{\sum_i (x_i - \bar{x})^2}, \qquad b = \bar{y} - a \bar{x},$$

where *x̄* and *ȳ* are the means. The numerator says whether *x* and *y* grow together, the denominator is the spread of *x*. The second equation means that the best line goes through the point of the means (*x̄*, *ȳ*). When all *x* are equal, the denominator is zero: through points in one vertical column no line *y* = *ax* + *b* is better than the others.

The line for the length alone on the training routes is energy ≈ 0.111 Wh/m · length + 8.08 Wh. Its RMSE is 7.75 Wh on the training routes and 8.06 Wh on the test routes (experiment 1).

For many features there is a formula as well (the normal equations), but it needs a system of equations solved, and with tens of thousands of features it becomes costly. That is why machine learning usually looks for the minimum in steps.

## Gradient descent

The **gradient** is the vector of the MSE's derivatives with respect to all parameters. It points where the MSE grows fastest, so a step the other way makes it smaller. For a linear model the derivatives are simple:

$$\frac{\partial\, \text{MSE}}{\partial w_j} = \frac{2}{n} \sum_i (\hat{y}_i - y_i)\, x_{ij}, \qquad \frac{\partial\, \text{MSE}}{\partial b} = \frac{2}{n} \sum_i (\hat{y}_i - y_i).$$

Gradient descent starts from zeros and in each **epoch** (one pass over all examples) moves each parameter by −*η* times its derivative, where *η* is the **learning rate**. It is a relative of hill climbing in lesson 4.1: it also always goes downhill, but it does not search for the direction by checking neighbours, it computes it from the formula. In lesson 7.3 the network of the course package learned the same way. Here you write gradient descent yourself, for the simplest model.

It matters that all gradients are computed from the same, current parameters, and only then are all of them changed at once.

### Pseudocode

```
function GRADIENT-DESCENT(examples, η, epochs):
    w ← (0, …, 0);  b ← 0
    history ← [MSE(w, b)]
    repeat epochs times:
        for each example i: error_i ← ŷ_i − y_i          (from the current w and b)
        for each feature j: g_j ← 2/n · Σ_i error_i · x_ij
        g_b ← 2/n · Σ_i error_i
        w_j ← w_j − η · g_j for each j;  b ← b − η · g_b
        append MSE(w, b) to history
    return w, b, history
```

The history has epochs + 1 values: the MSE before the first epoch and after each one. We compute a square as `e * e`. When descent diverges, the numbers grow so large that `e ** 2` raises `OverflowError` in Python, while `e * e` simply gives infinity.

## The learning rate

Too small a rate **crawls**: the MSE goes down, but so slowly that after thousands of epochs the model is far from the best one. Too large a rate **overshoots** the bottom of the bowl, lands higher on the other side, and with every epoch bounces further away. Gradient descent then **diverges**.

On raw features (experiment 2) both happen at once:

| Rate | RMSE after 2000 epochs |
|---|---|
| 10⁻⁶ | 5.99 Wh |
| 10⁻⁵ | 3.87 Wh |
| 7 · 10⁻⁵ | diverges |

The best plane has an RMSE of 3.58 Wh on the training routes. The cause is the scale of the features. The length is around 100 m, so the gradient of the length's weight is much larger than the gradient of the bias. A rate that is safe for the length's weight is tiny for the bias: with rate 10⁻⁵ the bias is still about 0 after 2000 epochs, and the model makes up for it with the weights.

## Scaling the features

Standardization from lesson 7.1 turns each feature into (*x* − mean) / standard deviation, with the mean and deviation computed on the training routes. After it both features have mean 0 and standard deviation 1, so their gradients are of similar size and one rate suits every parameter (experiment 3):

| Rate | Epochs to an RMSE within 0.01 Wh of the result after 300 epochs |
|---|---|
| 0.01 | 221 |
| 0.1 | 21 |
| 0.9 | 20 |
| 1.1 | diverges |

The best RMSE is the same, 3.58 Wh, because standardizing does not change what the model can express, only the shape of the bowl. Where divergence starts depends on the features. With a third feature closely tied to the first two (see below), rate 0.9 already diverges.

## Derived features and residuals

The model "length and load" has an RMSE of 3.92 Wh on the test routes, much better than the length alone. It is not as good as it could be, though. A heavy load costs more on every metre, so the energy depends on the **product** length × load, and a plane cannot express that.

The **residuals** show it: the differences measured energy − predicted energy (experiment 5). When a model is good, the residuals form a random cloud around zero. The residuals of the model without the product, plotted against the product, have a shape: for large values of the product the model clearly predicts too little. A shape in the residuals hints at the missing feature.

Adding the product as a third feature is a change of **representation**, like the choice of features in lesson 7.1. The model is still linear in its weights, so the same gradient descent trains it. Results on the routes (experiment 4):

| Features | RMSE on the training routes | RMSE on the test routes |
|---|---|---|
| length | 7.75 Wh | 8.06 Wh |
| length, load | 3.58 Wh | 3.92 Wh |
| length, load, length × load | 2.51 Wh | 2.70 Wh |

The measurement noise in the data has a standard deviation of 2.5 Wh, so no model will get clearly below 2.5 Wh on new routes. The model with the product is close to that limit.

## Limitations

- **A line does not bend.** A linear model captures a non-linear relation only when someone adds the right feature, like the product here.
- **Outliers.** Because of the square, one very bad measurement moves the line a lot.
- **Extrapolation.** The model learned from routes of 20–200 m with loads up to 30 kg. A forecast for 400 m and 50 kg is a guess outside the data.
- **The learning rate has to be chosen.** Gradient descent does not say by itself when the rate is too large. You have to watch the MSE history.

## Trace it by hand

### Worked example: four short routes

Four short routes: the length in tens of metres and the energy in watt-hours. First the line from the formula, then one step of gradient descent from zero.

<!-- generated:regression-steps example=regression_worked lang=en -->
Points (*x*, *y*):

| Point | *x* | *y* |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 2 | 3 |
| 3 | 4 | 4 |
| 4 | 5 | 6 |

Learning rate: 0.05.

**The line from the formula.** x̄ = (1 + 2 + 4 + 5) / 4 = 3, ȳ = (1 + 3 + 4 + 6) / 4 = 3.5.

| Point | *x* − x̄ | *y* − ȳ | (*x* − x̄)(*y* − ȳ) | (*x* − x̄)² |
|---|---|---|---|---|
| 1 | −2 | −2.5 | 5 | 4 |
| 2 | −1 | −0.5 | 0.5 | 1 |
| 3 | 1 | 0.5 | 0.5 | 1 |
| 4 | 2 | 2.5 | 5 | 4 |
| sum | | | 11 | 10 |

Slope = 11 / 10 = 1.1. Intercept = 3.5 − 1.1 · 3 = 0.2.

| Point | Prediction | Error (prediction − *y*) | Error² |
|---|---|---|---|
| 1 | 1.3 | 0.3 | 0.09 |
| 2 | 2.4 | −0.6 | 0.36 |
| 3 | 4.6 | 0.6 | 0.36 |
| 4 | 5.7 | −0.3 | 0.09 |

MSE = (0.09 + 0.36 + 0.36 + 0.09) / 4 = 0.225.

**One gradient step.** Start: *w* = 0, *b* = 0, so every prediction is 0 and the error is −*y*.

- gradient of *w*: 2/4 · ((−1) · 1 + (−3) · 2 + (−4) · 4 + (−6) · 5) = 2/4 · (−53) = −26.5;
- gradient of *b*: 2/4 · ((−1) + (−3) + (−4) + (−6)) = 2/4 · (−14) = −7.

After the step: *w* = 0 − 0.05 · (−26.5) = 1.325, *b* = 0 − 0.05 · (−7) = 0.35.
<!-- /generated -->

The line 1.1 · *x* + 0.2 goes through the point of the means (3, 3.5). One gradient step with rate 0.05 gives *w* = 1.325 and *b* = 0.35. The direction is right, but it takes many more steps to reach the best line.

### Your turn

Three points:

<!-- generated:regression-steps example=regression_exercise lang=en show=inputs -->
Points (*x*, *y*):

| Point | *x* | *y* |
|---|---|---|
| 1 | 1 | 2 |
| 2 | 2 | 3 |
| 3 | 3 | 5 |

Learning rate: 0.1.
<!-- /generated -->

Fill in `task.py`:

- `SLOPE` and `INTERCEPT`: the slope and intercept of the least-squares line;
- `MSE_LINE`: the MSE of that line on the three points;
- `W_AFTER_STEP` and `B_AFTER_STEP`: *w* and *b* after one gradient step from *w* = 0, *b* = 0 with the given learning rate.

## Properties

| | The line from the formula | Gradient descent |
|---|---|---|
| Features | one | any number |
| Result | the exact minimum of the MSE | an approximation, better with every epoch (with a good rate) |
| Parameters to choose | none | the learning rate, the number of epochs |
| Scale of the features | irrelevant | important: on raw features one rate does not suit every weight |
| Cost | one pass over the data | one pass per epoch |

## Common mistakes

1. **The bias one step behind.** `gradient_descent` changes the weights, then computes the errors again and takes the bias gradient from them. All gradients must come from the same parameters.
2. **A gradient without the 2.** The gradient has the factor 1/*n* instead of 2/*n*. That is the gradient of half the MSE: the minimum is the same, but the steps are half as long as in the lesson and the results differ.
3. **A history without its start.** The history holds only the MSE after each epoch, without the starting value. Then the first, usually the largest, drop is not visible.
4. **Errors without squares.** `mse` averages the plain errors. Errors −1 and +1 then give 0, as if the model were perfect.
5. **The wrong spread.** `fit_line` divides by the spread of *y* instead of the spread of *x*.
6. **A line through the first point.** `fit_line` takes the intercept from the first point, *y*<sub>1</sub> − *a* · *x*<sub>1</sub>, instead of from the means. That works for points exactly on a line, but not for others.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. Round the numbers to three decimal places. The tests accept an error of up to 0.002.

### Part B: implementation

Implement four functions in `task.py`:

- `predict(weights, bias, features)`: Σ *w*<sub>*j*</sub> · *x*<sub>*j*</sub> + *b*;
- `mse(weights, bias, examples)`: the mean of the squared errors;
- `fit_line(xs, ys)`: the pair (slope, intercept) from the least-squares formula. When all `xs` are equal, the function raises a `ValueError`;
- `gradient_descent(examples, rate, epochs)`: the triple (weights, bias, history) following the pseudocode.

An example is a pair (features, target): a tuple of numbers and a number. No function changes its arguments.

The tests check:

- `predict` with no features, with one, with three (a negative weight among them) and with the two features of a route;
- `mse` for a line without errors, for predicting 0 everywhere, for errors −1 and +1 that must not cancel, and for two features;
- `fit_line` on the worked example, for points on a line, for a horizontal line, for points in another order and for energy against length on 300 routes, against the reference version, and the `ValueError` for equal *x*;
- `gradient_descent` after 0, 1 and 2 epochs on three points, the worked step and 3 epochs with two features, against the reference version, history included;
- `gradient_descent` after 200 epochs on 50 standardized routes, against the reference version;
- that after 400 epochs on one standardized feature `gradient_descent` gives the same line as `fit_line`;
- that the functions do not change their arguments.

`task.py` does not import `introai.learning.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/07_machine_learning/06_linear_regression
```

Start with `predict` and `mse`, then write `fit_line`, and `gradient_descent` last.

### Acceptance criteria

- All the lesson's tests pass.
- You can explain why on raw features no learning rate works well, and after standardizing one does.
- You can tell from a residual plot whether a model lacks a feature.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **Divergence.** The tests never run too large a rate. Experiment 2 shows the MSE growing. With an even larger rate or more epochs the numbers leave the range, and you get infinity, `nan` or, with `e ** 2`, `OverflowError`.
- **The order of addition.** Results are compared to within 10⁻⁹ on small examples and 10⁻⁶ on the routes, so another order of summing does not matter.
- **Standardization.** You wrote that function in lesson 7.1. Here the tests and the notebook standardize the routes themselves, with the statistics of the training routes.
- **The choice of features and learning rate.** The experiments show these, not the tests.
- **Understanding.** Passing tests do not prove you can explain where the line's formula comes from.
- **Getting around the import ban.** The test detects a plain import of `introai.learning.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. The line for the length alone and its RMSE.
2. The learning rate on raw features: crawling and diverging.
3. The same features standardized.
4. Three feature sets and their RMSE on the training and test routes.
5. Residuals point at the missing feature.
6. Your turn: will a robot with 40 Wh in its battery manage 180 m with a 25 kg load?

## Review questions

1. Why does the MSE square the errors instead of using the plain errors? What would happen to the line if errors up and down cancelled?
2. On raw features rate 10⁻⁵ gives an RMSE of 3.87 Wh after 2000 epochs, while rate 7 · 10⁻⁵ diverges. Why can no rate be chosen that converges fast? How does standardizing help?
3. The model with the product length × load has an RMSE of 2.70 Wh on the test routes, and the measurement noise has a standard deviation of 2.5 Wh. Is it worth looking for even better features? Could adding ten more products hurt?
4. The residuals of the model "length, load" plotted against the product have a shape. How would you describe it, and what follows from it? What would you do if the residuals had a shape against a feature that is not in the data?
5. A robot has 40 Wh, and the model predicts 40.5 Wh for its route, 45.9 Wh with a margin of two RMSEs. What should it do? Which costs of a mistake in either direction do you weigh when choosing the margin?

## If you get stuck

<details>
<summary>Hint 1: predict and mse</summary>

In `predict` go through the pairs `zip(weights, features)` and add the products, then add the bias. In `mse` compute for each example the error `predict(...) - target`, add the squares `e * e` and divide by the number of examples.

</details>

<details>
<summary>Hint 2: fit_line</summary>

First compute the means *x̄* and *ȳ*, then two sums: Σ(*x* − *x̄*)(*y* − *ȳ*) and Σ(*x* − *x̄*)². If the second sum is zero, raise a `ValueError`. The slope is the ratio of the sums, and the intercept is *ȳ* − slope · *x̄*.

</details>

<details>
<summary>Hint 3: gradient_descent</summary>

Start with `weights = [0.0] * m` and `bias = 0.0`, and put the starting MSE in the history. In each epoch first compute the list of errors for all examples. Then, from that one list, compute the gradient of each weight and the gradient of the bias, and only at the end change all parameters and append the new MSE to the history.

</details>

## What to remember

- Regression predicts a number. A linear model is a weighted sum of the features plus a bias, and its quality is measured by the MSE (in reports the RMSE, in the units of the predicted quantity).
- For one feature the best line has a formula and goes through the point of the means. For many features the minimum is found by gradient descent.
- Too small a learning rate crawls, too large a one diverges. Standardizing makes one rate suit every weight.
- A shape in the residuals points at a missing feature. A derived feature, like a product, changes the representation, and the model stays linear in its weights.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/07_machine_learning/06_linear_regression/](../../../solutions/07_machine_learning/06_linear_regression/).
- Lesson 7.7 chooses weights without a gradient, with a genetic algorithm. That helps when the goal cannot be differentiated.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, section 19.6 (linear regression and classification).
- T. Hastie, R. Tibshirani, J. Friedman, *The Elements of Statistical Learning*, 2nd ed., Springer, 2009, chapter 3.
- A.-M. Legendre, *Nouvelles méthodes pour la détermination des orbites des comètes*, Paris, 1805 (appendix on the method of least squares).
- A. Cauchy, "Méthode générale pour la résolution des systèmes d'équations simultanées", *Comptes rendus de l'Académie des sciences* 25, 1847, pp. 536–538.
