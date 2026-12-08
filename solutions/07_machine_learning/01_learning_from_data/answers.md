**English** | [Polski](answers.pl.md)

# Lesson 7.1 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/07_machine_learning/01_learning_from_data/README.md).

## Part A

```python
NEAREST_RAW = 4
NEAREST_SCALED = 3
SCALED_DISTANCE_TO_3 = 0.583
LABEL_1NN = "replace_battery"
LABEL_3NN = "wait"
```

<!-- generated:knn-table example=knn_exercise lang=en -->
Robots from the log and the new robot:

| Robot | `voltage` | `charge_minutes` | Label |
|---|---|---|---|
| 1 | 25.1 | 64 | `wait` |
| 2 | 24.2 | 88 | `replace_battery` |
| 3 | 24.45 | 61 | `replace_battery` |
| 4 | 25.3 | 67 | `wait` |
| 5 | 24.9 | 98 | `repair_charger` |
| 6 | 25 | 57 | `wait` |
| new | 24.3 | 66 | ? |

Means of the log: `voltage` 25, `charge_minutes` 61. Standard deviations: `voltage` 0.5, `charge_minutes` 10.

Standardizing turns a value *x* into (*x* − mean) / deviation. The new robot: `voltage` (24.3 − 25) / 0.5 = −1.4, `charge_minutes` (66 − 61) / 10 = 0.5.

| Robot | `voltage` standardized | `charge_minutes` standardized | Distance in measurement units | Standardized distance |
|---|---|---|---|---|
| 1 | 0.2 | 0.3 | ≈ 2.1541 | ≈ 1.6125 |
| 2 | −1.6 | 2.7 | ≈ 22.0002 | ≈ 2.2091 |
| 3 | −1.1 | 0 | ≈ 5.0022 | ≈ 0.5831 |
| 4 | 0.6 | 0.6 | ≈ 1.4142 | ≈ 2.0025 |
| 5 | −0.2 | 3.7 | ≈ 32.0056 | ≈ 3.4176 |
| 6 | 0 | −0.4 | ≈ 9.0272 | ≈ 1.6643 |

- In measurement units, the nearest are robots 4, 1, 3. 1-NN: `wait` (robot 4). 3-NN: `wait`, `wait`, `replace_battery`, so `wait`.
- After standardizing, the nearest are robots 3, 1, 6. 1-NN: `replace_battery` (robot 3). 3-NN: `replace_battery`, `wait`, `wait`, so `wait`.
<!-- /generated -->

In measurement units the charging time decides the distance, because it differs by minutes while the voltage differs by tenths of a volt. Robot 4 charges in 67 minutes, almost as long as the new robot (66), so it is the nearest, although its voltage of 25.3 V is healthy. After standardizing, a voltage difference of 1 V is two deviations and counts as much as a difference of 20 minutes of charging. Then the nearest is robot 3 with its low voltage: (24.3 − 25) / 0.5 = −1.4 and (24.45 − 25) / 0.5 = −1.1, a difference of 0.3; the charging time gives (66 − 61) / 10 = 0.5 and (61 − 61) / 10 = 0, a difference of 0.5. The distance is √(0.3² + 0.5²) = √0.34 ≈ 0.583. So 1-NN chooses a battery replacement. The next two neighbours, robots 1 and 6, are healthy, so 3-NN chooses `wait` by two votes to one. The number of neighbours changes the answer just as the units do.

## Part B

The reference solution follows the lesson's pseudocode. `nearest` sorts with `sorted` and a distance key, which is stable and does not change the input list. `knn_classify` counts the votes in a dict, then goes through the neighbours from the closest and returns the first label with the largest number of votes. `feature_stats` divides by *n*.

Alternatives:

- [nearest_with_heapq.py](alternatives/nearest_with_heapq.py) takes the *k* nearest with `heapq.nsmallest`. With a key this works like `sorted(...)[:k]`, so it keeps the order of equal distances, but it does not sort the whole list;
- [knn_with_counter.py](alternatives/knn_with_counter.py) counts the votes with `collections.Counter`. On a tie, `most_common` returns the label counted first, and the neighbours come closest first, so the result is the same.

## Review questions

### 1. Units and statistics

Without standardization, a difference of 35 minutes of charging weighs as much in the distance as a difference of 35 V, so it drowns the voltage difference of about 1 V. kNN then looks almost only at the charging time and the temperature, and hardly sees a worn battery. The statistics come from the training log because it is the model's "knowledge": a new robot has to be described on the same scale as the robots we compare it with. A single robot has no meaningful mean or deviation, and statistics taken from the test set would mean peeking at the data we are to be checked on while learning.

A good answer includes:

- that a feature with a large unit dominates the distance;
- that new robots are standardized with the statistics of the training data.

### 2. A larger *k* and rare faults

Broken robots are few (about 17% of the training log), and each fault on its own is rarer still. Around a broken robot in the space of features there are almost always quite a few healthy robots, because healthy robots fill the whole space. With *k* = 1 a single nearest robot decides, and it is sometimes a robot with the same fault. With *k* = 51, 51 robots vote and the healthy ones outvote the rare fault. The overall accuracy hardly changes, because the mistakes on healthy robots go down (from 44 to 6 of 838) while those on broken robots go up (from 59 to 84 of 162). The total number of mistakes even drops, from 103 to 90.

A good answer includes:

- that the common label wins the vote when there are many neighbours;
- that the overall accuracy depends mostly on the healthy robots and can hide this effect.

### 3. No training phase

kNN pays on every question: to classify one robot it computes the distance to every robot in the log, that is 2000 distances with 2000 robots and 2 million with 2 million, plus a sort. A model that turns the data into a few numbers while learning (like naive Bayes in lesson 6.6 or the perceptron in lesson 7.3) answers in a time that does not depend on the number of examples. kNN also has to store the whole log.

A good answer includes:

- that the cost moves from learning to the question: *n* distances per robot;
- the numbers: 2000 and 2,000,000.

### 4. 92% is not everything

We need to know how the classifier does on broken robots, because mistakes on them cost the most, and the overall accuracy hardly sees them (16% of the robots). A confusion matrix helps: which repairs it mixes up with which. It is worth knowing the costs of mistakes (a robot's downtime, an unnecessary repair), checking the classifier on data from the same warehouse and the same period as the new robots, and knowing who reviews its recommendations.

A good answer includes:

- the accuracy on broken robots, or on each label separately;
- the costs of mistakes, or a check on data similar to those the classifier will work on.

### 5. Wrong labels

With *k* = 1 the answer is the label of a single robot. If that robot has a wrong label, the answer is wrong too, and around each badly labelled robot there is an island of wrong answers. A larger *k* blurs single mistakes, because many neighbours vote (lesson 7.2 measures this directly). The classifier only recommends. The service that deployed it is responsible for the decision; it should check the quality of the log, measure the mistakes and let a mechanic reject a recommendation.

A good answer includes:

- that 1-NN repeats wrong labels, and a larger *k* softens them;
- that the people who use the classifier are responsible, and the data have to be checked.

## Notebook measurements

Reference version, the same computer as for the earlier lessons.

| Measurement | Result |
|---|---|
| Experiment 1, labels in the training log | `wait` 1668, `replace_battery` 87, `repair_charger` 25, `reduce_load` 203, `full_service` 17 |
| Experiment 1, labels in the test log | `wait` 838, `replace_battery` 39, `repair_charger` 15, `reduce_load` 102, `full_service` 6 |
| Experiment 3, *k* = 1 / 3 / 15 / 51 / 101, standardized | 89.7% / 92.0% / 92.1% / 91.0% / 89.9% |
| Experiment 3, the same on broken robots (162) | 63.6% / 60.5% / 58.6% / 48.1% / 38.9% |
| Experiment 3, *k* = 1 / 3 / 15 / 51 / 101, in measurement units | 85.0% / 88.2% / 88.6% / 89.0% / 87.9% |
| Experiment 3, the same on broken robots | 39.5% / 38.9% / 35.8% / 35.2% / 27.2% |
| Experiment 3, "always wait" | 83.8% |
| Experiment 4, possible distances between robots of lesson 6.6 | 0, 1, √2, √3, 2 |
| Experiment 4, test robots whose 5 neighbours are decided by the tie rule | 1000 of 1000 |
| Experiment 5, without `motor_temp`, *k* = 15 | 88.7%; on broken robots 40.1%; most mistakes on `reduce_load` (67) |
| Notebook running time | about 12 s per language |

Without the motor temperature kNN hardly recognizes an overload, because only the speed is left, and robots with a power fault drive slowly too. The overall accuracy drops only a little, because 10% of the robots are overloaded, but on broken robots it drops from 58.6% to 40.1%.
