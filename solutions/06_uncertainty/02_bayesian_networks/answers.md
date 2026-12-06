**English** | [Polski](answers.pl.md)

# Lesson 6.2 — answers

Look here only after your own attempt. The exercises are in the [lesson](../../../modules/06_uncertainty/02_bayesian_networks/README.md).

## Part A

### Exercise 1: one full assignment

```python
JOINT = 0.0166
```

One factor per variable, in the network's order:

| Variable | Value | Factor |
|---|---|---|
| battery_worn | T | 0.05 |
| charger_fault | F | 1 − 0.02 = 0.98 |
| motor_overload | F | 1 − 0.10 = 0.90 |
| power_fault | T, given battery T, charger F | 0.90 |
| battery_light_red | T, given power fault T | 0.90 |
| charging_slow | F, given battery T, charger F | 1 − 0.30 = 0.70 |
| robot_slow | T, given power fault T, overload F | 0.70 |
| motor_hot | F, given overload F | 1 − 0.05 = 0.95 |

The product: 0.05 · 0.98 · 0.9 · 0.9 · 0.9 · 0.7 · 0.7 · 0.95 ≈ 0.0166. The most common slips are a factor P(T) in place of P(F) (for example 0.30 instead of 0.70 for normal charging) and a row of robot_slow chosen for a different order of the parents.

### Exercise 2: a common effect

```python
P_BATTERY_GIVEN_LIGHT = 0.630
P_BATTERY_GIVEN_LIGHT_AND_CHARGER = 0.117
```

<!-- generated:enumeration-trace example=battery_exercise lang=en -->
**Question 1:** P(battery_worn | battery_light_red = T). Hidden variables: charger_fault.

| battery_worn | charger_fault | Factors | Product |
|---|---|---|---|
| T | T | 0.1 · 0.05 · 0.95 | ≈ 0.0048 |
| T | F | 0.1 · 0.95 · 0.9 | 0.0855 |
| F | T | 0.9 · 0.05 · 0.8 | 0.036 |
| F | F | 0.9 · 0.95 · 0.02 | 0.0171 |

- factors in the order of the network's variables: battery_worn, charger_fault, battery_light_red;
- sum for battery_worn = T: 0.0048 + 0.0855 ≈ 0.0903;
- sum for battery_worn = F: 0.036 + 0.0171 = 0.0531;
- after normalizing, P(battery_worn = T | battery_light_red = T) = 0.0903 / (0.0903 + 0.0531) ≈ 0.63.

**Question 2:** P(battery_worn | charger_fault = T, battery_light_red = T). Hidden variables: none.

| battery_worn | Factors | Product |
|---|---|---|
| T | 0.1 · 0.05 · 0.95 | ≈ 0.0048 |
| F | 0.9 · 0.05 · 0.8 | 0.036 |

- factors in the order of the network's variables: battery_worn, charger_fault, battery_light_red;
- sum for battery_worn = T: 0.0048;
- sum for battery_worn = F: 0.036;
- after normalizing, P(battery_worn = T | charger_fault = T, battery_light_red = T) = 0.0048 / (0.0048 + 0.036) ≈ 0.117.
<!-- /generated -->

A red light lifts the probability of a worn battery from 0.1 to about 0.63. The news that the charger is broken lowers it to about 0.117: the charger alone explains the light. This is explaining away. The result 0.117 is still above the prior 0.1, because with a broken charger the light is on more often when the battery is worn as well (0.95 instead of 0.80).

## Part B

The reference solution follows the lesson's pseudocode. `probability` builds the row's key from the parents' values in the order of `node.parents`. `joint_probability` multiplies the factors of all variables. `enumeration_ask` calls the recursive `enumerate_all` for both values of the query, always on a new dict `{**evidence, query: value}`, and normalizes the result.

Alternatives:

- [sum_over_completions.py](alternatives/sum_over_completions.py) has no recursion: it runs `itertools.product` over the values of the hidden variables and sums `joint_probability`. This is exactly the formula of inference from the joint distribution, with the joint computed from the network's tables;
- [divide_by_evidence_probability.py](alternatives/divide_by_evidence_probability.py) computes P(*X* = T, **e**) and P(**e**) separately, and the result is their ratio. The lesson's normalization does the same, because P(*X* = T, **e**) + P(*X* = F, **e**) = P(**e**).

## Review questions

### 1. How many numbers

The joint distribution of 20 binary variables has 2<sup>20</sup> = 1,048,576 cells. The last one follows from all of them summing to 1, so 1,048,575 numbers have to be given. In a network where every node has at most three parents, a node needs at most 2<sup>3</sup> = 8 numbers, at most 160 in all.

A good answer includes:

- 2<sup>20</sup> (or 2<sup>20</sup> − 1) for the joint distribution;
- *n* · 2<sup>*k*</sup> = 160 for the network.

### 2. Topological order

A variable's factor is P(value | the parents' values), so when ENUMERATE-ALL reaches it, the parents must already have values: from the evidence or from earlier branches of the sum. In topological order the parents always come earlier. In alphabetical order the diagnostics network starts with *battery_light_red*, whose parent *power_fault* has no value yet. The table then has no matching row and the program stops with an error (`KeyError`).

A good answer includes:

- that a factor needs the parents' values;
- a concrete example of a variable whose parent comes later in alphabetical order.

### 3. The battery, the charger and the light

This is a common effect: both faults lead to a power fault, which turns on the light. Without observations the causes are independent. When the light is on, some explanation is needed. If we find one, the other is less needed, so less likely. In the diagnostics network P(*battery_worn* | light) ≈ 0.45, and once we learn that the charger is broken, it drops to about 0.061.

A good answer includes:

- the name of the structure: a common effect, explaining away;
- the direction: news about one cause lowers the probability of the other;
- an explanation in words, preferably with numbers.

### 4. A hot motor and slow driving

This is a common cause: both symptoms depend on the overload. A hot motor lifts P(*robot_slow*) from about 0.167 to about 0.531, because it makes an overload more likely. Once we know whether the motor is overloaded, the symptoms stop depending on each other. With an overload P(*robot_slow*) ≈ 0.810 whether the motor is hot or not.

A good answer includes:

- that the dependence disappears once the common cause is known;
- the name of the structure: a common cause.

### 5. Rejection sampling and likelihood weighting

Rejection sampling throws away every sample that disagrees with the evidence, so with evidence of probability *p* only a fraction *p* of the samples survives. In experiment 4 the evidence occurs in about 6% of cases, and of 100 samples 6.5 survive on average. Likelihood weighting fixes the evidence, so it throws nothing away. It weights each sample by the probability of the evidence, though. When the evidence is unlikely given the sampled causes, a few samples with large weights decide the result, and the spread can still be large.

A good answer includes:

- that rejection wastes work with rare evidence;
- that weighting rejects no samples, but their weights can be very uneven.

## Notebook measurements

The reference version, the same computer as for the earlier lessons.

| Measurement | Result |
|---|---|
| Experiment 1, P(battery / charger / overload) with no symptoms | 0.050 / 0.020 / 0.100 |
| … red light | 0.450 / 0.162 / 0.100 |
| … red light, slow charging | 0.474 / 0.491 / 0.100 |
| … red light, normal charging | 0.440 / 0.022 / 0.100 |
| … slow robot | 0.200 / 0.073 / 0.486 |
| … slow robot, hot motor | 0.077 / 0.030 / 0.930 |
| … all four symptoms | 0.484 / 0.501 / 0.688 |
| Experiment 2, P(charger \| power fault): not knowing the battery / with a worn battery | 0.233 / 0.022 |
| Experiment 2, P(overload \| slow robot): without the light / with a red light | 0.486 / 0.167 |
| Experiment 2, P(battery \| power fault): not knowing the charger / with a broken charger | 0.648 / 0.061 |
| Experiment 3, one question: 12 / 14 / 16 / 18 nodes | 0.002 / 0.008 / 0.030 / 0.13 s |
| Experiment 4, exact | 0.233 |
| Experiment 4, rejection: 100 / 1000 / 10,000 samples | 6.5 / 64 / 632 survive on average; estimates 0.000–0.400 / 0.161–0.321 / 0.213–0.264 |
| Experiment 4, weighting: 100 / 1000 / 10,000 samples | estimates 0.000–0.582 / 0.193–0.297 / 0.215–0.254 |
| Experiment 5, 4 × 4 hall, only certain cells | 9 cells, then it stops; on the frontier P(water) = 1, 0.556, 0.556 and 1 |
| Experiment 5, 4 × 4 hall, always the least risky cell | all 13 dry cells; risk 0.556, then 0.2 twice |
| Experiment 5, 200 halls 5 × 5: only certain cells | 54% of the dry cells, never drowns |
| Experiment 5, 200 halls 5 × 5: always the least risky cell | 78% of the dry cells, drowns in 56% of the halls |
| Experiment 6, an old fleet (battery 0.20): red light, slow charging | battery 0.47 → 0.81, charger 0.49 → 0.22 |

In experiment 1 normal charging with a red light hardly changes the verdict on the battery (0.45 → 0.44), but almost rules out the charger (0.16 → 0.02): a broken charger slows charging in 90% of cases and a worn battery only in 30%. In experiment 5 a frontier cell whose dryness follows from the readings has a probability of water of 0, and every other one at least 0.2, because that is the prior: "damp" readings can only raise the probability of water. That is why the cautious robot stops exactly where the logical robot of lesson 5.1 stops. The robot that always takes a risk gets further, but drowns in more than half of the halls. Whether that pays off depends on the cost of a short circuit. That is the question of lesson 6.3.
