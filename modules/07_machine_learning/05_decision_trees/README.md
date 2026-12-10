**English** | [Polski](README.pl.md)

# Lesson 7.5 — Decision trees

**Optional** · Prerequisites: 7.3 The perceptron and a small neural network (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- read a decision tree as a set of "if…, then…" rules and compare it with rules written by hand;
- compute entropy in bits and the information gain of a split;
- implement greedy tree growing with thresholds for numeric features and tie rules;
- show how the depth of a tree leads to overfitting;
- turn a learned tree into technician rules and judge what it gives, and what it does not, compared with kNN.

## The problem

In lesson 7.2 the technician wrote the rules by hand: "if the motor is hotter than 56 °C and the robot moves slower than 1.45 m/s, reduce the load". The thresholds came from experience. The rules could be read and checked, but they were right less often than kNN. kNN, in turn, was right more often but could not say why.

Can the rules be learned from the service log? That is, can we choose the questions and thresholds that separate the repairs best, and get a result the technician can read? A decision tree does this. The log is the same as in lessons 7.1–7.2: 2000 robots with four measurements and the right repair.

## Intuition

Think of the game of twenty questions. A good player does not start with "is it a giraffe?" but asks something that splits the possibilities into two similar parts. A decision tree does the same with robots. It first asks the question about one measurement that best separates the repairs, for example "is the motor at most 58 °C?". Then, separately for each answer, it looks for the next best question, until a group holds a single repair or the limit on questions runs out.

## A tree as rules

A tree has two kinds of nodes:

- a **question** (`Split`): "is measurement *f* ≤ threshold *t*?". The answer "yes" leads left, "no" leads right;
- a **leaf** (`Leaf`): the answer, that is, a repair.

To classify a robot, we start at the root and go left or right until we reach a leaf. Each path from the root to a leaf is one rule, for example "temperature > 58.45 and speed ≤ 1.425 and voltage > 23.785, so `reduce_load`". It is the same kind of rule as in lesson 5.2, except that an algorithm chose the thresholds, not a person.

## Entropy

To choose the best question, we need to measure how "mixed" a group of robots is. Shannon's **entropy** is such a measure. For labels whose shares are *p*<sub>1</sub>, …, *p*<sub>*m*</sub>,

$$H = -\sum_{i} p_i \log_2 p_i.$$

Entropy is measured in **bits**. A single label in a group gives H = 0: there is nothing to guess. Two labels in halves give 1 bit, four in quarters give 2 bits: that is how many yes-or-no questions it takes on average to learn the label. In the service log 83% of the robots have `wait`, so the entropy of all 2000 labels is only 0.888 bits, even though there are five labels (five equally common ones would give log₂ 5 ≈ 2.32 bits).

## Information gain

A question splits a group into a left part *L* (answer "yes") and a right part *R*. The **information gain** is the drop in entropy after the split:

$$\text{gain} = H(\text{all}) - \left(\frac{|L|}{n} H(L) + \frac{|R|}{n} H(R)\right).$$

The entropies of both parts are weighted by their shares of the group. A small, pure part cannot make a good split on its own if the large one stays mixed. The gain is always ≥ 0, and it is 0 when the split puts nothing in order.

## Thresholds for measurements

Measurements are numbers, so the question "is *f* ≤ *t*?" has infinitely many possible thresholds. Only the ones that split the robots differently matter, though. So it is enough to sort the distinct values of a measurement and take thresholds halfway between neighbouring values. In the worked example below the speeds are 1.33, 1.36, 1.38, 1.47, 1.50 and 1.52, so the thresholds are 1.345, 1.37, 1.425, 1.485 and 1.51. A robot whose value equals the threshold goes left, because the question is "≤".

## Greedy growing

The tree is grown from the top. At each node we pick the question with the largest gain and split the robots. Then the same algorithm grows the left and the right subtree separately. The algorithm never goes back on an earlier decision: it is **greedy**, like hill climbing in lesson 4.1, and like hill climbing it can get stuck in a solution that is not the best one.

The rules that must be fixed for two correct implementations to grow the same tree:

- thresholds are the midpoints between consecutive distinct values of a measurement;
- measurements are tried in order and thresholds from the smallest, and the best split changes only for a strictly larger gain: on an equal gain the earlier measurement wins, then the smaller threshold;
- a node becomes a leaf when the depth limit is used up, all robots have the same label, or no split has a gain above 0;
- a leaf gets the most common label, and on a tie the one that appears first in the data.

### Pseudocode

```
function BEST-SPLIT(examples):
    best ← none
    for each measurement f, in order:
        for each threshold t (midpoints between consecutive distinct values of f), from the smallest:
            g ← GAIN(examples, f, t)
            if g > 0 and (best = none or g > gain of best): best ← (f, t, g)
    return best

function BUILD-TREE(examples, depth):
    if there are no examples: raise an error
    if depth = 0 or all labels are equal: return LEAF(most common label)
    split ← BEST-SPLIT(examples)
    if split = none: return LEAF(most common label)
    (f, t, _) ← split
    left ← examples with f ≤ t;  right ← examples with f > t
    return QUESTION(f, t, BUILD-TREE(left, depth − 1), BUILD-TREE(right, depth − 1))
```

This `best_split` recomputes the entropy from scratch for every threshold. On 300 robots a tree of depth 4 still takes hundredths of a second. On the whole log the notebook uses a faster version from the course package: it sorts each measurement once per node and moves the robots one by one from the right part to the left, updating the label counts.

## Depth and overfitting

Every question splits the robots into smaller groups. A deep tree can therefore single out each robot, including one with a wrong or unusual measurement. On the service log (experiment 2):

| Depth | 1 | 3 | 6 | 10 | 15 | no limit |
|---|---|---|---|---|---|---|
| leaves | 2 | 8 | 44 | 136 | 180 | 182 |
| accuracy on the training log | 88.4% | 91.5% | 94.3% | 98.0% | 99.9% | 100% |
| accuracy on the test robots | 88.0% | 88.9% | 91.5% | 90.0% | 89.6% | 89.5% |

The full tree gets every training robot right, like 1-NN in lesson 7.2, and on new robots it does worse than the tree of depth 6. Depth is a parameter chosen by validation, like *k* in kNN.

In the depth-3 tree of experiment 1 (300 robots) the question `speed <= 1.385` leads to two leaves with the same repair, `wait`. Information gain measures how much a split puts the labels in order, not whether it changes the answer. This split changes the proportions (one side has more faults than the other), so it has a gain, even though the majority on both sides is still `wait`. Deeper questions can make use of it.

## A tree as technician rules

The paths of a tree can be written in the technician format from lesson 7.2. Each question gives two observations (`<=` and `>`), and each leaf that is not `wait` gives a rule. The depth-3 tree learned from the whole log has four such rules:

```
motor_temp_at_most_58_45 & speed_at_most_1_385 & voltage_at_most_24_47 => replace_battery
motor_temp_above_58_45 & speed_at_most_1_425 & voltage_at_most_23_785 => full_service
motor_temp_above_58_45 & speed_at_most_1_425 & voltage_above_23_785 => reduce_load
motor_temp_above_58_45 & speed_above_1_425 & motor_temp_above_67_65 => reduce_load
```

Forward chaining from module 5 gives every test robot the same repair as the tree (experiment 3). The third rule is almost the technician's rule "hot and slow, so reduce the load", only with thresholds of 58.45 °C and 1.425 m/s instead of 56 °C and 1.45 m/s. The second resembles the technician's full-service rule: hot, slow and with a low voltage.

On the test robots (experiment 4):

| | Tree, depth 6 | Technician's rules | kNN, *k* = 15 |
|---|---|---|---|
| accuracy | 91.5% | 88.7% | 92.1% |
| broken robots recognized | 56.8% | 51.9% | 58.6% |
| healthy robots sent for repair | 15 of 838 | 35 of 838 | 12 of 838 |
| `full_service` recognized | 1 of 6 | 5 of 6 | 0 of 6 |

The tree is almost as accurate as kNN, and it can also be read and checked like the technician's rules. It does not catch rare cases any better: the log holds only 17 robots with a full service, too few for greedy questions to single them out. The technician simply knew that two faults at once mean a full service.

## Limitations

- **Greediness.** The best first question does not have to lead to the best tree. For XOR from lesson 7.3 no single question has a gain, although two questions together separate the points perfectly, so a greedy tree does not even start.
- **Questions about one measurement.** The boundaries of a tree are parallel to the axes. A diagonal boundary, such as "temperature minus 50 times speed", takes many steps.
- **Instability.** With few robots, a different choice of a handful of examples can change the first question, and with it the whole tree.
- **Almost equal gains.** When two splits have mathematically the same gain, the order of adding numbers can break the tie differently in two correct programs. That is why the tests use data in which the best split wins clearly.

## Trace it by hand

### Worked example: six robots

Six robots with speed and charging time. We compare two questions:

<!-- generated:split-table example=split_worked lang=en -->
| Robot | `speed` | `charge_minutes` | Label |
|---|---|---|---|
| 1 | 1.5 | 58 | `wait` |
| 2 | 1.38 | 104 | `repair_charger` |
| 3 | 1.47 | 62 | `wait` |
| 4 | 1.33 | 96 | `repair_charger` |
| 5 | 1.52 | 66 | `wait` |
| 6 | 1.36 | 60 | `replace_battery` |

Splits to compare: `speed` ≤ 1.425 and `charge_minutes` ≤ 81.

The node holds 6 robots: `wait` 3, `repair_charger` 2, `replace_battery` 1. H = −(3/6 · log₂ 3/6 + 2/6 · log₂ 2/6 + 1/6 · log₂ 1/6) ≈ 1.4591.

| Split | Left side (≤) | H left | Right side (>) | H right | Weighted mean | Gain |
|---|---|---|---|---|---|---|
| `speed` ≤ 1.425 | `repair_charger` 2, `replace_battery` 1 | ≈ 0.9183 | `wait` 3 | 0 | 3/6 · 0.9183 + 3/6 · 0 ≈ 0.4591 | 1 |
| `charge_minutes` ≤ 81 | `wait` 3, `replace_battery` 1 | ≈ 0.8113 | `repair_charger` 2 | 0 | 4/6 · 0.8113 + 2/6 · 0 ≈ 0.5409 | ≈ 0.9183 |

The larger gain: the split `speed` ≤ 1.425.
<!-- /generated -->

The question about speed separates three healthy robots from three broken ones, so the right part is pure and the left one holds only charger and battery faults. The question about charging time cleanly singles out the two broken chargers but leaves the larger part mixed. Speed wins: a gain of 1 bit against 0.918.

### Your turn

Eight robots with motor temperature and battery voltage:

<!-- generated:split-table example=split_exercise lang=en show=inputs -->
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
<!-- /generated -->

Fill in `task.py`:

- `ENTROPY_ROOT`: the entropy of the eight labels in bits;
- `GAIN_TEMP`: the gain of the split `motor_temp` ≤ 56;
- `GAIN_VOLTAGE`: the gain of the split `voltage` ≤ 24.5;
- `BEST_FEATURE`: the name of the measurement in the better of these two splits, for example `"speed"`.

## Properties

| | Decision tree |
|---|---|
| Model | questions about thresholds of single measurements, repairs in the leaves |
| Learning | greedy: at each node the split with the largest information gain |
| Answer | one path from the root to a leaf, at most as many questions as the depth |
| Explanation | a path is a rule that can be read and written in the technician format |
| Scale of measurements | irrelevant: questions are about one measurement, no standardization needed |
| Overfitting | grows with depth; the depth is chosen by validation |
| Ties | earlier measurement, smaller threshold; in a leaf the label seen first in the data |

## Common mistakes

1. **Nats instead of bits.** `entropy` uses `math.log` instead of `math.log2`. Two equal labels then give 0.693 instead of 1.
2. **Sides without weights.** `information_gain` takes a plain mean of the two parts' entropies, not a mean weighted by their sizes.
3. **A threshold at a value.** `best_split` puts the threshold at a value of the measurement instead of halfway to the next one. The robots of the log split the same way, but a new robot between those values lands on the other side.
4. **The last of equal splits.** `best_split` replaces the best split on an equal gain too, so the last one wins instead of the earlier measurement and the smaller threshold.
5. **No depth limit.** `build_tree` grows until the leaves are pure and ignores `max_depth`.
6. **A tie decided by the name.** On an equal number of robots a leaf picks the label first in the alphabet, not the one that appears first in the data.
7. **A split without gain.** `best_split` returns `None` only when all labels are equal, and otherwise returns the best split even with a gain of 0. For XOR the tree then asks questions that put nothing in order, instead of returning a leaf.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. Round the numbers to three decimal places, and write the measurement as a string with its name. The tests accept an error of up to 0.002.

### Part B: implementation

Implement four functions in `task.py` following the pseudocode:

- `entropy(labels)`: entropy in bits, 0.0 for an empty list;
- `information_gain(examples, feature, threshold)`: the gain of splitting into `features[feature] <= threshold` and the rest;
- `best_split(examples)`: a triple (feature, threshold, gain) with the tie rules, or `None` when no split has a gain above 0;
- `build_tree(examples, max_depth)`: a `Leaf` or a `Split` from `introai.learning.tree`, grown greedily. With no examples the function raises a `ValueError`.

An example is a pair (features, label), as in lesson 7.1. No function changes its arguments.

The tests check:

- `entropy` on examples (one label, halves, quarters, an empty list) and on the 2000 robots of the log;
- `information_gain` on examples, including a robot exactly at the threshold and a split that splits nothing;
- `best_split` on examples and on four subsets of the log where the best split wins clearly, against the reference version;
- ties in `best_split`: two identical measurements, equal gains of two thresholds and the same split by two measurements;
- that `best_split` returns `None` when there is nothing to split or no split has a gain (XOR);
- `build_tree` at depths 0–3 on examples and 1–3 on two subsets of the log, ties in leaves, XOR and the error with no examples;
- that the functions do not change their arguments.

`task.py` does not import `introai.learning.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/07_machine_learning/05_decision_trees
```

Start with `entropy`, then write `information_gain` and `best_split`, and `build_tree` last.

### Acceptance criteria

- All the lesson's tests pass.
- You can explain why the full tree gets 100% on the training data and less on new robots.
- You can read a path of a tree as a rule and compare it with the technician's rule.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **Almost equal gains on the log's data.** When two splits have mathematically the same gain, your order of addition may break the tie differently from the reference version. The tests on the log use only nodes where the best split wins clearly, and they check the tie rules on data where the tie is exact.
- **Speed.** Recomputing the entropy for every threshold and moving robots between the parts give the same tree. The tests accept both.
- **The choice of depth.** The tests compare the tree with the reference version at a given depth. Which depth works best on new robots only shows in experiment 2.
- **Understanding.** Passing tests do not prove you can explain why a greedy tree cannot handle XOR.
- **Getting around the import ban.** The test detects a plain import of `introai.learning.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. The first question and the depth-3 tree from your functions, on 300 robots.
2. Depth against accuracy on the training log and on the test robots.
3. The tree as technician rules: the same answers, and an explanation for one robot.
4. The tree, the technician and kNN side by side.
5. Your turn: a different depth or fewer measurements.

## Review questions

1. The entropy of the 2000 robots' labels is 0.888 bits, although there are five repairs. Why so little? What would it be if all five repairs were equally common?
2. In the tree of experiment 1 the question `speed <= 1.385` leads to two leaves with `wait`. Why did the algorithm choose it, when the answer does not change?
3. The full tree gets 100% on the training log and 89.5% on the test robots, while the tree of depth 6 gets 91.5%. Explain the difference. How would you choose the depth fairly?
4. The tree of depth 6 is almost as accurate as kNN (91.5% against 92.1%), but it recognizes only 1 of the 6 robots with a full service, and the technician recognizes 5. What does the tree give the service that kNN does not? Which would you use?
5. For the XOR data from lesson 7.3 (two inputs of 0 and 1) no single split has a gain above 0. What does `build_tree` return with any depth limit? What does that say about greedy growing?

## If you get stuck

<details>
<summary>Hint 1: entropy and information_gain</summary>

In `entropy` handle the empty list first. Count the labels in a dictionary, then add `-(c / n) * math.log2(c / n)` for every count `c`. In `information_gain` build the label lists `left` (measurement ≤ threshold) and `right`, compute the entropy of the whole and subtract `len(left) / n * entropy(left) + len(right) / n * entropy(right)`.

</details>

<details>
<summary>Hint 2: best_split</summary>

For each measurement `f` take `sorted({features[f] for features, _ in examples})`. For each pair of neighbouring values `a, b` the threshold is `(a + b) / 2`. Remember the best triple and replace it only for a gain above 0 and strictly larger than the current one.

</details>

<details>
<summary>Hint 3: build_tree</summary>

First check for an empty list and the three leaf conditions. To find the most common label with ties going to the first in the data: count the labels, take the largest count and walk through the labels in the order of the examples, returning the first with that count. Then split the examples and call `build_tree` on both parts with `max_depth - 1`.

</details>

## What to remember

- A decision tree is questions about thresholds of single measurements; each path is a rule.
- Entropy measures in bits how mixed the labels are; information gain is its drop after a split, with the parts weighted.
- A tree is grown greedily, from the top. A deep tree overfits, so the depth is chosen by validation.
- A learned tree can be written as technician rules: it is almost as accurate as kNN and can be read, but a person still knows the rare cases better.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/07_machine_learning/05_decision_trees/](../../../solutions/07_machine_learning/05_decision_trees/).
- [Lesson 7.6](../06_linear_regression/README.md) predicts a number instead of a label, and [lesson 7.7](../07_neuroevolution/README.md) trains a repair classifier directly on the minutes lost.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, section 19.3 (learning decision trees).
- J. R. Quinlan, "Induction of decision trees", *Machine Learning* 1(1), 1986, pp. 81–106.
- L. Breiman, J. Friedman, R. Olshen, C. Stone, *Classification and Regression Trees*, Wadsworth, 1984.
- C. E. Shannon, "A mathematical theory of communication", *Bell System Technical Journal* 27, 1948, pp. 379–423 and 623–656.
