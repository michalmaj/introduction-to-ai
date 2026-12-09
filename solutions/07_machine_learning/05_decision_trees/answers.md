**English** | [Polski](answers.pl.md)

# Lesson 7.5 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/07_machine_learning/05_decision_trees/README.md).

## Part A

```python
ENTROPY_ROOT = 1.5
GAIN_TEMP = 0.549
GAIN_VOLTAGE = 0.811
BEST_FEATURE = "voltage"
```

<!-- generated:split-table example=split_exercise lang=en -->
| Robot | `motor_temp` | `voltage` | Label |
|---|---|---|---|
| 1 | 45 | 25.2 | `wait` |
| 2 | 62 | 25 | `reduce_load` |
| 3 | 48 | 24 | `replace_battery` |
| 4 | 64 | 25.1 | `reduce_load` |
| 5 | 44 | 25.3 | `wait` |
| 6 | 50 | 24.1 | `replace_battery` |
| 7 | 47 | 25 | `wait` |
| 8 | 63 | 24.9 | `wait` |

Splits to compare: `motor_temp` ≤ 56 and `voltage` ≤ 24.5.

The node holds 8 robots: `wait` 4, `reduce_load` 2, `replace_battery` 2. H = −(4/8 · log₂ 4/8 + 2/8 · log₂ 2/8 + 2/8 · log₂ 2/8) = 1.5.

| Split | Left side (≤) | H left | Right side (>) | H right | Weighted mean | Gain |
|---|---|---|---|---|---|---|
| `motor_temp` ≤ 56 | `wait` 3, `replace_battery` 2 | ≈ 0.971 | `reduce_load` 2, `wait` 1 | ≈ 0.9183 | 5/8 · 0.971 + 3/8 · 0.9183 ≈ 0.9512 | ≈ 0.5488 |
| `voltage` ≤ 24.5 | `replace_battery` 2 | 0 | `wait` 4, `reduce_load` 2 | ≈ 0.9183 | 2/8 · 0 + 6/8 · 0.9183 ≈ 0.6887 | ≈ 0.8113 |

The larger gain: the split `voltage` ≤ 24.5.
<!-- /generated -->

Half of the robots have `wait`, and a quarter each have `reduce_load` and `replace_battery`, so the entropy is 0.5 · 1 + 2 · 0.25 · 2 = 1.5 bits. The question about voltage cleanly singles out both robots with a worn battery, and only `wait` and `reduce_load` remain in the other part. The question about temperature leaves both parts mixed: on the left the batteries with `wait`, and on the right robot 8 (63 °C, `wait`) lands with the two overloaded ones. That is why voltage wins, 0.811 against 0.549.

## Part B

The reference solution follows the lesson's pseudocode. `entropy` counts the labels in a dictionary. `information_gain` builds the label lists of both sides. `best_split` takes the sorted set of values of each measurement and tries the midpoints between neighbours, replacing the best triple only for a strictly larger gain. `build_tree` checks the leaf conditions first, and the helper `majority` finds the most common label by walking through the labels in the order of the examples.

Alternatives:

- [entropy_with_counter.py](alternatives/entropy_with_counter.py) counts the labels with `collections.Counter`;
- [best_split_by_sorting.py](alternatives/best_split_by_sorting.py) sorts the examples by a measurement and moves them one by one from the right side to the left, updating the label counts, instead of recomputing the entropy for every threshold.

## Review questions

### 1. The log's low entropy

83% of the robots have `wait`, and the other four repairs share the remaining 17%. The label is therefore easy to guess: most often it is `wait`, and the entropy, the average number of yes-or-no questions needed to learn the label, is low, 0.888 bits. If all five repairs were equally common, the entropy would be the largest possible for five labels: log₂ 5 ≈ 2.32 bits.

A good answer includes:

- that entropy depends on the labels' shares, not on how many labels there are, and the dominance of `wait` lowers it;
- log₂ 5 ≈ 2.32 bits for five equal shares.

### 2. A split into two `wait` leaves

This node holds 226 robots: 215 `wait`, 7 `replace_battery` and 4 `reduce_load`. The question `speed <= 1.385` sends 37 robots to the left, among them 9 of the 11 broken ones, and 189 robots to the right, of which only 2 are broken. The majority on both sides has `wait`, so the leaves are the same, but the labels are less mixed after the split: the weighted entropy drops from 0.327 to 0.247 bits, and the gain is 0.080 bits. The algorithm looks at the gain, not at whether the answer changes. With a larger depth the left group, where one robot in four is broken, could be split further.

A good answer includes:

- that the gain measures how well the labels are put in order, not a change of the majority;
- that the split gathers the faults on one side, which can help deeper down.

### 3. The full tree against the tree of depth 6

The full tree splits the robots until every leaf is pure, so it also singles out robots with noisy measurements and unusual cases. On the training log it is 100% right, but those narrow leaves say nothing about new robots, and the test accuracy drops to 89.5%. The tree of depth 6 has 44 leaves instead of 182 and describes only the patterns that repeat. The depth is chosen fairly by validation, like *k* in lesson 7.2: split the training log into a part for learning and a validation part (or use cross-validation), pick the depth with the best validation accuracy, and look at the test robots once, at the end.

A good answer includes:

- overfitting: a deep tree memorizes the noise in the log;
- choosing the depth on a validation set or by cross-validation, not on the test robots.

### 4. The tree, kNN and the technician

The tree gives rules that the technician can read, check and correct. Every answer has a justification: the path from the root to a leaf. kNN only says that similar robots had this repair, and it needs the whole log for every answer. The tree also needs no standardization of the measurements. On the other hand kNN is right slightly more often (92.1% against 91.5%, 12 against 15 healthy robots sent for repair), and neither knows the full service well. A sensible choice is the tree completed with the technician's full-service rule: it stays readable and catches the rare case the data did not teach it. kNN is also a valid choice where only accuracy matters and no explanation is needed.

A good answer includes:

- the tree's readability and checkability against kNN's slightly better accuracy;
- a justified choice, for example the tree with a hand-written rule for the rare case.

### 5. XOR and greedy growing

For the four XOR points every split (`x₁ ≤ 0.5` or `x₂ ≤ 0.5`) gives two parts with one label 0 and one label 1 each. The entropy of each part is 1 bit, the same as the whole, so the gain is 0. `best_split` returns `None`, and `build_tree` with any depth limit returns a single leaf: on the 2 : 2 tie, with the label that appears first in the data. Yet a tree of depth 2 separates XOR perfectly if the first question is chosen despite its zero gain. Greedy growing looks only one step ahead and does not see that a question with no gain now allows good questions later.

A good answer includes:

- that every single split has a gain of 0, so the result is a single leaf;
- that greediness does not see a split's benefit that shows only deeper down.

## Measurements from the notebook

The reference version, the same computer as for the previous lessons.

| Measurement | Result |
|---|---|
| Data | 2000 training robots (1668 `wait`, 203 `reduce_load`, 87 `replace_battery`, 25 `repair_charger`, 17 `full_service`), 1000 test robots (838 `wait`) |
| Entropy of the labels | 300 robots: 0.9013 bits; the whole log: 0.8876 bits |
| Experiment 1, first question (300 robots) | `motor_temp <= 54.85`, gain 0.2317 bits; the depth-3 tree is the same as from `fast_build_tree` |
| Experiment 2, depth 1 / 2 / 3 / 4 / 5 / 6 | leaves 2 / 4 / 8 / 14 / 26 / 44; training 88.4 / 88.9 / 91.5 / 91.8 / 93.1 / 94.3%; test 88.0 / 87.1 / 88.9 / 88.9 / 90.8 / 91.5%; broken 32.1 / 22.2 / 38.3 / 40.1 / 53.1 / 56.8% |
| Experiment 2, depth 8 / 10 / 15 / 30 | leaves 93 / 136 / 180 / 182; training 96.2 / 98.0 / 99.9 / 100.0%; test 91.1 / 90.0 / 89.6 / 89.5%; broken 64.8 / 63.6 / 64.8 / 64.8% |
| Experiment 3, the depth-3 tree from the whole log | 4 rules; forward chaining gives the same repair as the tree for every test robot |
| Experiment 4, tree of depth 6 | accuracy 91.5%, broken 56.8%, 15 healthy sent, `full_service` 1 of 6 |
| Experiment 4, technician | accuracy 88.7%, broken 51.9%, 35 healthy sent, `full_service` 5 of 6 |
| Experiment 4, kNN, *k* = 15 | accuracy 92.1%, broken 58.6%, 12 healthy sent, `full_service` 0 of 6 |
| Experiment 5, without `motor_temp`, depth 4 | accuracy 88.8%, broken 50.0%, 31 healthy sent |
| Notebook running time | about 12 s per language version |

The result of experiment 5 may surprise you. Without the motor temperature the tree of depth 4 is almost as accurate as with all the measurements (88.8% against 88.9%), and it even recognizes more broken robots (50.0% against 40.1%). Its first question is then about speed, and questions about charging time in deeper nodes catch 10 of the 15 charger faults, which the tree with the temperature does not recognize at all. In exchange, 31 healthy robots are sent for repair instead of 14. In a shallow tree the choice of measurements mostly decides which faults the few questions are spent on.
