**English** | [Polski](README.pl.md)

# Lesson 7.1 — Learning from data and kNN

**Core** · Prerequisites: 5.3 Backward chaining and an expert system (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- tell knowledge written by hand from knowledge learned from data, and describe supervised, unsupervised and reinforcement learning;
- name examples, features and labels, and explain why a separate test set is needed;
- implement the *k*-nearest-neighbours method (kNN) from scratch;
- explain why features measured in different units have to be standardized;
- compare a classifier's accuracy with the rule "always wait" and check it separately on broken robots.

## The problem

The expert system of lesson 5.3 recommended repairs because someone wrote its rules: "if the red light is on and charging takes long, the power supply is faulty". Knowledge gained this way has a strength: the system can explain why it recommends something. It also has a weakness that Edward Feigenbaum called the knowledge acquisition bottleneck. The expert has to find the time, put their experience into rules, and fix the rules whenever the fleet changes. Often they cannot even say from which temperature a motor counts as "hot".

What the warehouse service does have is a log. For every robot it handled, it recorded four measurements and the repair that turned out to be right:

| Measurement | Name in the code | Unit |
|---|---|---|
| battery voltage | `voltage` | V |
| time to charge fully | `charge_minutes` | min |
| driving speed with a load | `speed` | m/s |
| motor temperature | `motor_temp` | °C |

The label is one of five repairs: `wait` (the robot is healthy, do nothing), `replace_battery`, `repair_charger`, `reduce_load` (the motor is overloaded) or `full_service` (two faults or more). The training log has 2000 robots and the test log 1000 others. The mean measurements of the robots with each label in the training log:

| Label | Robots | `voltage` | `charge_minutes` | `speed` | `motor_temp` |
|---|---|---|---|---|---|
| `wait` | 1668 | 25.08 | 60.1 | 1.50 | 45.1 |
| `replace_battery` | 87 | 24.05 | 72.5 | 1.34 | 45.6 |
| `repair_charger` | 25 | 24.99 | 95.5 | 1.37 | 45.6 |
| `reduce_load` | 203 | 25.04 | 59.9 | 1.33 | 60.9 |
| `full_service` | 17 | 24.15 | 74.9 | 1.21 | 57.8 |

The means look clear, but single robots scatter: a healthy robot can run warm, and a robot with a worn battery sometimes has a decent voltage. Can such a log teach us to recommend a repair for a new robot?

The robots in the log were drawn from a fault model, so that results can be checked. If you did module 6, it is the diagnostics network of lesson 6.2 and the labels of lesson 6.6. There a robot had four yes-or-no symptoms; here it has four measured numbers.

## Intuition

If a new robot's measurements are very similar to those of robots that needed a new battery, it probably needs one too. The *k*-nearest-neighbours method does exactly that: it finds the *k* robots in the log most similar to the new one and lets them vote. It builds no rules. All of its "knowledge" is the log itself.

## Learning from data

A program **learns** when it gets better at its task thanks to data, not because someone changed its code. There are three kinds of learning:

- **supervised:** the data are examples with answers. When the answer is one of a few categories, the task is **classification** (our repair). When the answer is a number, it is **regression** (lesson 7.6: the energy a route uses);
- **unsupervised:** the data have no answers, and the program looks for structure in them, for example groups of similar examples (lesson 7.4);
- **reinforcement:** an agent acts in an environment and learns from the rewards and penalties it gets for its actions ([module 8](../../08_reinforcement_learning/README.md)).

The vocabulary of this lesson:

- **example:** one robot from the log;
- **features:** what we know about it before deciding, here the four measurements;
- **label:** the right answer, here the right repair;
- **training set:** the examples a model learns from;
- **test set:** examples put aside and used only to evaluate.

Why a separate test set? We evaluate a model to know how it will do on robots it has not seen yet. On the robots it learned from it can look much better than it really is. In lesson 7.2 you will see that kNN with *k* = 1 is right about 100% of the training robots and 89.7% of the test robots.

## The *k*-nearest-neighbours method

A robot is a point in the space of features. For two robots *a* and *b* with features *a*<sub>1</sub>, …, *a*<sub>*d*</sub> and *b*<sub>1</sub>, …, *b*<sub>*d*</sub> the **Euclidean distance** is

$$d(a, b) = \sqrt{\sum_{i=1}^{d} (a_i - b_i)^2}.$$

With two features this is the ordinary distance on a plane, from Pythagoras' theorem.

To classify a new robot *q*, kNN:

1. computes the distance from *q* to every robot in the log;
2. takes the *k* robots with the smallest distance: the **neighbours**;
3. returns the label that is most common among the neighbours.

Two tie rules are needed, otherwise two correct implementations could answer differently:

- two robots at the same distance keep the order they have in the log;
- when several labels share the largest number of votes, the one among them whose neighbour is closest wins. Labels with fewer votes take no part in this decision.

There is no separate training phase. "Learning" means keeping the log, and all the work happens when a question comes: for every new robot, the distance to each of the *n* robots in the log has to be computed. That is why kNN is called a lazy method.

### Pseudocode

```
function NEAREST(examples, q, k):
    if k < 1 or k > number of examples: raise an error
    sort the examples by d(features, q), stably (equal distances in the order of the data)
    return the first k

function KNN-CLASSIFY(examples, q, k):
    neighbours ← NEAREST(examples, q, k)
    votes ← the number of neighbours with each label
    m ← the largest number of votes
    return the label of the first (closest) neighbour whose label has m votes
```

Python sorts stably, so `sorted(..., key=...)` already gives the order required for equal distances.

## Standardizing features

Look at the table of means. About 1 V of voltage separates a healthy robot from one with a worn battery, and about 35 minutes of charging separate a robot with a broken charger from a healthy one. In the Euclidean distance, a difference of 35 minutes weighs as much as a difference of 35 V, so it completely drowns the voltage. In the same way the temperature (tens of degrees) drowns the speed (tenths of m/s). kNN in raw units therefore looks mostly at the charging time and the temperature.

The cure is **standardization**: each feature becomes the number of standard deviations from its mean,

$$z = \frac{x - \bar{x}}{s},$$

where *x̄* and *s* are the mean and the standard deviation of that feature in the training log. After standardizing, every feature has mean 0 and deviation 1, so none dominates just because of a large unit.

Two rules:

- the means and deviations come **from the training log**, and the same numbers standardize new robots. A new robot has no "mean of its own", and the test robots must not be looked at while learning;
- a feature with deviation 0 has the same value for every robot, so it says nothing. Standardized, it becomes 0 instead of a division by zero.

The standard deviation is sometimes computed by dividing by *n* and sometimes by *n* − 1 (as in statistics, when estimating from a sample). With thousands of robots the difference does not matter, and the tests accept both.

On the test robots standardization makes a clear difference: at *k* = 15 the accuracy rises from 88.6% to 92.1%, and the accuracy on broken robots from 35.8% to 58.6% (experiment 3).

## The decision boundary

When a classifier has only two features, we can colour the plane by the label it would choose for a robot at each point. The lines where the colour changes are the **decision boundary**. With *k* = 1 the boundary winds around single robots, unusual ones too. With a larger *k* it is smoother, because more neighbours decide about each point. You will see this in experiment 2.

## Accuracy and the base rate

**Accuracy** is the share of test robots that the classifier gives the right label. At *k* = 15 kNN on standardized measurements is right about 92.1% of the robots. The rule "always wait", which computes nothing, is right about 83.8%, because that many test robots are healthy. Accuracy must always be compared with the most common label.

For the service the broken robots matter more. There are 162 of them in the test set, and kNN with *k* = 15 recognizes 58.6% of them. A larger *k* does not always help: rare faults get outvoted, because every robot has many healthy neighbours. At *k* = 101 the overall accuracy is still 89.9%, but on broken robots only 38.9%.

If you did lesson 6.6: the naive Bayes classifier on four yes-or-no symptoms was right about 90.6% of the robots and recognized 46.5% of the broken ones. More precise measurements help, but they do not remove the problem of rare faults.

## Limitations

- **What "similar" means.** The Euclidean distance treats all standardized features alike. A feature unrelated to the faults adds only noise to the distance, and kNN cannot ignore it (lesson 7.2).
- **The cost of a question.** Every answer takes *n* distances. With millions of robots one needs data structures that find neighbours faster, or another model.
- **The data.** Our robots were drawn from a model. In a real log measurements can be wrong or missing, and the label "the right repair" is someone's judgement, which can be wrong too.
- **Explanation.** The expert system of lesson 5.3 answered "why?" with a chain of rules. kNN can only point at the neighbours: "these robots were similar, and a new battery helped them". Sometimes that is enough, sometimes not.

## Trace it by hand

### Worked example: temperature and speed

Six robots from the log with two measurements, the motor temperature and the speed, and a new robot at 58 °C driving at 1.3 m/s. The means and deviations are rounded values from the training log.

<!-- generated:knn-table example=knn_worked lang=en -->
Robots from the log and the new robot:

| Robot | `motor_temp` | `speed` | Label |
|---|---|---|---|
| 1 | 57 | 1.52 | `wait` |
| 2 | 61.5 | 1.31 | `reduce_load` |
| 3 | 44 | 1.49 | `wait` |
| 4 | 55 | 1.28 | `reduce_load` |
| 5 | 60 | 1.55 | `wait` |
| 6 | 47 | 1.33 | `wait` |
| new | 58 | 1.3 | ? |

Means of the log: `motor_temp` 47, `speed` 1.47. Standard deviations: `motor_temp` 8, `speed` 0.12.

Standardizing turns a value *x* into (*x* − mean) / deviation. The new robot: `motor_temp` (58 − 47) / 8 = 1.375, `speed` (1.3 − 1.47) / 0.12 ≈ −1.4167.

| Robot | `motor_temp` standardized | `speed` standardized | Distance in measurement units | Standardized distance |
|---|---|---|---|---|
| 1 | 1.25 | ≈ 0.4167 | ≈ 1.0239 | ≈ 1.8376 |
| 2 | 1.8125 | ≈ −1.3333 | ≈ 3.5 | ≈ 0.4454 |
| 3 | −0.375 | ≈ 0.1667 | ≈ 14.0013 | ≈ 2.36 |
| 4 | 1 | ≈ −1.5833 | ≈ 3.0001 | ≈ 0.4104 |
| 5 | 1.625 | ≈ 0.6667 | ≈ 2.0156 | ≈ 2.0983 |
| 6 | 0 | ≈ −1.1667 | ≈ 11 | ≈ 1.3975 |

- In measurement units, the nearest are robots 1, 5, 4. 1-NN: `wait` (robot 1). 3-NN: `wait`, `wait`, `reduce_load`, so `wait`.
- After standardizing, the nearest are robots 4, 2, 6. 1-NN: `reduce_load` (robot 4). 3-NN: `reduce_load`, `reduce_load`, `wait`, so `reduce_load`.
<!-- /generated -->

In measurement units, temperatures differ by degrees and speeds by hundredths of m/s, so the distance depends almost only on the temperature. The nearest is robot 1, which has almost the same temperature but drives fast, like a healthy robot. After standardizing, the speed difference of 0.22 m/s turns out to be large (almost two deviations), and the nearest are robots 4 and 2: warm and slow, that is overloaded. Changing the units changed the answer.

### Your turn

Six other robots, this time with the battery voltage and the charging time, and a new robot:

<!-- generated:knn-table example=knn_exercise lang=en show=inputs -->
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
<!-- /generated -->

Fill in `task.py`:

- `NEAREST_RAW`: the number of the nearest robot in measurement units;
- `NEAREST_SCALED`: the number of the nearest robot after standardizing;
- `SCALED_DISTANCE_TO_3`: the new robot's standardized distance to robot 3;
- `LABEL_1NN` and `LABEL_3NN`: the labels that 1-NN and 3-NN choose after standardizing.

## Properties

| | kNN |
|---|---|
| Model | the whole training log |
| Learning | none: the examples are kept (and the statistics for standardizing) |
| Classification | *n* distances and a sort, O(*n* log *n*) operations per robot |
| Parameter | *k*: small fits single robots, large smooths and loses rare labels |
| Feature scale | decides the result; features have to be standardized |
| Ties | equal distances in the order of the data; equal votes to the closer neighbour's label |

## Common mistakes

1. **No square root.** `distance` returns the sum of squares. The order of neighbours does not change, but this is no longer a distance: a robot twice as far away comes out four times as far.
2. **Dividing without subtracting the mean.** `standardize` computes *x* / *s* instead of (*x* − *x̄*) / *s*. The distances between robots stay the same, but the values are not standardized and cannot be compared with the mean.
3. **The farthest instead of the nearest.** `nearest` sorts from the largest distance.
4. **Ties in the wrong order.** For equal distances, `nearest` puts first the robot that comes later in the log.
5. **A tie decided by the name.** With equal votes, `knn_classify` chooses the label that comes first alphabetically, not the label of the closer neighbour.
6. **Sorting the caller's list.** `nearest` calls `examples.sort(...)` and changes the order of the log it was given. Code that uses the log afterwards gets different data.
7. **The nearest neighbour's label on any tie.** On a tie, `knn_classify` returns the first neighbour's label straight away. With votes 1 : 2 : 2 that label may not be tied at all: one of the two labels with two votes should win.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. Write robot numbers as integers, round the distance to three decimal places and write it with a decimal point, and write labels as strings, e.g. `"full_service"`. The tests accept a distance error of up to 0.002.

### Part B: implementation

Implement five functions in `task.py`, following the pseudocode:

- `distance(a, b)`: the Euclidean distance;
- `feature_stats(examples)`: the pair (means, standard deviations) of each feature. With fewer than two examples it raises `ValueError`;
- `standardize(features, means, deviations)`: a tuple of (*x* − mean) / deviation for each feature, with 0.0 where the deviation is 0;
- `nearest(examples, query, k)`: the *k* examples closest to `query`, closest first. With *k* outside 1…`len(examples)` it raises `ValueError`;
- `knn_classify(examples, query, k)`: the label most common among the *k* neighbours, with the tie rule of the pseudocode.

Features are a tuple of numbers, and an example is a pair (features, label). No function changes its arguments.

The tests check:

- `distance` on examples (including 3-4-5 and four features), for the same point and in both directions;
- `feature_stats` on three robots and on 200 robots of the log, including a constant feature, with the deviation divided by *n* or *n* − 1, and the error with too few examples;
- `standardize`, including a deviation of 0;
- `nearest` for several *k*, the order from the closest, the order for equal distances and the error for a bad *k*;
- `knn_classify` on examples and on 300 standardized robots of the log for *k* = 1, 5 and 15, against the reference, and ties in the vote, including one where the nearest neighbour's label is not among the tied labels;
- that the functions do not change their arguments.

`task.py` does not import `introai.learning.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/07_machine_learning/01_learning_from_data
```

Start with `distance`, then write `feature_stats` and `standardize`, and finally `nearest` and `knn_classify`.

### Acceptance criteria

- All of the lesson's tests pass.
- You can explain why standardizing changed the nearest neighbour in the worked example.
- You can explain why an accuracy of 92% has to be compared with 83.8% and checked separately on broken robots.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **How you compute.** `sorted`, `heapq.nsmallest` and `collections.Counter` give the same result. The tests accept any way that keeps the tie rules.
- **Distance ties on real data.** Measurements have several digits, so two robots at exactly the same distance from a new one are very rare in the log. Small examples check the rule.
- **Where the statistics come from.** `standardize` gets the means and deviations as arguments, so the tests cannot check that you computed them from the training log. You have to watch that yourself, e.g. in the notebook.
- **Whether the data are good.** The data come from a model. Whether kNN would do as well on a real log, the tests cannot tell.
- **Understanding.** Passing tests do not prove that you can explain how accuracy differs from a classifier's usefulness.
- **Ways around the import ban.** The test detects a plain import of `introai.learning.reference`, not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. The log: how many robots have each label and how the measurements spread.
2. The decision boundary on temperature and speed for *k* = 1 and *k* = 15, in measurement units and after standardizing.
3. Accuracy on the test robots against *k*, with and without standardization, overall and on broken robots.
4. Yes-or-no symptoms, as in the optional lesson 6.6: what happens to the distances.
5. Your turn: kNN without one of the measurements.

## Review questions

1. About 1 V of voltage separates a healthy robot from one with a worn battery, and about 35 minutes of charging separate a robot with a broken charger from a healthy one. What happens to the Euclidean distance without standardization? Why do the means and deviations come from the training log and not from the new robot?
2. With *k* = 1 kNN recognizes 63.6% of the broken test robots, and with *k* = 51 only 48.1%, although the overall accuracy hardly changes (89.7% and 91.0%). Why does a larger *k* hurt rare faults?
3. kNN has no training phase. Where does it pay for that? How many distances does it take to classify one robot with a log of 2000 robots, and with a log of 2 million?
4. A classifier is right about 92% of the robots, and the rule "always wait" about 83.8%. What else do you want to know before you let it recommend repairs?
5. Mechanics wrote the labels in the log. What happens to the answers of kNN with *k* = 1 if some labels are wrong? Who is responsible for the decision when the classifier recommends the wrong repair?

## If you get stuck

<details>
<summary>Hint 1: distance and feature_stats</summary>

`distance`: `math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))`. In `feature_stats` check `len(examples) < 2` first. The mean of feature *i* is `sum(features[i] for features, _ in examples) / n`. The deviation is the square root of the mean of the squared differences from the mean.

</details>

<details>
<summary>Hint 2: nearest</summary>

Check `k` first. Then `sorted(examples, key=lambda example: distance(example[0], query))` and return the first `k` items. `sorted` builds a new list and is stable, so examples at an equal distance keep their order.

</details>

<details>
<summary>Hint 3: knn_classify</summary>

Count the votes in a dict `{label: count}`. Find the largest count. Then go through the neighbours from the closest and return the label of the first one whose label has that count.

</details>

## What to remember

- Supervised learning learns from examples with answers. It is evaluated on examples the model has not seen.
- kNN classifies a new robot by the vote of its *k* nearest neighbours in the log. It has no training phase and pays on every question.
- A distance depends on the units. Features are standardized with statistics of the training data.
- Accuracy is compared with the most common label and checked separately on rare labels.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/07_machine_learning/01_learning_from_data/](../../../solutions/07_machine_learning/01_learning_from_data/).
- Next lesson: [7.2 Generalization and overfitting](../02_generalization/README.md). How to choose *k* without looking at the test set, and whether the log beats the technician's rules.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sections 19.1 (forms of learning) and 19.7.1 (nearest-neighbour models).
- T. M. Mitchell, *Machine Learning*, McGraw-Hill, 1997, chapter 8 (instance-based learning, kNN).
- T. M. Cover, P. E. Hart, "Nearest neighbor pattern classification", *IEEE Transactions on Information Theory* 13(1), 1967, pp. 21–27.
- E. A. Feigenbaum, "The art of artificial intelligence: themes and case studies of knowledge engineering", *Proceedings of IJCAI-77*, 1977, pp. 1014–1029.
