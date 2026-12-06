**English** | [Polski](README.pl.md)

# Lesson 6.1 — Conditional probability and Bayes' rule

**Core** · Prerequisites: 0.1 Setup and how to use the course (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- read marginal and conditional probabilities off a joint distribution table;
- check with numbers whether two variables are independent, and tell independence from conditional independence;
- apply Bayes' rule and name its parts: prior, likelihood, posterior and normalization;
- explain with natural frequencies why most alarms about a rare fault are false;
- implement a belief update after successive sensor readings and say when it may be used.

## The problem

Robots work in the warehouse, and each of them has sensors. Sensors make mistakes. The drive fault sensor raises an alarm for almost every robot with a fault, but sometimes for a healthy one too. The moisture sensor usually recognizes water on the floor, but it may read "wet" on a dry cell or miss a puddle.

In such a world an agent never knows everything for certain. The fault is hidden inside the robot, and the sensor only gives a clue. Still, the agent has to act: take the robot off its route or leave it working. So it needs a measure of how strongly it believes something, and a rule that says how to change that measure after a new reading. The measure is probability, and the rule is Bayes' rule.

If you did lesson 5.1: the robot in the flooded hall could say "surely dry", "surely water" or "I don't know". Probability lets it say more, for example "water with probability 20%". Lesson 6.2 returns to that hall.

## Intuition

One robot in 100 has a drive fault. The sensor raises an alarm for 95% of robots with the fault and for 5% of healthy ones. In the morning, one robot's sensor raises an alarm. How likely is it that this robot has the fault?

Many people answer "95%", but that is wrong. Imagine 10,000 robots. 100 of them have the fault, and 95 of those raise an alarm. 9,900 are healthy, and 5% of them make 495 false alarms. There are 590 alarms in all, and only 95 are true, about 16%. The sensor is good, but the fault is rare, so the false alarms of the many healthy robots outnumber the true ones.

This calculation is Bayes' rule. In this lesson we write it down in general, see what happens after more alarms, and write the code that updates a robot's belief.

## Probability in brief

From statistics you know probability as the frequency of events. In this module we look at it through the agent's eyes: probability says how strongly the agent believes a statement whose truth it does not know. The calculus is the same.

### Variables and distributions

A **random variable** describes a part of the world that the agent does not know for certain, for example *Fault* (true or false) or *Reading* (alarm or silence). In this lesson variables have two values. We write the event *Fault* = true as *f* and *Fault* = false as ¬*f*.

The probability of an event is a number from 0 to 1. The probabilities of all values of a variable sum to 1, so P(¬*f*) = 1 − P(*f*). The **distribution** of a variable gives the probability of each of its values. In code we write it as a dict, for example `{"fault": 0.01, "healthy": 0.99}`.

### Joint, marginal and conditional distributions

The **joint distribution** of two variables gives the probability of every combination of their values. For two binary variables it is a 2 × 2 table whose cells sum to 1. In the worked example below the variables are *H* (the motor is hot) and *S* (the robot is slow).

The **marginal probability** of one variable comes from summing the joint distribution over the values of the other. In the table it is the sum of a row or a column:

$$P(h) = P(h, s) + P(h, \lnot s).$$

The **conditional probability** P(*h* | *s*) says how strongly we believe *h* once we know that *s* happened. Only the column *s* of the table remains, and we divide its cells by the sum of that column, so that they sum to 1 again:

$$P(h \mid s) = \frac{P(h, s)}{P(s)}, \qquad \text{when } P(s) > 0.$$

Multiplying both sides by P(*s*) gives the **product rule**. It can be written in two ways, depending on which variable we condition on:

$$P(h, s) = P(h \mid s)\, P(s) = P(s \mid h)\, P(h).$$

### Independence

Variables *H* and *S* are **independent** when knowing one does not change the belief about the other: P(*h* | *s*) = P(*h*). Equivalently, P(*h*, *s*) = P(*h*) P(*s*) for every pair of values. The worked example checks this with numbers: a hot motor and slow driving are not independent, because a slow robot more often has a hot motor.

**Conditional independence** is a weaker condition, but a more important one in practice. Two readings of the same sensor are not independent: after one alarm a second one is more likely, because the first made a fault more likely. Once we know whether the robot has a fault, though, the second reading no longer depends on the first, provided the sensor's errors are random. We say that the readings are independent **given** the robot's state:

$$P(o_1, o_2 \mid f) = P(o_1 \mid f)\, P(o_2 \mid f).$$

The update after several readings, later in this lesson, rests on this assumption.

## Bayes' rule

The two forms of the product rule have the same left-hand side. Setting them equal and dividing by P(*e*) gives **Bayes' rule**:

$$P(h \mid e) = \frac{P(e \mid h)\, P(h)}{P(e)}.$$

Here *h* is a hypothesis ("the robot has a fault") and *e* an observation ("the sensor raised an alarm"). The parts of the formula have names:

- P(*h*) is the **prior**: the belief before the observation, for example the fault rate across the whole fleet;
- P(*e* | *h*) is the **likelihood**: how often hypothesis *h* produces observation *e*. It describes the sensor. We usually know it from the manufacturer's tests or from the repair history;
- P(*h* | *e*) is the **posterior**: the belief after the observation;
- P(*e*) is the probability of the observation, computed over all hypotheses.

The rule turns knowledge around. We know the sensor in the direction "fault → alarm", and we ask in the direction "alarm → fault".

### Normalization

We rarely know P(*e*) directly, and we do not have to. It is enough to compute the numerator P(*e* | *h*) P(*h*) for every hypothesis and then divide all numerators by their sum:

$$P(h \mid e) = \alpha\, P(e \mid h)\, P(h), \qquad \alpha = \frac{1}{\sum_{h'} P(e \mid h')\, P(h')}.$$

The constant α is the **normalization constant**. The sum in the denominator is exactly P(*e*), so the result is the same as with Bayes' rule. This way works for any number of hypotheses, for example three possible causes of slow driving. If the observation is impossible under every hypothesis, all numerators are zero and there is nothing to normalize. Then the model or the observation is wrong, and the program should say so instead of carrying on.

## The base rate

The prior is often a **base rate**: how often a hypothesis occurs at all. People judging an alarm focus on the sensor ("it detects 95% of faults") and ignore the base rate. This is **base rate neglect**, one of the best studied mistakes in reasoning about probability.

The mistake is easier to see when we turn probabilities into **natural frequencies**, that is, numbers of robots:

```mermaid
flowchart TD
    A["10,000 robots"] --> B["100 with the fault"]
    A --> C["9,900 healthy"]
    B --> D["95 alarms"]
    B --> E["5 without an alarm"]
    C --> F["495 alarms"]
    C --> G["9,405 without an alarm"]
```

Of the 590 alarms only 95 are true: 95 / 590 ≈ 0.161. If 5% of robots had the fault, 475 of 950 alarms would be true, that is half. The same sensor and the same alarm give a very different answer at a different base rate.

## Several readings

A robot whose sensor raised an alarm often gets a second reading. The posterior after the first reading then becomes the prior for the second:

$$P(h \mid e_1, e_2) = \alpha\, P(e_2 \mid h)\, P(h \mid e_1).$$

This is allowed if the readings are independent given the hypothesis. Then the result after all readings is α P(*h*) ∏<sub>*i*</sub> P(*e*<sub>*i*</sub> | *h*), so the order of the readings does not matter. In the alarm example the first alarm lifts the belief from 0.01 to 0.161, and the second to 0.785.

The assumption can be false. If the sensor's lens is dirty, the sensor raises an alarm at every reading, whether the robot has a fault or not. The second alarm then brings no new information, and an update computed as for independent readings is overconfident. Experiment 3 shows by how much.

### Pseudocode

```text
function NORMALIZE(dist) returns a distribution
    total ← the sum of the values of dist
    if total = 0 then error "nothing to normalize"
    return a new table with dist[h] / total for every h

function POSTERIOR(prior, likelihood, e) returns a distribution
    return NORMALIZE({h: prior[h] × likelihood[h][e] for every h in prior})

function UPDATE-ALL(prior, likelihood, observations) returns a distribution
    belief ← prior
    for each e in observations do                  ▷ readings independent given h
        belief ← POSTERIOR(belief, likelihood, e)  ▷ the posterior is the next prior
    return belief
```

### Limitations

- **Where the numbers come from.** The prior and the likelihood have to come from somewhere: the repair history, sensor tests, the manufacturer's data. Bayes' rule will not warn you that the numbers are wrong. It computes a correct result for a wrong model.
- **Independent readings.** The step-by-step update assumes that the sensor's errors are random. If they repeat, the result is overconfident.
- **The number of variables.** In this lesson there are a few hypotheses and we list them all. The joint distribution of *n* binary variables has 2<sup>*n*</sup> cells, so with many variables it has to be written more compactly. That is the subject of lesson 6.2.

## Trace it by hand

### Worked example: a joint table

<!-- generated:joint-table example=joint_worked lang=en -->
H: the motor is hot. S: the robot is slow.

| | S | ¬S | Total |
|---|---|---|---|
| H | 0.1 | 0.05 | 0.15 |
| ¬H | 0.15 | 0.7 | 0.85 |
| Total | 0.25 | 0.75 | 1 |

- P(H) = P(H, S) + P(H, ¬S) = 0.1 + 0.05 = 0.15
- P(S) = P(H, S) + P(¬H, S) = 0.1 + 0.15 = 0.25
- P(H | S) = P(H, S) / P(S) = 0.1 / 0.25 = 0.4
- P(H | ¬S) = P(H, ¬S) / P(¬S) = 0.05 / 0.75 ≈ 0.067

P(H) · P(S) = 0.15 · 0.25 = 0.0375, while P(H, S) = 0.1. The product differs from P(H, S), so H and S are not independent.
<!-- /generated -->

Knowing that the robot is slow lifts the probability of a hot motor from 0.15 to 0.4. Knowing that it drives normally lowers it to about 0.067.

### Worked example: the fault sensor's alarm

<!-- generated:bayes-update example=alarm_worked lang=en -->
Hypotheses and the sensor model:

| Hypothesis | P(hypothesis) | P(alarm \| hypothesis) | P(silence \| hypothesis) |
|---|---|---|---|
| fault | 0.01 | 0.95 | 0.05 |
| healthy | 0.99 | 0.05 | 0.95 |

Readings in order: alarm, alarm.

**Reading 1: alarm.**

| Hypothesis | Before the reading | P(alarm \| hypothesis) | Product | After the reading |
|---|---|---|---|---|
| fault | 0.01 | 0.95 | 0.0095 | ≈ 0.161 |
| healthy | 0.99 | 0.05 | 0.0495 | ≈ 0.839 |
| Sum | | | 0.059 | 1 |

Of 10,000 robots, 100 have the fault and 95 of them raise an alarm. 9,900 are healthy and 495 of them raise an alarm. So 95 + 495 = 590 robots raise an alarm, and 95 of them have the fault: 95 / 590 ≈ 0.161.

**Reading 2: alarm.**

| Hypothesis | Before the reading | P(alarm \| hypothesis) | Product | After the reading |
|---|---|---|---|---|
| fault | ≈ 0.161 | 0.95 | ≈ 0.153 | ≈ 0.7848 |
| healthy | ≈ 0.839 | 0.05 | ≈ 0.0419 | ≈ 0.2152 |
| Sum | | | ≈ 0.1949 | 1 |

After all readings P(fault) ≈ 0.785.
<!-- /generated -->

The sum of the products in the first table, 0.059, is P(alarm): how often the sensor raises an alarm across the whole fleet. The "After the reading" column of the first table enters the second as "Before the reading". If 5% of robots had the fault, the same first alarm would give 0.5.

### Your turn

**Exercise 1.** After a pipe burst, water stands on some cells of a hall. A robot has a moisture sensor that reads "wet" or "dry". For a random cell of the hall, the joint distribution of water *W* and a "wet" reading *R* is:

<!-- generated:joint-table example=joint_exercise lang=en show=inputs -->
W: water stands on the cell. R: the moisture sensor reads “wet”.

| | R | ¬R |
|---|---|---|
| W | 0.18 | 0.02 |
| ¬W | 0.08 | 0.72 |
<!-- /generated -->

Fill in `task.py`:

- `P_WATER`: P(*W*);
- `P_READING`: P(*R*);
- `P_WATER_GIVEN_READING`: P(*W* | *R*);
- `P_WATER_GIVEN_NO_READING`: P(*W* | ¬*R*).

**Exercise 2.** 10% of robots have a lidar fault. The lidar sensor raises an alarm for 80% of robots with the fault and for 20% of healthy ones:

<!-- generated:bayes-update example=alarm_exercise lang=en show=inputs -->
Hypotheses and the sensor model:

| Hypothesis | P(hypothesis) | P(alarm \| hypothesis) | P(silence \| hypothesis) |
|---|---|---|---|
| fault | 0.1 | 0.8 | 0.2 |
| healthy | 0.9 | 0.2 | 0.8 |

Readings in order: alarm, alarm.
<!-- /generated -->

The readings are independent given the robot's state. Fill in `task.py` with the probability of a lidar fault:

- `AFTER_ONE_ALARM`: after one alarm;
- `AFTER_TWO_ALARMS`: after two alarms;
- `AFTER_ALARM_AND_SILENCE`: after an alarm followed by a silence.

## Properties

| | Bayesian update |
|---|---|
| Result | a distribution: values from 0 to 1 that sum to 1 |
| Cost of one reading | O(*k*) operations for *k* hypotheses |
| Order of readings | does not matter if readings are independent given the hypothesis |
| A hypothesis with prior 0 | stays at 0, whatever the readings |
| A reading equally likely under every hypothesis | does not change the belief |
| A reading impossible under every hypothesis | an error: nothing to normalize |

## Common mistakes

1. **Forgetting the prior.** `posterior` normalizes the likelihoods alone. After an alarm it gives 0.95 instead of 0.161, which is exactly base rate neglect.
2. **Products not normalized.** `posterior` returns the products of prior and likelihood. They do not sum to 1, and after a few readings they shrink almost to zero.
3. **Dividing by the largest value.** `normalize` divides by the maximum instead of the sum. The proportions are right, but the values do not sum to 1.
4. **Normalizing in place.** `normalize` changes the dict it was given. Code that still needs the old values, for example a prior to compare with, gets different numbers.
5. **Zeros instead of an error.** When all values are zero, `normalize` returns zeros. Such a "distribution" does not sum to 1, and the program carries on as if nothing happened.
6. **Starting every reading from the prior.** `update_all` computes the posterior of each reading from the prior instead of from the result of the previous reading. Only the last reading then counts.
7. **Changing the prior.** `update_all` multiplies and divides the values of the `prior` dict it was given instead of a copy. The result is right, but the code that called the function loses its prior.

The lesson's tests catch each of these mistakes.

## Task

### Part A: by hand

Fill in the constants of both exercises in "Your turn" in `task.py`. Round the probabilities to three decimal places and write them with a decimal point, for example `0.125`. The tests accept an error of up to 0.002.

### Part B: implementation

Implement three functions in `task.py`, following the pseudocode:

- `normalize(dist)`: a new dict with the same keys, in which every value is divided by the sum of the values. When all values are zero, it raises an error (`ValueError`, or the `ZeroDivisionError` of a plain division). It does not change `dist`;
- `posterior(prior, likelihood, observation)`: Bayes' rule with normalization;
- `update_all(prior, likelihood, observations)`: the belief after all readings, computed one reading at a time. With no readings it returns the prior's probabilities. It does not change the `prior` dict.

A distribution is a dict {hypothesis: probability}, for example `{"fault": 0.01, "healthy": 0.99}`. Hypotheses can be any values that work as dict keys. A likelihood is a dict of dicts: `likelihood[h][e]` is P(*e* | *h*), for example `likelihood["fault"]["alarm"]`.

The tests check:

- `normalize` on examples with one, two and three values, with a zero and with keys that are not strings, and that it raises an error for all zeros and does not change its argument;
- `posterior` on examples with two and three hypotheses, including a reading equally likely under every hypothesis and a hypothesis with prior 0, and that a reading impossible under every hypothesis ends in an error;
- `update_all` after several readings, with no readings and in every order of the same readings, that it agrees with your `posterior` applied reading by reading, and that it does not change the prior.

`task.py` does not import `introai.probability.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/06_uncertainty/01_bayes_rule
```

Start with `normalize`, then write `posterior`, and finally `update_all`.

### Acceptance criteria

- All of the lesson's tests pass.
- You can explain with natural frequencies why only about 16% of robots have the fault after one alarm.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **How `update_all` computes.** You may update reading by reading, multiply all likelihoods first, or add logarithms. The result is what counts.
- **The kind of error for all zeros**, as long as it is `ValueError` or `ZeroDivisionError`.
- **The assumption of independent readings.** The code always makes it. Whether it holds in a given situation is for you to judge (experiment 3).
- **Understanding.** Passing tests do not prove that you can explain where the 16% comes from.
- **Ways around the import ban.** The test detects a plain import of `introai.probability.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. How does the probability of a fault after an alarm depend on the base rate, for three sensors?
2. How many alarms in a row lift the probability of a fault above 0.99?
3. What happens when the sensor's errors repeat (a dirty lens)?
4. Your turn: your own sensor and your own readings.

## Review questions

1. A sensor detects 99% of faults and gives 1% false alarms. Can you be sure of a fault after one alarm? What does it depend on?
2. A technician says: "the sensor detects 95% of faults, so an alarm means a fault with 95% certainty". What mistake is that? How would you convince the technician with numbers of robots?
3. Two readings are independent given the robot's state, but dependent without that condition. Explain with alarms where the dependence comes from.
4. A hypothesis has prior 0. What happens to it after any number of readings? What does that mean for choosing a prior?
5. Why does normalization give the same result as dividing by P(*e*) in Bayes' rule? When is normalization more convenient?

## If you get stuck

<details>
<summary>Hint 1: normalize</summary>

Compute `total = sum(dist.values())`. If `total == 0`, raise a `ValueError`. Otherwise return a new dict `{key: value / total for key, value in dist.items()}`.

</details>

<details>
<summary>Hint 2: posterior</summary>

Go over the keys of the prior. For each hypothesis `h` compute the product `prior[h] * likelihood[h][observation]` and collect the products in a dict. Then call `normalize` on it.

</details>

<details>
<summary>Hint 3: update_all</summary>

Start from a copy of the prior, `belief = dict(prior)`. For each reading, replace `belief` with `posterior(belief, likelihood, observation)`. Return `belief`.

</details>

## Key takeaways

- A conditional probability is a cell of the joint table divided by the sum of its column or row.
- Bayes' rule: the posterior is proportional to the likelihood times the prior. Normalization sets the constant.
- For a rare hypothesis even a good sensor gives mostly false alarms. Natural frequencies help to see it.
- Readings independent given the hypothesis can be taken into account one by one, in any order. The posterior of one reading is the prior of the next.
- Errors that repeat break this assumption, and the agent becomes overconfident.

## What next

- After your own attempt, compare with the solution and answers in [solutions/06_uncertainty/01_bayes_rule/](../../../solutions/06_uncertainty/01_bayes_rule/).
- Lesson 6.2 takes many variables at once: faults, symptoms and how they depend on each other. The joint distribution then grows exponentially, and a Bayesian network writes it compactly.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, ch. 12 (uncertainty, the joint distribution, independence, Bayes' rule).
- D. Kahneman, A. Tversky, "On the psychology of prediction", *Psychological Review* 80(4), 1973, pp. 237–251 (base rate neglect).
- G. Gigerenzer, U. Hoffrage, "How to improve Bayesian reasoning without instruction: Frequency formats", *Psychological Review* 102(4), 1995, pp. 684–704 (natural frequencies).
