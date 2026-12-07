**English** | [Polski](answers.pl.md)

# Lesson 6.5 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/06_uncertainty/05_value_of_information/README.md).

## Part A

```python
EU_WITHOUT = -11.8
BEST_WITHOUT = "ramp"
EU_WITH = -6.4
VPI = 5.4
CHECK_WORTH_6_MIN = False
```

<!-- generated:vpi-table example=vpi_exercise lang=en -->
| State | P(state) | `ramp` | `lift` |
|---|---|---|---|
| `dry` | 0.7 | −4 | −12 |
| `slippery` | 0.3 | −30 | −12 |
| EU | | −11.8 | −12 |

Without information: the best action is `ramp`, EU = −11.8.

With perfect information we first learn the state, then choose the best action for that state:

| State | P(state) | Best action | Utility |
|---|---|---|---|
| `dry` | 0.7 | `ramp` | −4 |
| `slippery` | 0.3 | `lift` | −12 |

EU with information = 0.7 · (−4) + 0.3 · (−12) = −6.4.

VPI = EU with information − EU without information = −6.4 − (−11.8) = 5.4.
<!-- /generated -->

Without information the ramp gives 0.7 · (−4) + 0.3 · (−30) = −2.8 − 9 = −11.8, and the lift always −12, so the robot chooses the ramp. With information, on a dry ramp it takes the ramp (−4), and on a slippery one the lift (−12): 0.7 · (−4) + 0.3 · (−12) = −2.8 − 3.6 = −6.4. The value of the information is −6.4 − (−11.8) = 5.4 minutes. A question whose answer comes after 6 minutes costs more than it is worth, so it does not pay off. The robot does better by taking the ramp at once.

## Part B

The reference solution follows the lesson's pseudocode. `value_of_information` skips values with probability 0, for which `decide` could raise an error. `best_test` goes through the tests in order and changes its choice only for a strictly larger surplus.

Alternatives:

- [vpi_with_a_comprehension.py](alternatives/vpi_with_a_comprehension.py) computes the sum over the values of the variable in one `sum(...)` expression;
- [best_test_with_max.py](alternatives/best_test_with_max.py) computes the surplus of every unknown test and takes `max` with a key. `max` returns the first of equal elements, so the tie rule holds.

## Review questions

### 1. Why VPI is never negative

With the information the agent can always choose the same action as without it, so on average it does not lose. Formally: the average of the best actions for each result, Σ P(*x* | **e**) · max<sub>*a*</sub> EU(*a* | **e**, *x*), is at least the best action for the average, max<sub>*a*</sub> Σ P(*x* | **e**) · EU(*a* | **e**, *x*) = EU(α | **e**). A particular result can bring bad news, though. With a red light the best repair has EU ≈ −79.2. The result "the charger is broken" lowers it to about −90.9, and the result "the charger is fine" raises it to −50. On average, weighted by the probabilities of the two results, the gain is 22.6 minutes.

A good answer includes:

- that with the information one can choose the same as without it, so on average nothing is lost (or the inequality between the average of maxima and the maximum of averages);
- that a single result can lower the expected utility; only the average is non-negative.

### 2. The battery test with all four symptoms

With all four symptoms the full service is best, and it stays best whatever the battery test shows. When the battery is worn, the slow driving and the hot motor still point to an overload. When it is fine, the power fault points to the charger, and the motor is probably overloaded too. Either way the robot most likely has two faults, and a single cheap repair removes only one. The test's result does not change the decision, so it is worth nothing, although we do not know whether the battery is worn (experiment 1).

A good answer includes:

- that the decision is the same for both test results;
- the lesson: information is worth only as much as it can change the decision, not as much as it reduces ignorance.

### 3. Two tests worth something only together

An example: the robot must go to one of two ramps, and the open one is given by the parity of two independent switches: ramp A when both are in the same position, ramp B when they differ. Each switch is on with probability 0.5. Knowing one switch says nothing about the parity, so each test alone is worth 0. Knowing both points to the open ramp with certainty. Myopic selection computes the value of each test alone, sees 0 minus the cost, a negative number, and runs no test. A pair of tests would pay off, but it will not notice. In the lesson's diagnostics network no such case occurs (experiment 4), although pairs worth more together than apart are common.

A good answer includes:

- an example in which only both variables together say something about the decision (an "either-or" dependence, parity);
- that myopic selection stops testing, because no test alone covers its cost.

### 4. A test that can be wrong

It is worth at most as much as a perfect test, usually less. Whoever knows the variable's true value can make every decision that someone who knows the unreliable test's result could make. They could even "spoil" their own knowledge by adding random errors. The value of an unreliable test is computed with the same formula, except that the variable is the test's result, which depends on the battery's state the way a symptom does in the network. When the test's errors change no decision, the two values are equal.

A good answer includes:

- that an unreliable test is worth no more than a perfect one;
- the reason: with perfect knowledge one can do everything one can do with unreliable knowledge;
- that it is computed with the same formula, with the variable "the test's result".

### 5. A test drive next to people

Adding minutes to the cost pretends that the risk to people can be traded for the technician's time, and it is borne by others, who do not choose the test. It is better to treat safety as a constraint: test drives only in a separate area or under supervision. Within that constraint the value of a test can still be computed. The rules are set by the person responsible for safety in the warehouse, not by the model. Sometimes it is the other way round: some tests are mandatory whatever their value of information, because regulations require them.

A good answer includes:

- that a risk to people cannot simply be converted into minutes, and that others bear it;
- a constraint (where and when testing is allowed) instead of a cost alone;
- who sets the rules.

## Notebook measurements

Reference version, the same computer as for the earlier lessons.

| Measurement | Result |
|---|---|
| Experiment 1, VPI of the tests (motor / drive / battery / charger / charging): no symptoms | 0 / 0.5 / 7.6 / 2.3 / 0; no test pays off |
| Experiment 1, red light | 4.5 / 0 / 21.7 / 22.6 / 0; best `test_charger` (surplus 12.6) |
| Experiment 1, light and slow charging | 4.6 / 0 / 66.9 / 68 / —; best `test_charger` (surplus 58) |
| Experiment 1, slow robot | 0 / — / 28.6 / 7.7 / 1.6; best `test_battery` (surplus 18.6) |
| Experiment 1, slow robot and hot motor | — / — / 4.2 / 1.6 / 0; no test pays off |
| Experiment 1, all four symptoms | — / — / 0 / 0 / —; no test pays off |
| Experiment 2, before the first test (light, normal driving): VPI − cost | motor 1 − 2; battery 21.9 − 10; charger 15.2 − 10; charging 0 − 15 |
| Experiment 2, after the battery test (worn) | motor 0 − 2; charger 1.7 − 10; charging 0 − 15; repair: `replace_battery` |
| Experiment 3, 605 robots: no tests | 47.5 min lost, 0 min of tests, a fault remains in 15.0% of robots |
| Experiment 3, tests chosen by `best_test` | 33.4 min lost, 9.4 min of them tests; a fault remains in 3.5% |
| Experiment 3, every test | 57.3 min lost, 37 min of them tests; a fault remains in 1.0% |
| Experiment 3, the first test in the policy with `best_test` | no test 305, `test_battery` 153, `test_charger` 147 |
| Experiment 3, robots with no test in the policy with `best_test` | all 305 drive slowly without a red light |
| Experiment 4, red light | battery test 21.7; charging test 0; both together 37.4 |
| Experiment 4, 81 sets of symptoms | 134 pairs of tests worth more together than apart; 0 sets in which only a pair pays off |
| Experiment 5, default costs | as in experiment 3 |
| Notebook running time | about 15 s per language |

In experiment 3 running every test almost always leads to the right repair, but 37 minutes of tests per robot is more than the mistakes of the policy with `best_test` cost. All the robots that drive slowly without a red light get no test. Their most common cause is an overloaded motor, and its repair, reducing the load, is cheap. No test changes that decision often enough to cover its cost.
