**English** | [Polski](answers.pl.md)

# Lesson 6.3 — answers

Look here only after your own attempt. The exercises are in the [lesson](../../../modules/06_uncertainty/03_expected_utility/README.md).

## Part A

```python
EU_SAFE = -10.0
EU_SHORTCUT = -10.3
BEST = "safe"
BREAK_EVEN = 0.429
```

<!-- generated:eu-table example=shortcut_exercise lang=en -->
| State | P(state) | `safe` | `shortcut` |
|---|---|---|---|
| `open` | 0.55 | −10 | −4 |
| `blocked` | 0.45 | −10 | −18 |
| EU | | −10 | −10.3 |

The most likely state: `open`, P = 0.55. The best action: `safe`, EU = −10.
<!-- /generated -->

EU(shortcut) = 0.55 · (−4) + 0.45 · (−18) = −2.2 − 8.1 = −10.3, and the safe route always gives −10. The shortcut is open more often than blocked, and still the safe route wins: a blocked shortcut loses so much time that the gain of an open one does not make up for it. Both routes are equally good when (1 − *p*) · (−4) + *p* · (−18) = −10, that is *p* = (10 − 4) / (18 − 4) = 6/14 = 3/7 ≈ 0.429. At 0.45 we are just above the threshold.

## Part B

The reference solution follows the lesson's pseudocode. `expected_utility` sums the products over the states of the distribution. `best_action` goes over the actions in order and changes its choice only for a strictly higher expected utility. `repair_utility` checks whether the set `faults - repair.fixes` is empty.

Alternatives:

- [best_action_with_max.py](alternatives/best_action_with_max.py) uses `max` with a key. `max` returns the first of equal elements, so the tie rule is kept;
- [repair_utility_with_issubset.py](alternatives/repair_utility_with_issubset.py) asks whether the robot's faults are a subset of the faults the repair fixes (`faults <= repair.fixes`). It is the same condition written differently.

## Review questions

### 1. The best action and the most likely state

An action that is the best for one state can be very bad in the others, and those have their probabilities too. With a red light and slow charging the most likely state is {*charger_fault*} (0.414), but a worn battery is almost as likely (0.398). Replacing the battery costs 30 minutes, repairing the charger 60. The chance that some fault remains after the repair is similar for both (0.542 and 0.526), so the cheaper repair wins: EU = −138.4 against −165.3.

A good answer includes:

- that EU takes all states into account, not only the most likely one;
- a numerical example from the lesson (the light and the charging) or your own.

### 2. The general threshold

(1 − *p*) · (−*t*<sub>fast</sub>) + *p* · (−*t*<sub>slow</sub>) = −*t*<sub>safe</sub> gives

*p*\* = (*t*<sub>safe</sub> − *t*<sub>fast</sub>) / (*t*<sub>slow</sub> − *t*<sub>fast</sub>).

The shortcut pays off when *p* < *p*\*. The longer a blocked shortcut takes, the larger the denominator and the lower the threshold. With a very long blockage even a small chance of one rules the shortcut out. If an open shortcut is not faster than the safe route, the threshold is 0 or negative and the shortcut never pays off.

A good answer includes:

- the formula for *p*\*;
- that the threshold falls as *t*<sub>slow</sub> grows.

### 3. Insurance

It is not irrational. The MEU principle is about utility, not money. For a warehouse, losing the whole building is much worse than its amount suggests: it means bankruptcy, not just a smaller profit. The utility of money is therefore concave. A sure premium lowers it slightly, and a large loss lowers it enormously. With such a utility, insurance can have a higher expected utility although it has a lower expected value in money.

A good answer includes:

- the difference between the expected value of money and expected utility;
- concave utility or risk aversion.

### 4. A rule that is too cautious

The rule counts one cell for entering. But a dry cell opens the way to more cells, often many. The real gain of entering is therefore larger than 1, and the threshold should be higher too. In experiment 3 at *C* = 5 the rule gives a threshold of about 0.17. Frontier cells have a risk of 0 or at least 0.2, so with this threshold the robot takes no risk at all and gains 10.1 new cells on average. A threshold of 0.33 gives a score of 11.9. At *C* = 20 and 100 a short circuit is so expensive that even many gained cells do not balance it, and the rule is right. A better decision would have to estimate the value of future moves, that is, reason about a sequence of decisions, not one. That is what [module 8](../../../modules/08_reinforcement_learning/README.md) is about.

A good answer includes:

- that the rule counts one move and does not see the cells that entering opens up;
- that with an expensive short circuit this does not matter;
- what a better decision would have to take into account: future moves.

### 5. Who sets the costs

The warehouse's management knows the cost of downtime best, because it knows what a lost shift costs. The cost of a short circuit is not only a broken robot: it can mean a danger to people and a break in other people's work. When a robot works next to people, their safety cannot be fairly converted into minutes, and those who bear the risk usually do not set the numbers in the model. Then, instead of just a sum of expected losses, hard constraints are used (for example "never enter a cell with a risk above 1% when people are nearby"), and decisions must be transparent, with someone answering for them. Module 9 returns to this.

A good answer includes:

- who knows the costs and who bears the risk, and that they are not always the same people;
- that a danger to people cannot simply be added to minutes;
- constraints or accountability as a complement to the MEU principle.

## Notebook measurements

The reference version, the same computer as for the earlier lessons.

| Measurement | Result |
|---|---|
| Experiment 1, slow driving and a red light: the best repair | `wait` up to about 59 min of downtime, `replace_battery` from about 59 to about 338 min, `full_service` above |
| Experiment 2, P(state) with a red light and slow charging | {*charger_fault*} 0.414; {*battery_worn*} 0.398; no faults 0.060; the other states 0.128 together |
| Experiment 2, EU: `wait` / `replace_battery` / `repair_charger` / `reduce_load` / `full_service` | −188.0 / −138.4 / −165.3 / −191.7 / −150.0 |
| Experiment 3, `best_action` for entering: enters while *p* ≤ … at *C* = 2 / 5 / 20 / 100 | 0.333 / 0.166 / 0.047 / 0.009 (the rule 1 / (1 + *C*): 0.333 / 0.167 / 0.048 / 0.010) |
| Experiment 3, 200 halls 5 × 5, threshold 0 (or 0.010–0.167) | 10.1 new cells, never drowns |
| Experiment 3, threshold 0.2 / 0.333 / 0.5 / 1 | 11.5 / 14.1 / 14.5 / 14.6 cells; drowns in 16% / 44% / 52% / 64% of the halls |
| Experiment 3, the best score for *C* = 2 / 5 / 20 / 100 | threshold 0.5 (13.4) / 0.333 (11.9) / 0 (10.1) / 0 (10.1) |
| Experiment 4, the decision changes in 200 networks changed by ±20% | red light 0; the light and slow charging 28 (to `repair_charger` or `full_service`); slow robot 0; slow robot and the light 0; all four symptoms 0 |
| Running time of the notebook | about 16 s per language version |

In experiment 1 the switching points come from the distribution of faults. Waiting and replacing the battery differ only in the state {*battery_worn*} (P ≈ 0.511), so the replacement starts to pay off when 0.511 · downtime > 30 minutes. In experiment 4 only the decision in which two repairs have close expected utilities changes (experiment 2). That does not make the uncertain decision a bad one. It only means that for these symptoms the choice between the repairs makes little difference, and better tables or an extra test could settle it (the value of information, lesson 6.5).
