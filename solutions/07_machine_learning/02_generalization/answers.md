**English** | [Polski](answers.pl.md)

# Lesson 7.2 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/07_machine_learning/02_generalization/README.md).

## Part A

```python
ACCURACY = 0.667
ACCURACY_ON_BROKEN = 0.400
MISSED_BROKEN = 3
ALWAYS_WAIT = 0.583
BEST_K = 9
BEST_MEAN = 0.913
```

<!-- generated:confusion-table example=evaluation_exercise lang=en -->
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

Confusion matrix: a row is the true label, a column the predicted one.

| | `wait` | `replace_battery` | `repair_charger` | `reduce_load` |
|---|---|---|---|---|
| `wait` | 6 | 0 | 0 | 1 |
| `replace_battery` | 0 | 1 | 0 | 0 |
| `repair_charger` | 1 | 0 | 0 | 0 |
| `reduce_load` | 2 | 0 | 0 | 1 |

- Accuracy: 8 of 12 robots, 8 / 12 ≈ 0.667.
- Accuracy on broken robots: 2 of 5, 2 / 5 = 0.4.
- Broken robots taken for healthy (predicted `wait`): 3.
- The answer “always `wait`”: 7 of 12, 7 / 12 ≈ 0.583.
<!-- /generated -->

The model got 8 of the 12 robots right. The broken robots are 3, 5, 7, 10 and 12: it recognized two of them (5 and 7) and took three for healthy. The rule "always `wait`" gets the 7 healthy robots of 12 right, not much less than the model, which on top of that sent one healthy robot (6) to reduce its load.

<!-- generated:cv-table example=cv_exercise lang=en -->
Validation accuracy in each split (example numbers for practice):

| *k* | Split 1 | Split 2 | Split 3 | Mean |
|---|---|---|---|---|
| 1 | 0.86 | 0.9 | 0.88 | 0.88 |
| 3 | 0.91 | 0.89 | 0.92 | ≈ 0.9067 |
| 9 | 0.93 | 0.9 | 0.91 | ≈ 0.9133 |
| 25 | 0.92 | 0.91 | 0.9 | 0.91 |

The highest mean: *k* = 9, (0.93 + 0.9 + 0.91) / 3 ≈ 0.913.
<!-- /generated -->

*k* = 9 beats *k* = 25 by 0.003, less than one robot in a hundred. Another split could reverse the order. Such a difference suggests that any *k* from 9 to 25 is about as good, rather than that 9 is the best.

## Part B

The reference solution follows the lesson's pseudocode. `k_fold_splits` gives consecutive blocks of indices and computes the boundaries with `j * n // folds`, so the last fold ends exactly at *n*. `cross_validate` builds the training part from the split's indices in their order and takes the mean of the folds' accuracies. `choose_k` changes its choice only for a strictly larger result.

Alternatives:

- [k_fold_round_robin.py](alternatives/k_fold_round_robin.py) deals the indices out in turn: index *i* goes to fold *i* mod *K*. The folds are not blocks, but they meet every condition of the task;
- [confusion_with_counter.py](alternatives/confusion_with_counter.py) counts the (true, predicted) pairs with `collections.Counter`, then fills a table of every pair of labels.

## Review questions

### 1. Where the 100% comes from

Every robot of the training log is its own nearest neighbour, at distance 0. So 1-NN returns its own label: instead of testing knowledge, it tests memory. The number says nothing about new robots, on which 1-NN gets 89.7%. Whoever advertises a model with its accuracy on the training data promises more than the model will deliver.

A good answer includes:

- that the model with *k* = 1 remembers the training data, and every robot finds itself;
- that only the result on data the model has not seen speaks about generalization.

### 2. *k* chosen on the test set

The test set was used for the choice, so it is no longer an independent check. The best of eight results is inflated: it is good partly because the *k* is good, and partly because these 1000 robots happen to favour it. A fair choice of *k* uses validation on the training data (a validation set or cross-validation), and the test set is opened once, for the chosen *k*. In experiment 4 cross-validation chooses *k* = 15 and the test result is 92.1%. It is the same number as with the choice on the test set, but now it is fair, because the choice did not depend on the test set.

A good answer includes:

- that choosing on the test set inflates the grade;
- validation (or cross-validation) for the choice, and one evaluation on the test set at the end.

### 3. Wrong labels

1-NN answers with the label of a single robot, so each wrong label creates a region of wrong answers around itself. With *k* = 15 the majority of fifteen neighbours decides, and a single mistake is outvoted. A large *k* is not always worth it: at *k* = 101 the accuracy drops to 89.8% with wrong labels and to 89.9% without them, because the model underfits and loses rare faults. A good *k* depends on how much noise the data contain, and it has to be chosen by validation.

A good answer includes:

- that a larger *k* averages the labels of many neighbours and outvotes single mistakes;
- that too large a *k* underfits, so *k* is chosen by validation.

### 4. The technician or kNN

There is no single right answer; the reasoning counts. kNN is more accurate overall (92.1% against 88.7%), recognizes overloads better (66 against 47 of 102) and sends healthy robots for a repair less often (12 against 35). The technician's rules do better on rare faults (5 of 6 robots with `full_service`, 11 of 15 broken chargers), can explain an answer, and are easy to check. A sensible way out combines both: kNN suggests, and the rule "two faults at once mean a full service" or a human review guards the cases where a mistake costs most. The costs of mistakes (lesson 6.3) count too, as do who will maintain the rules or the model and who is responsible for the decision.

A good answer includes:

- a comparison not only of accuracy but also of rare faults or the costs of mistakes;
- explainability, maintenance or responsibility.

### 5. A warmer warehouse

Both approaches assume that a temperature means the same as in the log. kNN standardizes new robots with the old log's statistics, so a healthy robot 5 °C warmer looks closer to the overloaded ones. The rule `motor_temp > 56` starts firing for healthy motors too. I checked this on the test robots with the temperature raised by 5 °C. kNN sends 35 healthy robots for a repair instead of 12, and the technician's rules 70 instead of 35. The accuracy drops from 92.1% to 91.2% and from 88.7% to 86.7%. Such a shift can be seen before wrong repairs appear: it is enough to compare the distributions of the measurements in the new warehouse with the log. Then the model has to be checked on a sample of robots from the new warehouse whose repair is confirmed, and retrained or the thresholds moved if needed.

A good answer includes:

- that the distribution of the data changes, and neither the model nor the rules know it;
- comparing the distributions of the measurements, or a check on data from the new place before deployment.

## Notebook measurements

Reference version, the same computer as for the earlier lessons.

| Measurement | Result |
|---|---|
| Experiment 1, *k* = 1 / 3 / 15 / 51 / 101, training log | 100% / 95.2% / 92.6% / 91.0% / 89.9% |
| Experiment 1, the same, test robots | 89.7% / 92.0% / 92.1% / 91.0% / 89.9% |
| Experiment 2, labels changed | 243 of 2000 |
| Experiment 2, wrong labels, *k* = 1 / 15 / 101 | 79.7% / 91.7% / 89.8% |
| Experiment 2, four noise features, *k* = 1 / 5 / 15 / 101 | 88.7% / 91.4% / 90.9% / 87.7% |
| Experiment 3, 50 training robots, *k* = 1 / 15 | 87.3% / 83.9%; on broken 41.9% / 0.6% |
| Experiment 3, 200 robots | 89.0% / 89.1%; on broken 55.7% / 35.0% |
| Experiment 3, 2000 robots | 89.7% / 92.1%; on broken 63.6% / 58.6% |
| Experiment 4, 600 robots, 5 folds, *k* = 1 / 5 / 15 | 0.893 / 0.913 / 0.912; `choose_k` chooses 9 |
| Experiment 4, 2000 robots, *k* = 1 / 5 / 9 / 15 / 51 | 0.892 / 0.914 / 0.9165 / 0.919 / 0.903; chosen *k* = 15 |
| Experiment 4, the chosen *k* on the test robots | 92.1%; on broken 58.6% |
| Experiment 5, the technician | 88.7%; on broken 51.9%; 35 healthy robots sent for a repair |
| Experiment 5, kNN, *k* = 15 | 92.1%; on broken 58.6%; 12 healthy robots sent for a repair |
| Experiment 6, threshold `motor_temp > 53`, training log | 87.9%; overloads recognized 145 of 203; 120 of 1668 healthy robots sent for a repair |
| Notebook running time | about 13 s per language |

With 600 robots, validation chooses *k* = 9, and with 2000 robots *k* = 15. With more data more neighbours pay off, as the learning curve of experiment 3 shows. In experiment 6 a lower temperature threshold catches more overloads but sends many more healthy robots for a repair, so the accuracy drops. With the original threshold of 56 °C the technician's rules get 89.1% on the training log, recognize 126 of 203 overloads and send 79 healthy robots for a repair.
