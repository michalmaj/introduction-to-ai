**English** | [Polski](answers.pl.md)

# Lesson 6.6 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/06_uncertainty/06_naive_bayes/README.md).

## Part A

```python
PRIOR_WAIT = 0.400
P_LIGHT_GIVEN_BATTERY = 0.800
P_HOT_GIVEN_WAIT = 0.333
FIRST = "replace_battery"
SECOND = "reduce_load"
```

<!-- generated:nb-table example=nb_exercise lang=en -->
Training robots:

| Robot | `light` | `hot` | Label |
|---|---|---|---|
| 1 | T | F | `replace_battery` |
| 2 | F | T | `reduce_load` |
| 3 | F | F | `wait` |
| 4 | T | F | `replace_battery` |
| 5 | F | T | `reduce_load` |
| 6 | F | F | `wait` |
| 7 | T | T | `replace_battery` |
| 8 | F | F | `wait` |
| 9 | F | T | `reduce_load` |
| 10 | F | T | `wait` |

New robots: (`light` = T, `hot` = T) and (`light` = F, `hot` = T).

Laplace smoothing with α = 1: P(symptom | label) = (robots with the symptom + 1) / (robots with the label + 2).

| Label | Robots | P(label) | with `light` | P(`light` \| label) | with `hot` | P(`hot` \| label) |
|---|---|---|---|---|---|---|
| `replace_battery` | 3 | 0.3 | 3 | (3 + 1) / (3 + 2) = 0.8 | 1 | (1 + 1) / (3 + 2) = 0.4 |
| `reduce_load` | 3 | 0.3 | 0 | (0 + 1) / (3 + 2) = 0.2 | 3 | (3 + 1) / (3 + 2) = 0.8 |
| `wait` | 4 | 0.4 | 0 | (0 + 1) / (4 + 2) ≈ 0.1667 | 1 | (1 + 1) / (4 + 2) ≈ 0.3333 |

**New robot 1:** `light` = T, `hot` = T.

| Label | P(label) · symptom factors | Product | P(label \| symptoms) |
|---|---|---|---|
| `replace_battery` | 0.3 · 0.8 · 0.4 | 0.096 | ≈ 0.578 |
| `reduce_load` | 0.3 · 0.2 · 0.8 | 0.048 | ≈ 0.289 |
| `wait` | 0.4 · 0.1667 · 0.3333 | ≈ 0.0222 | ≈ 0.134 |
| Sum | | ≈ 0.1662 | 1 |

The most likely label: `replace_battery`, P ≈ 0.578.

**New robot 2:** `light` = F, `hot` = T. An absent symptom contributes 1 − P(symptom | label).

| Label | P(label) · symptom factors | Product | P(label \| symptoms) |
|---|---|---|---|
| `replace_battery` | 0.3 · (1 − 0.8) · 0.4 | 0.024 | ≈ 0.073 |
| `reduce_load` | 0.3 · (1 − 0.2) · 0.8 | 0.192 | ≈ 0.587 |
| `wait` | 0.4 · (1 − 0.1667) · 0.3333 | ≈ 0.1111 | ≈ 0.34 |
| Sum | | ≈ 0.3271 | 1 |

The most likely label: `reduce_load`, P ≈ 0.587.
<!-- /generated -->

4 of the 10 robots have the label `wait`, so P(`wait`) = 0.4. All 3 robots with `replace_battery` have the light: (3 + 1) / (3 + 2) = 0.8. One of the 4 robots with `wait` has a hot motor: (1 + 1) / (4 + 2) ≈ 0.333. The first new robot has both symptoms. The products are 0.3 · 0.8 · 0.4 = 0.096 for `replace_battery`, 0.3 · 0.2 · 0.8 = 0.048 for `reduce_load` and 0.4 · 0.1667 · 0.3333 ≈ 0.022 for `wait`, so replacing the battery wins. The second robot has a hot motor and no light. The products are 0.3 · 0.2 · 0.4 = 0.024, 0.3 · 0.8 · 0.8 = 0.192 and 0.4 · 0.8333 · 0.3333 ≈ 0.111, so `reduce_load` wins, although `wait` is the more common label.

## Part B

The reference solution follows the lesson's pseudocode. `train` counts in one pass over the data, and a plain dict keeps the order of the labels. `class_posterior` gives a label with a factor of 0 the score −∞, normalizes after subtracting the largest score, and raises a `ValueError` when every score is −∞. `classify` changes its choice only for a strictly larger probability.

Alternatives:

- [train_with_counters.py](alternatives/train_with_counters.py) counts the labels and the (label, symptom) pairs with `collections.Counter`;
- [posterior_with_log_sum_exp.py](alternatives/posterior_with_log_sum_exp.py) computes the logarithm of the sum of all factors (log-sum-exp) and subtracts it from each score. It is the same normalization, written with logarithms.

## Review questions

### 1. Classifier A or B

It depends on the costs of mistakes, not on accuracy alone. Accuracy counts every mistake the same, while for the service an unrecognized broken robot costs a whole shift (200 minutes), and an unnecessary repair only the repair's cost, e.g. 5 minutes for reducing the load. Classifier B is wrong more often, but mostly on healthy robots. If those mistakes are cheap, B can lose fewer minutes than A. A fair comparison is the mean loss per robot, as in experiment 4. There the rule that more often "repairs just in case" loses 9.2 minutes instead of 18.4.

A good answer includes:

- that accuracy treats all mistakes alike;
- that mistakes have different costs and the comparison should take them into account (minutes lost, expected utility).

### 2. α = 0 with few robots

With 10 or 30 robots many (label, symptom) pairs never occur. Without smoothing P(symptom | label) is then 0 or 1, and a new robot with such a symptom (or without it) rules the label out. When every label has at least one such factor, the classifier has no answer. In experiment 2 this happens to 19.7% of the test robots with 10 training robots, and to 7.9% with 30. With 100 or more robots almost every label already has examples with and without each symptom, so the missing answers practically vanish (0.0% after rounding), and the results with α = 0 and α = 1 almost match.

A good answer includes:

- that the zeros come from pairs that did not occur in a small sample;
- that one zero factor rules a label out, and when all are ruled out there is no answer;
- that the problem goes away with plenty of data, and smoothing removes it at once.

### 3. The light and the slow driving

The naive classifier treats the light and the slow driving as two independent pieces of evidence and multiplies their factors. In the network both symptoms often have the same cause, a power fault. When one power fault explains both symptoms, the second symptom adds less than the classifier counts. So the classifier counts the same evidence twice and is overconfident. In experiment 3, with the light and slow driving (TFTF), the classifier with exact numbers from the network gives `replace_battery` the probability 0.785, and the network 0.664. The assumption rarely changes the label, only when labels are close. Even the classifier with exact numbers chooses differently from the network for only two combinations of symptoms: with the light, slow charging and slow driving (TTTF) a battery replacement instead of a charger repair, and with slow charging and slow driving (FTTF) a charger repair instead of waiting. The other differences of the classifier trained on 2000 robots (TTFF and TFTT) disappear with the exact numbers, so they come from too few robots with rare labels, not from the assumption. The classifier with exact numbers gives the same label as the network for 98.7% of the test robots.

A good answer includes:

- that the classifier multiplies both factors as if the symptoms were independent, and counts the common cause twice;
- that this gives overconfident probabilities;
- that the label changes only when labels are close, and some differences in experiment 3 come from the small sample, not from the assumption.

### 4. Subtracting the largest score

exp(*a* − *m*) = exp(*a*) / exp(*m*), so subtracting the same number *m* from every score multiplies all the weights by the same factor. Normalizing cancels that factor, so the distribution does not change. With 600 symptoms of 0.2 the scores are about 600 · log 0.2 ≈ −966. exp(−966) is zero as a `float`, so without the subtraction every weight would be zero, and normalizing would divide 0 by 0. After the subtraction the largest score gives exp(0) = 1, and the others fractions that can be stored.

A good answer includes:

- that the common factor cancels when normalizing;
- that without the subtraction exp of very negative scores gives zeros and a division of 0 by 0.

### 5. Another warehouse

The classifier assumes that new robots have the same distribution of labels and symptoms as the robots in the log. In a warehouse with heavier loads overloads are more common, so the prior of `reduce_load` is too low. A hot motor may also occur in healthy robots, so it means something else. The classifier will then be sure of itself and wrong. Before use it has to be checked on a sample of robots from the new warehouse whose right repair is known, and retrained if needed. The team that deploys the system is responsible for this, together with the new warehouse's service. People should be able to question a suggestion, especially at the start.

A good answer includes:

- a change of distribution: different label frequencies or a different meaning of the symptoms;
- a check on data from the new place before deployment;
- who is responsible, and that people can challenge a suggestion.

## Notebook measurements

Reference version, the same computer as for the earlier lessons.

| Measurement | Result |
|---|---|
| Experiment 1, accuracy on 1000 test robots | naive Bayes 90.6%; always `wait` 84.5% |
| Experiment 1, accuracy on the 155 broken robots | 46.5% |
| Experiment 1, the most common mistakes | `reduce_load` taken for `wait` 46 times, `replace_battery` for `wait` 15 times, `wait` for `replace_battery` 9 times; `repair_charger` never chosen |
| Experiment 2, α = 1: 10 / 30 / 100 / 300 / 1000 / 2000 robots | 86.6% / 88.6% / 89.9% / 90.2% / 90.4% / 90.6% |
| Experiment 2, α = 0 | 75.5% / 82.4% / 89.3% / 90.1% / 90.3% / 90.6% |
| Experiment 2, no answer with α = 0 | 19.7% / 7.9% / 0.0% from 100 robots on (after rounding) |
| Experiment 3, accuracy | naive Bayes 90.6%; with exact numbers from the network 90.5%; the true network 90.0% |
| Experiment 3, the same label as the network | naive Bayes for 97.6% of the robots; with exact numbers for 98.7% |
| Experiment 3, differences from the small sample | the light and slow charging (TTFF): Bayes `replace_battery`, exact numbers and network `repair_charger`; the light, slow driving and a hot motor (TFTT): Bayes `full_service`, exact numbers and network `reduce_load` |
| Experiment 3, differences from the independence assumption | TTTF: Bayes and exact numbers `replace_battery`, network `repair_charger`; FTTF: exact numbers `repair_charger`, Bayes and network `wait` |
| Experiment 4, minutes lost per robot | always `wait` 31.0; the most likely label 18.4; the highest EU under the classifier's distribution 9.2; the same under the network's distribution 9.2 |
| Experiment 4, repairs with the highest EU | `wait` 745, `reduce_load` 172, `replace_battery` 83 |
| Experiment 5, without `motor_hot`, α = 1 | accuracy 90.0%; on broken robots 66.5% |
| Notebook running time | about 12 s per language |

On these 1000 test robots naive Bayes is even slightly more accurate than the true network (90.6% against 90.0%). That is chance in this sample: the most likely label of the true distribution is the best on average, and the difference comes from the 24 robots with rare combinations of symptoms for which the two methods choose differently. In experiment 5 the missing motor temperature changes the kind of mistakes. Without it, every robot that drives slowly without a light gets `reduce_load`. So the classifier recognizes more overloaded robots, but also "repairs" some healthy ones, and the overall accuracy drops slightly. Accuracy alone does not say which of these classifiers is better for the service: the costs have to be computed, as in experiment 4.
