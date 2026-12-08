**English** | [Polski](README.pl.md)

# Lesson 7.2 — Generalization and overfitting

**Core** · Prerequisites: 7.1 Learning from data and kNN (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- tell the error on the training data from the error on new data, and recognize overfitting and underfitting;
- explain how *k* in kNN controls the complexity of the model, and how wrong labels, useless features and the amount of data affect the result;
- choose a model parameter by cross-validation, without looking at the test set;
- read a confusion matrix and compute the accuracy on broken robots;
- compare the technician's rules, written by hand as in module 5, with a model learned from data;
- implement accuracy, the confusion matrix, splitting into folds, cross-validation and the choice of *k*.

## The problem

In lesson 7.1 kNN gave from 89.7% (*k* = 1) to 92.1% (*k* = 15) on the test robots. It is tempting to simply pick the *k* with the best test result. But then 92.1% no longer tells the truth: we picked it out of eight tries because it happened to come out best on these 1000 robots. On the next robots it will more likely be worse. A test set used for choosing is no longer a test.

The second question comes back from module 5. The service technician has rules of their own, written as in lesson 5.2. Do the log and kNN give anything more than an experienced person? And what do we lose by replacing rules with a model?

## Intuition

A student who memorized the answers to last year's questions will answer those perfectly, and new questions not necessarily. The score on questions they knew says nothing about what they understand. kNN with *k* = 1 does the same: it remembers the whole log, so every robot of the log is its own nearest neighbour. Only a test on questions the model has not seen gives a fair grade.

## Training error and test error

**Generalization** is a model's ability to answer well on new examples. It is measured on data the model did not see while learning. The accuracy on the training data only says how well the model fits what it already knows.

kNN on the standardized log of lesson 7.1:

| *k* | 1 | 3 | 15 | 51 | 101 |
|---|---|---|---|---|---|
| accuracy on the training log | 100% | 95.2% | 92.6% | 91.0% | 89.9% |
| accuracy on the test robots | 89.7% | 92.0% | 92.1% | 91.0% | 89.9% |

With *k* = 1 the model **overfits**: it fits the training data perfectly, accidental details included, and does worse on new robots than it could. With a very large *k* it **underfits**: so many neighbours vote that the model approaches the rule "always the most common label" and misses even what the data really contain. With *k* = *n* it would always answer `wait`.

So *k* controls the **complexity** of the model. A small *k* gives a ragged decision boundary that adapts to single robots (experiment 2 of lesson 7.1). A large *k* gives a smooth boundary that loses small groups. The best test result lies in between, and the gap between the training and test accuracy tells how much the model overfits.

## What spoils generalization

- **Wrong labels.** If a mechanic got every eighth robot wrong (in the experiment we change 243 labels, 12% of the log, to random ones), 1-NN repeats every mistake: an island of wrong answers forms around each mislabelled robot. The accuracy of 1-NN falls from 89.7% to 79.7%, while kNN with *k* = 15 loses little (91.7%), because a single mistake is outvoted.
- **Features without meaning.** Four extra "measurements" that are pure noise add to every distance. The neighbours become random: at *k* = 15 the accuracy drops from 92.1% to 90.9%. kNN cannot decide by itself that a feature says nothing.
- **Too little data.** With 50 training robots, kNN with *k* = 15 almost always answers `wait` (it recognizes 0.6% of the broken robots), because the log holds only 8 broken robots on average, and there are 15 neighbours. With more data both the accuracy and the *k* worth choosing grow (the learning curve, experiment 3).

## Validation

To choose *k* we need data the model did not see while learning but that are not the test set. The simplest way is to set aside part of the training data as a **validation set**: learn on the rest, compare different *k* on the validation set, and open the test set once, at the very end, for the chosen *k*.

The result on a single validation set depends on which robots ended up in it. ***k*-fold cross-validation** uses the data better. It splits the training data into *K* folds (we write *K* for the number of folds so as not to confuse it with the *k* of neighbours). Each fold is the validation set once, and the other *K* − 1 folds are the training data then. The result is the mean accuracy over these *K* tries. So every robot is checked exactly once, always by a model that has not seen it.

```mermaid
flowchart LR
    subgraph p1["split 1"]
        direction TB
        a1["fold 1: validation"]
        b1["folds 2–5: training"]
    end
    subgraph p2["split 2"]
        direction TB
        a2["fold 2: validation"]
        b2["folds 1, 3–5: training"]
    end
    subgraph p5["split 5"]
        direction TB
        a5["fold 5: validation"]
        b5["folds 1–4: training"]
    end
    p1 --> p2 -.-> p5
```

### Pseudocode

```
function K-FOLD-SPLITS(n, K):
    if K < 2 or K > n: raise an error
    for j = 0, …, K − 1:
        validation ← the indices from ⌊j · n / K⌋ to ⌊(j + 1) · n / K⌋ − 1
        training ← all the other indices
    return the list of pairs (training, validation)

function CROSS-VALIDATE(examples, splits, k, knn):
    for each split (training, validation):
        part ← the examples with the training indices, in their order
        answers ← knn(part, features, k) for each validation example
        scores ← scores + [the accuracy of the answers on the validation examples]
    return the mean of the scores

function CHOOSE-K(examples, splits, list of k, knn):
    return the k with the largest CROSS-VALIDATE (on a tie the first of the list)
```

The folds are consecutive blocks of indices. Our log is stored in random order, because each robot was drawn independently. Real data are often ordered (by date, for example), so they have to be shuffled before splitting.

On the training log, five-fold cross-validation gives a mean accuracy of 0.892 for *k* = 1, 0.914 for *k* = 5, 0.919 for *k* = 15 and 0.903 for *k* = 51. So it chooses *k* = 15. Only now do we open the test set: 92.1%. This time the number is a fair grade, because the test set took no part in the choice. The test curves of lesson 7.1 and of experiments 1–3 of this lesson only illustrate the phenomena. In a real project they would be validation curves.

One simplification: in this lesson we standardize the whole training log before splitting it into folds, so the means and deviations also "see" the validation robots. That is a small information leak. In the strict version the statistics are computed in each split separately, from the training part only. With 1600 robots in the training part the difference is negligible, but with small data it can show.

## The confusion matrix

Accuracy is a single number. A **confusion matrix** shows what the model mixes up with what: the row is the true label, the column the predicted one, and the cell holds the number of robots. The right answers lie on the diagonal. The matrix shows at once that kNN with *k* = 15 most often takes an overloaded robot for a healthy one (36 times out of 102), and that it recognizes none of the 6 test robots with `full_service`.

## The technician's rules against a model from data

The technician wrote four observations with thresholds and six rules in the format of lesson 5.2 (the file `data/robots/technician.txt`):

```
voltage_low: voltage < 24.3
charging_long: charge_minutes > 85
motor_hot: motor_temp > 56
robot_slow: speed < 1.45

voltage_low => replace_battery
charging_long => repair_charger
motor_hot & robot_slow => reduce_load
replace_battery & repair_charger => full_service
replace_battery & reduce_load => full_service
repair_charger & reduce_load => full_service
```

The observations that hold for a robot go into the forward chaining of lesson 5.2. The technician's repair is the first one concluded from the list `full_service`, `replace_battery`, `repair_charger`, `reduce_load`, or `wait` if none is concluded. On the test robots:

| | The technician's rules | kNN, *k* = 15 |
|---|---|---|
| accuracy | 88.7% | 92.1% |
| broken robots recognized | 51.9% | 58.6% |
| healthy robots sent for a repair | 35 of 838 | 12 of 838 |
| `repair_charger` recognized | 11 of 15 | 8 of 15 |
| `reduce_load` recognized | 47 of 102 | 66 of 102 |
| `full_service` recognized | 5 of 6 | 0 of 6 |

The model from data wins overall and on overloads, where the technician's thresholds are too strict. The rules win on rare faults: the log has only 17 robots with `full_service`, so they almost never form the majority of 15 neighbours, while the technician simply wrote that two faults at once mean a full service. Then there is what the table does not measure:

- **explanation:** the rules say "voltage 24.0 V < 24.3 V, so `voltage_low`, so replace the battery". kNN can only show the neighbours;
- **maintenance:** when the fleet changes, a person has to fix the rules, while the model only needs to learn from a new log, provided someone collects and checks it;
- **responsibility:** the author of the rules answers for them and can defend them. Whoever deployed the model answers for it, and they have to check what data it learned from.

In practice the two approaches are often combined: the model suggests, and rules guard the cases where a mistake costs most.

### Another warehouse

Every evaluation on a test set assumes that new robots are like those in the log. In another warehouse, with heavier loads or in a warmer hall, motors may run a few degrees warmer. The same "hot" robot means something else there, and kNN does not know it. The technician's rules have the same problem, except that the threshold is visible in the file. Before using a model in a new place, it has to be checked on data from that place.

## Limitations

- **An evaluation is an estimate too.** 92.1% on 1000 robots is the result of one sample. Another 1000 robots would give a slightly different number.
- **Validation costs.** *K*-fold cross-validation trains and checks the model *K* times for every candidate. For kNN that is *K* times more distances.
- **Accuracy is not everything.** Mistakes have different costs: a missed fault costs a robot's shift, an unnecessary repair a few minutes. Lesson 6.3 shows how to count that.
- **Data from a model.** Our robots were drawn from a fault model, and we added the wrong labels and useless features on purpose. In a real log nobody knows how many mistakes there are.

## Trace it by hand

### Worked example: ten robots

Ten robots with their true and predicted labels:

<!-- generated:confusion-table example=evaluation_worked lang=en -->
| Robot | True label | Predicted label |
|---|---|---|
| 1 | `wait` | `wait` |
| 2 | `replace_battery` | `replace_battery` |
| 3 | `wait` | `wait` |
| 4 | `reduce_load` | `wait` |
| 5 | `wait` | `reduce_load` |
| 6 | `wait` | `wait` |
| 7 | `reduce_load` | `reduce_load` |
| 8 | `wait` | `wait` |
| 9 | `repair_charger` | `wait` |
| 10 | `wait` | `wait` |

Confusion matrix: a row is the true label, a column the predicted one.

| | `wait` | `replace_battery` | `repair_charger` | `reduce_load` |
|---|---|---|---|---|
| `wait` | 5 | 0 | 0 | 1 |
| `replace_battery` | 0 | 1 | 0 | 0 |
| `repair_charger` | 1 | 0 | 0 | 0 |
| `reduce_load` | 1 | 0 | 0 | 1 |

- Accuracy: 7 of 10 robots, 7 / 10 = 0.7.
- Accuracy on broken robots: 2 of 4, 2 / 4 = 0.5.
- Broken robots taken for healthy (predicted `wait`): 2.
- The answer “always `wait`”: 6 of 10, 6 / 10 = 0.6.
<!-- /generated -->

The model looks decent (70%), but "always `wait`" gets 60%, and of the four broken robots the model recognized two. It missed an overload (robot 4) and a broken charger (robot 9), and sent one healthy robot to reduce its load (robot 5).

### Worked example: choosing *k*

The accuracy on the validation fold of each of three splits, for four values of *k*:

<!-- generated:cv-table example=cv_worked lang=en -->
Validation accuracy in each split (example numbers for practice):

| *k* | Split 1 | Split 2 | Split 3 | Mean |
|---|---|---|---|---|
| 1 | 0.88 | 0.86 | 0.87 | 0.87 |
| 5 | 0.9 | 0.91 | 0.89 | 0.9 |
| 15 | 0.92 | 0.9 | 0.91 | 0.91 |
| 51 | 0.89 | 0.9 | 0.88 | 0.89 |

The highest mean: *k* = 15, (0.92 + 0.9 + 0.91) / 3 = 0.91.
<!-- /generated -->

We choose *k* = 15. Only for it do we compute the accuracy on the test set.

### Your turn

Twelve robots:

<!-- generated:confusion-table example=evaluation_exercise lang=en show=inputs -->
| Robot | True label | Predicted label |
|---|---|---|
| 1 | `wait` | `wait` |
| 2 | `wait` | `wait` |
| 3 | `reduce_load` | `wait` |
| 4 | `wait` | `wait` |
| 5 | `replace_battery` | `replace_battery` |
| 6 | `wait` | `reduce_load` |
| 7 | `reduce_load` | `reduce_load` |
| 8 | `wait` | `wait` |
| 9 | `wait` | `wait` |
| 10 | `repair_charger` | `wait` |
| 11 | `wait` | `wait` |
| 12 | `reduce_load` | `wait` |
<!-- /generated -->

And a cross-validation table:

<!-- generated:cv-table example=cv_exercise lang=en show=inputs -->
Validation accuracy in each split (example numbers for practice):

| *k* | Split 1 | Split 2 | Split 3 |
|---|---|---|---|
| 1 | 0.86 | 0.9 | 0.88 |
| 3 | 0.91 | 0.89 | 0.92 |
| 9 | 0.93 | 0.9 | 0.91 |
| 25 | 0.92 | 0.91 | 0.9 |
<!-- /generated -->

Fill in `task.py`:

- `ACCURACY`: the accuracy on the twelve robots;
- `ACCURACY_ON_BROKEN`: the accuracy on the robots whose true label is not `wait`;
- `MISSED_BROKEN`: the number of broken robots for which the model predicted `wait`;
- `ALWAYS_WAIT`: the accuracy of the answer "always `wait`" on the same robots;
- `BEST_K` and `BEST_MEAN`: the *k* with the highest mean validation accuracy, and that mean.

## Properties

| | *K*-fold cross-validation |
|---|---|
| Result | the mean accuracy on *K* validation folds |
| Every example | checked exactly once, by a model that has not seen it |
| Cost | *K* trainings and checks for every candidate |
| The test set | takes no part; it is opened once, for the chosen model |
| Ties | the first *k* of the list wins |

## Common mistakes

1. **A count instead of a share.** `accuracy` returns the number of right answers, not their share.
2. **Rows and columns swapped.** `confusion_matrix` puts the predicted label in the row and the true one in the column. The matrix looks similar, but the row "broken charger" now says something else.
3. **The remainder left out.** `k_fold_splits` gives each fold exactly ⌊*n* / *K*⌋ indices. When *n* is not divisible by *K*, the last robots never get validated.
4. **Overlapping folds.** The validation folds share indices, so some robots are checked twice and the mean is not a mean over all robots.
5. **Validating on what the model learned from.** `cross_validate` gives the model all examples, the validation ones too. 1-NN then finds each robot in itself and scores 100%.
6. **The last of equal *k*.** `choose_k` compares with `>=`, so on a tie the last of the equal *k* wins, not the first.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. Round the shares and the mean to three decimal places and write them with a decimal point, and write the number of robots and *k* as integers. The tests accept an error of up to 0.002.

### Part B: implementation

Implement five functions in `task.py`, following the pseudocode:

- `accuracy(predicted, actual)`: the share of positions where the prediction equals the true label. With lists of different lengths or empty lists it raises `ValueError`;
- `confusion_matrix(predicted, actual, labels)`: a dict `matrix[true][predicted]` with rows and columns in the order of `labels` and zeros where no robot fell. A label outside `labels` gives `ValueError`;
- `k_fold_splits(n, folds)`: a list of `folds` pairs (training indices, validation indices). The validation folds do not overlap, cover all indices and differ in size by at most 1, and both lists are increasing. With `folds` < 2 or `folds` > *n* it raises `ValueError`;
- `cross_validate(examples, splits, k, knn)`: the mean over the splits of the accuracy on the validation examples, when `knn` knows only the training examples of that split;
- `choose_k(examples, splits, ks, knn)`: the *k* of `ks` with the largest `cross_validate`, on a tie the first.

`knn` is a function `knn(examples, features, k)` that returns a label, e.g. `knn_classify` of lesson 7.1. The tests and the notebook pass it as an argument, so `task.py` imports nothing. No function changes its arguments.

The tests check:

- `accuracy` on examples, and the error for bad lists;
- `confusion_matrix` in two orders of labels, with a label nobody got, the sum of the diagonal, and the error for an unknown label;
- `k_fold_splits` for *n* = 10, 11, 12 and 23 and 2–5 folds: coverage, no overlap, sizes and order, and the error for a bad number of folds;
- `cross_validate` on 60 standardized robots of the log, with folds of equal size, against the reference;
- that `cross_validate` gives `knn` only the training examples of each split, in their order, and the right *k*;
- `choose_k` against the reference, and a tie;
- that the functions do not change their arguments.

`task.py` does not import `introai.learning.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/07_machine_learning/02_generalization
```

Start with `accuracy` and `confusion_matrix`, then write `k_fold_splits`, and finally `cross_validate` and `choose_k`.

### Acceptance criteria

- All of the lesson's tests pass.
- You can explain why the accuracy on the training data does not tell how the model will do on new robots.
- You can explain why *k* is chosen by validation and not on the test set.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **How you split.** Consecutive blocks and dealing out the indices in turn (index *i* to fold *i* mod *K*) both meet every condition. The tests accept both.
- **The mean of folds against one pooled accuracy.** With folds of different sizes, the mean of the folds' accuracies differs slightly from the accuracy computed on all robots at once. The tests of `cross_validate` use folds of equal size, so both ways pass. The pseudocode takes the mean of the folds.
- **Shuffling and standardizing in each fold.** The tests do not check whether the data were shuffled or whether the statistics were computed in each split separately.
- **Understanding.** Passing tests do not prove that you can explain how overfitting differs from bad luck in one split.
- **Ways around the import ban.** The test detects a plain import of `introai.learning.reference`, not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. The accuracy on the training log and on the test robots against *k*.
2. Wrong labels and features without meaning.
3. The learning curve: from 50 to 2000 training robots.
4. Choosing *k* by cross-validation with your functions, then a single evaluation on the test set.
5. The technician's rules against kNN: accuracy, confusion matrices and an explanation for one robot.
6. Your turn: change one of the technician's thresholds.

## Review questions

1. kNN with *k* = 1 has an accuracy of 100% on the training log and 89.7% on the test robots. Where does the 100% come from? What would happen if someone advertised the model with that number?
2. Someone tried eight values of *k* on the test set and reports the best accuracy, 92.1%, as the model's grade. What is wrong? How do you choose *k* and evaluate the model fairly?
3. After 12% of the labels are changed to random ones, the accuracy of 1-NN falls from 89.7% to 79.7%, and that of kNN with *k* = 15 only to 91.7%. Why does a larger *k* cope better with wrong labels? Is a large *k* always worth it?
4. The technician's rules have an accuracy of 88.7% and recognize 5 of 6 robots with `full_service`. kNN with *k* = 15 has 92.1% and recognizes none of them. Which would you use in the service, and why? What do you take into account besides accuracy?
5. A model learned from the log of one warehouse goes to a warehouse where motors run 5 °C warmer on average. What may happen to kNN's answers, and to the technician's rules? How would you detect it before deployment?

## If you get stuck

<details>
<summary>Hint 1: accuracy and confusion_matrix</summary>

`accuracy`: check the lengths first. Count the positions where `p == a` in `zip(predicted, actual)` and divide by `len(actual)`. `confusion_matrix`: build `{true: {predicted: 0 for predicted in labels} for true in labels}`, then add 1 to `matrix[true][predicted]` for each pair. A label outside the dict shows up with `not in`.

</details>

<details>
<summary>Hint 2: k_fold_splits</summary>

For `j` from 0 to `folds − 1`: `start = j * n // folds`, `end = (j + 1) * n // folds`. The validation is `list(range(start, end))`, and the training is `list(range(start)) + list(range(end, n))`. The last fold ends at `n`, so nothing is lost.

</details>

<details>
<summary>Hint 3: cross_validate and choose_k</summary>

In `cross_validate`, for each split build `part = [examples[i] for i in training]`, guess the label of each validation robot with `knn(part, examples[i][0], k)`, compute the accuracy with your `accuracy` and append it to a list. Return the mean of the list. In `choose_k`, compute `cross_validate` for each `k` in turn and change your choice only for a strictly larger result.

</details>

## What to remember

- A model is evaluated on data it has not seen. The accuracy on the training data only says how well it fits.
- A small *k* overfits kNN and a very large one underfits it. The best *k* depends on the noise in the labels, on the features and on the amount of data.
- Parameters are chosen by validation (preferably cross-validation), and the test set is opened once, at the end.
- Rules written by hand and models from data have different strengths: the model is usually more accurate, while rules can explain themselves and cope with cases the data hardly contain.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/07_machine_learning/02_generalization/](../../../solutions/07_machine_learning/02_generalization/).
- Next lesson: [7.3 The perceptron and a small neural network](../03_perceptron/README.md). A model that learns a few weights instead of remembering the whole log.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, section 19.4 (model selection, cross-validation, overfitting).
- T. Hastie, R. Tibshirani, J. Friedman, *The Elements of Statistical Learning*, 2nd ed., Springer, 2009, chapter 7 (model assessment and selection).
- R. Kohavi, "A study of cross-validation and bootstrap for accuracy estimation and model selection", *Proceedings of IJCAI-95*, 1995, pp. 1137–1145.
