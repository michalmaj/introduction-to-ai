**English** | [Polski](answers.pl.md)

# Lesson 6.1 — answers

Look here only after your own attempt. The exercises are in the [lesson](../../../modules/06_uncertainty/01_bayes_rule/README.md).

## Part A

### Exercise 1: the joint table

```python
P_WATER = 0.200
P_READING = 0.260
P_WATER_GIVEN_READING = 0.692
P_WATER_GIVEN_NO_READING = 0.027
```

<!-- generated:joint-table example=joint_exercise lang=en -->
W: water stands on the cell. R: the moisture sensor reads “wet”.

| | R | ¬R | Total |
|---|---|---|---|
| W | 0.18 | 0.02 | 0.2 |
| ¬W | 0.08 | 0.72 | 0.8 |
| Total | 0.26 | 0.74 | 1 |

- P(W) = P(W, R) + P(W, ¬R) = 0.18 + 0.02 = 0.2
- P(R) = P(W, R) + P(¬W, R) = 0.18 + 0.08 = 0.26
- P(W | R) = P(W, R) / P(R) = 0.18 / 0.26 ≈ 0.692
- P(W | ¬R) = P(W, ¬R) / P(¬R) = 0.02 / 0.74 ≈ 0.027

P(W) · P(R) = 0.2 · 0.26 = 0.052, while P(W, R) = 0.18. The product differs from P(W, R), so W and R are not independent.
<!-- /generated -->

A "wet" reading lifts the probability of water from 0.2 to about 0.69, and a "dry" reading lowers it to about 0.027. The sensor makes mistakes, but it carries a lot of information. Still, after a "wet" reading water stands on only about two cells in three.

### Exercise 2: the lidar sensor

```python
AFTER_ONE_ALARM = 0.308
AFTER_TWO_ALARMS = 0.640
AFTER_ALARM_AND_SILENCE = 0.100
```

<!-- generated:bayes-update example=alarm_exercise lang=en -->
Hypotheses and the sensor model:

| Hypothesis | P(hypothesis) | P(alarm \| hypothesis) | P(silence \| hypothesis) |
|---|---|---|---|
| fault | 0.1 | 0.8 | 0.2 |
| healthy | 0.9 | 0.2 | 0.8 |

Readings in order: alarm, alarm.

**Reading 1: alarm.**

| Hypothesis | Before the reading | P(alarm \| hypothesis) | Product | After the reading |
|---|---|---|---|---|
| fault | 0.1 | 0.8 | 0.08 | ≈ 0.3077 |
| healthy | 0.9 | 0.2 | 0.18 | ≈ 0.6923 |
| Sum | | | 0.26 | 1 |

Of 10,000 robots, 1,000 have the fault and 800 of them raise an alarm. 9,000 are healthy and 1,800 of them raise an alarm. So 800 + 1,800 = 2,600 robots raise an alarm, and 800 of them have the fault: 800 / 2,600 ≈ 0.308.

**Reading 2: alarm.**

| Hypothesis | Before the reading | P(alarm \| hypothesis) | Product | After the reading |
|---|---|---|---|---|
| fault | ≈ 0.3077 | 0.8 | ≈ 0.2462 | 0.64 |
| healthy | ≈ 0.6923 | 0.2 | ≈ 0.1385 | 0.36 |
| Sum | | | ≈ 0.3846 | 1 |

After all readings P(fault) = 0.64.
<!-- /generated -->

After an alarm and a silence we are back at 0.1. An alarm multiplies the ratio P(fault) / P(healthy) by 0.8 / 0.2 = 4, and a silence by 0.2 / 0.8 = 1/4. The factors cancel because for this sensor a hit and a correct silence are equally common (80% each). The product of both likelihoods is then the same under both hypotheses, so the posterior equals the prior.

## Part B

The reference solution follows the lesson's pseudocode. `normalize` builds a new dict and raises `ValueError` when the sum is zero. `posterior` normalizes the products of prior and likelihood. `update_all` calls `posterior` reading by reading.

Alternatives:

- [update_all_in_one_product.py](alternatives/update_all_in_one_product.py) multiplies all likelihoods first and normalizes once, at the end. The result is the same, because the normalization constants of the separate steps only scale all hypotheses alike;
- [update_all_with_logs.py](alternatives/update_all_with_logs.py) adds logarithms instead of multiplying. With hundreds of readings a product of small numbers would drop to zero in floating-point arithmetic, and a sum of logarithms does not. Before turning back to probabilities it subtracts the largest logarithm, so that `exp` does not give all zeros.

## Review questions

### 1. A 99% / 1% sensor

No. The posterior depends on the base rate. If 1 robot in 1000 has the fault, an alarm of this sensor means a fault in only about 9% of cases, at 1 in 100 in 50%, and at 1 in 10 in about 92% (experiment 1). Certainty needs a sensor with no false alarms or a prior of 1.

A good answer includes:

- that the posterior depends on the base rate, not only on the sensor;
- a numerical example for at least two base rates.

### 2. The technician's mistake

It is base rate neglect: the technician confuses P(alarm | fault) = 0.95 with P(fault | alarm). Counting robots is enough. Of 10,000 robots with a 1% fault rate there are 95 true and 495 false alarms, so an alarm means a fault in 95 / 590 ≈ 16% of cases.

A good answer includes:

- the difference between P(alarm | fault) and P(fault | alarm);
- a calculation with natural frequencies and the base rate.

### 3. Where the dependence comes from

Both readings depend on a common cause, the robot's state. The first alarm makes a fault more likely, and a fault makes a second alarm more likely. For the sensor of the worked example P(alarm) = 0.059, but P(second alarm | first alarm) ≈ 0.195. Once the robot's state is known, this path closes: given a fault, the second reading depends only on the sensor's random error.

A good answer includes:

- the common cause: the robot's state;
- that the readings stop depending on each other once the state is fixed;
- preferably a numerical example.

### 4. A prior of 0

It stays at 0 forever: every posterior is the prior times a likelihood, and 0 times anything is 0. An agent with a prior of 0 will never believe the hypothesis, even after a thousand matching readings. That is why hypotheses that are possible, even very rare ones, get a small but positive prior.

A good answer includes:

- that a prior of 0 gives a posterior of 0 whatever the readings;
- the conclusion: possible hypotheses do not get a prior of 0.

### 5. Normalization and P(*e*)

By the law of total probability, the sum of the numerators P(*e* | *h*) P(*h*) over all hypotheses is exactly P(*e*). Dividing by that sum is dividing by P(*e*). Normalization is more convenient when P(*e*) is not known directly, when there are many hypotheses, or when the numerators are only known up to a common factor (the factor cancels anyway).

A good answer includes:

- that the sum of the numerators is P(*e*) (total probability);
- at least one situation in which normalization is more convenient.

## Notebook measurements

The reference version, the same computer as for the earlier lessons. The whole notebook runs in about 3 s.

| Measurement | Result |
|---|---|
| Experiment 1, 95% / 5% sensor, P(fault \| alarm) at base rates 0.001 / 0.01 / 0.05 / 0.2 / 0.5 | 0.019 / 0.161 / 0.500 / 0.826 / 0.950 |
| Experiment 1, 99% / 1% sensor, the same base rates | 0.090 / 0.500 / 0.839 / 0.961 / 0.990 |
| Experiment 1, 70% / 30% sensor, the same base rates | 0.002 / 0.023 / 0.109 / 0.368 / 0.700 |
| Experiment 2, alarms needed for 0.99 at base rates 0.001 / 0.01 / 0.1 / 0.2 | 95% / 5%: 4 / 4 / 3 / 3; 99% / 1%: 3 / 2 / 2 / 2; 70% / 30%: 14 / 11 / 9 / 8; 60% / 40%: 29 / 23 / 17 / 15 |
| Experiment 3, measured false alarm rate of one reading | 0.144 |
| Experiment 3, after 1 / 2 / 3 / 4 / 5 alarms: `update_all` | 0.247 / 0.672 / 0.927 / 0.988 / 0.998 |
| Experiment 3, after 1 / 2 / 3 / 4 / 5 alarms: really faulty | 0.246 / 0.296 / 0.278 / 0.258 / 0.239 |

In experiment 1 the 70% / 30% sensor at a base rate of 0.5 gives exactly 0.7: the prior ratio is 1, and an alarm multiplies it by 7/3, so the posterior is 7 / 10. In experiment 2 every alarm multiplies the ratio P(fault) / P(healthy) by hits divided by false alarms: 19 for the 95% / 5% sensor, 99 for 99% / 1%, 7/3 for 70% / 30%, and only 1.5 for 60% / 40%. In experiment 3 the two lines agree after the first alarm, because the false alarm rate was measured on single readings. After that `update_all` climbs to certainty, while the robots with a dirty lens, which raise every alarm, keep the real share of faults below 0.3.
