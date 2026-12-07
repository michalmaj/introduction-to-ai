**English** | [Polski](README.pl.md)

# Lesson 6.5 — Value of information

**Optional** · Prerequisites: 6.3 Decisions under uncertainty (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- compute the value of perfect information (VPI) for a decision with two states and for a robot repair decision;
- explain why information is worth as much as it can change a decision, and why its value is never negative;
- compare the value of a test with its cost and decide whether to run it;
- describe myopic test selection and its limitations;
- implement the value of information and the choice of the best test on the diagnostics network.

## The problem

A technician stands next to a robot whose battery light is red. They already know how to choose a repair under uncertainty: with the light alone, replacing the battery pays off best. Before repairing anything, though, they can check something. Measuring the motor's temperature takes 2 minutes, a test drive 5, a battery test and a charger test 10 each, and a charging test 15. Each test costs time, and its result may change the repair decision. Which test should they run? Or none?

Running every test almost always leads to the right repair, but costs 42 minutes per robot. Running none costs nothing, but some robots get the wrong repair and lose a shift. We need a measure that says what a test's result is worth before we learn it.

If you did lesson 5.3: the expert system asked only about the observations needed by the rule under study, in the order of the rules in the file. It did not compute what an answer was worth or what getting it cost. The value of information chooses the question from numbers: first the one whose value exceeds its cost the most.

## Intuition

The safe route takes 9 minutes. The shortcut takes 5 minutes when it is open and 20 minutes when it is blocked, and it is blocked on 20% of trips. Without more knowledge the robot takes the shortcut and loses 8 minutes on average.

Suppose a camera by the loading zone shows whether the shortcut is clear. When it is clear (80% of trips), the robot takes the shortcut in 5 minutes. When it is blocked (20%), the robot takes the safe route in 9 minutes. On average that is 0.8 · 5 + 0.2 · 9 = 5.8 minutes. Looking at the camera saves 8 − 5.8 = 2.2 minutes per trip on average. If checking the camera takes 1 minute, it pays off. If it takes 3 minutes, it does not.

The camera is worth something only because it sometimes changes the decision: with the shortcut blocked, the robot chooses a different route. If the shortcut were always better, even when blocked, the camera's picture would be worth nothing.

## The value of perfect information

The agent knows the observations **e** and has to make a decision. If it decided at once, it would choose the best action α, with the expected utility EU(α | **e**) (lesson 6.3). But it can first learn the exact value of a variable *X*. If it learned *X* = *x*, it would choose the best action α<sub>*x*</sub> given the observations **e** and *X* = *x*. Before the test it does not know the result, so it averages over the possible results, weighting them by their probability given what it already knows:

$$VPI_{\mathbf{e}}(X) = \sum_{x} P(X = x \mid \mathbf{e}) \cdot EU(\alpha_x \mid \mathbf{e}, X = x) \;-\; EU(\alpha \mid \mathbf{e}).$$

This is the **value of perfect information** (VPI). The information is "perfect" because the test shows the true value of *X* without errors. The weights are P(*X* = *x* | **e**), not P(*X* = *x*). A charger fault has the prior probability 0.02, but with a red light and slow charging it is much more common, and its test is worth much more.

On the diagnostics network, the distribution of a variable given the observations comes from the enumeration of lesson 6.2, and the best repair given the observations from the rule of lesson 6.3. In code these two come as functions: `ask(network, variable, evidence)` and `decide(evidence)`.

## Information is worth as much as it can change the decision

With all four symptoms the best repair is a full service. A battery test could show that the battery is worn or that it is fine, but either way the full service stays the best. So the expected utility after the test is the same as without it, and VPI = 0, although we do not know whether the battery is worn.

In general:

- **VPI is never negative.** An agent with the information can always choose the same action as without it, so on average it does not lose. A particular result can bring bad news and lower the expected utility, but on average over all results knowing does not hurt.
- **VPI = 0 when no possible result changes the decision.**
- **VPI is large when the decision is uncertain and the result can change it**, and a mistake is costly. With a red light, the charger test is worth 22.6 minutes: when the charger is broken it is better to repair it, and when it is fine, to replace the battery.

## The cost of a test and the choice of a test

A test that costs *c* pays off when VPI > *c*. A technician with several tests can choose the one with the largest surplus VPI − *c*, if it is positive, learn the result, compute the values of the remaining tests again, and repeat until no test pays off. Then they decide.

This is **myopic** test selection. It makes each decision about a test as if it were the last test. It is simple and often works well: in experiment 3 on 605 robots it loses 33.4 minutes per robot on average (9.4 of them on tests), while deciding without tests loses 47.5 minutes and running every test 57.3 minutes.

### Pseudocode

```
function VALUE-OF-INFORMATION(network, e, X, ask, decide):
    now ← the EU of decide(e)
    later ← 0
    for each pair (x, p) in ask(network, X, e):
        later ← later + p · the EU of decide(e ∪ {X = x})
    return later − now

function BEST-TEST(network, e, tests, ask, decide):
    best ← none
    for each test (name, X, cost) in order:
        if X is in e: skip it
        surplus ← VALUE-OF-INFORMATION(network, e, X, ask, decide) − cost
        if surplus > 0 and (best is none or surplus > the surplus of best):
            best ← (name, surplus)
    return best
```

The order of the tests breaks ties: the first one wins.

## The limits of myopia

The values of tests do not add up. With a red light alone the charging test is worth 0: slow charging happens both with a worn battery and with a charger fault, so on its own it does not change the decision. The battery test is worth 21.7 minutes. Both tests together, however, are worth 37.4 minutes, more than the sum (experiment 4). Once something is known about the battery, slow charging points to the charger or rules it out.

Myopic selection computes the values again after each result, so here it loses nothing: it runs the battery test first, then checks whether the charging test is now worth something. It goes wrong when no test pays off alone but two do together. Then myopic selection stops testing too early. In this network with these costs no such case occurs: experiment 4 searches all 81 sets of symptoms and finds none. In other problems it happens. Then whole sequences of tests have to be assessed, and there are exponentially many of them.

## Limitations

- **Perfect and imperfect information.** A test in this lesson shows the true value of a variable. A real test can be wrong. Such a test is worth at most as much as a perfect test. Its value is computed with the same formula, except that *X* is the test's result, not the fault itself. This is how measuring the temperature works: `motor_hot` is an unreliable symptom of an overloaded motor.
- **Myopia.** Choosing one test at a time can miss tests that pay off only together (the section above).
- **The model's numbers.** VPI depends on the network's tables and the repairs' costs. When the numbers are wrong, the values of the tests are wrong too.
- **Who pays for a test.** Here a test costs only the technician's minutes. A test drive next to people, or stopping a line, costs others too, and some tests are mandatory whatever their value of information, e.g. for safety.

## Trace it by hand

### Worked example: a camera at the shortcut

The robot chooses between the safe route and the shortcut of lesson 6.3. A camera shows whether the shortcut is clear:

<!-- generated:vpi-table example=vpi_worked lang=en -->
| State | P(state) | `safe` | `shortcut` |
|---|---|---|---|
| `open` | 0.8 | −9 | −5 |
| `blocked` | 0.2 | −9 | −20 |
| EU | | −9 | −8 |

Without information: the best action is `shortcut`, EU = −8.

With perfect information we first learn the state, then choose the best action for that state:

| State | P(state) | Best action | Utility |
|---|---|---|---|
| `open` | 0.8 | `shortcut` | −5 |
| `blocked` | 0.2 | `safe` | −9 |

EU with information = 0.8 · (−5) + 0.2 · (−9) = −5.8.

VPI = EU with information − EU without information = −5.8 − (−8) = 2.2.
<!-- /generated -->

Without information the shortcut wins, but in the state `blocked` it loses 20 minutes. With information the robot avoids that loss and takes the safe route. This change of decision in one state gives the whole value of the information: 0.2 · (20 − 9) = 2.2 minutes.

### Your turn

A robot goes down from a mezzanine by a ramp or by a lift. After the floor is cleaned the ramp may be slippery: with probability 0.3. Going down a dry ramp takes 4 minutes and a slippery one 30 minutes, because the robot drives very slowly. The lift always takes 12 minutes. The robot can ask the cleaning system whether the ramp is slippery now:

<!-- generated:vpi-table example=vpi_exercise lang=en show=inputs -->
| State | P(state) | `ramp` | `lift` |
|---|---|---|---|
| `dry` | 0.7 | −4 | −12 |
| `slippery` | 0.3 | −30 | −12 |
<!-- /generated -->

Fill in `task.py`:

- `EU_WITHOUT` and `BEST_WITHOUT`: the best expected utility without asking, and the action that gives it (`"ramp"` or `"lift"`);
- `EU_WITH`: the expected utility with perfect information;
- `VPI`: the value of the information;
- `CHECK_WORTH_6_MIN`: whether asking pays off if the answer comes after 6 minutes (`True` or `False`).

## Properties

| | Value of perfect information |
|---|---|
| Result | the expected gain from learning a variable before the decision |
| Sign | VPI ≥ 0 |
| VPI = 0 | when no possible result changes the best decision |
| Weights | P(*X* = *x* \| **e**), not P(*X* = *x*) |
| Two tests | the values do not add up: a pair can be worth more or less than the sum |
| Cost of one VPI | one query for the distribution of *X*, and one decision for each value of *X* plus one without *X* |
| Choosing a test | myopic: the largest positive surplus VPI − cost, the first test on a tie |

## Common mistakes

1. **Forgetting the decision without information.** `value_of_information` returns the expected utility with the information and does not subtract the expected utility of deciding now. The result is then negative or meaningless, and information that changes nothing is not worth 0.
2. **Equal weights.** `value_of_information` treats both values of the variable alike instead of weighting them by their probability.
3. **The prior instead of the distribution given the observations.** `value_of_information` asks for P(*X*) without the observations. With a red light and slow charging it then underestimates the chance of a charger fault and misprices its test.
4. **Forgetting the cost.** `best_test` compares the VPIs alone. It then recommends tests that cost more than they are worth.
5. **Always one more test.** `best_test` returns the best test even when its surplus is negative. The technician never stops testing while there is something left to test.
6. **Changing the evidence.** `value_of_information` writes the variable's value into the `evidence` dict it was given. The caller, e.g. `best_test` at the next test, then sees a variable nobody has examined.

The lesson's tests catch each of these mistakes.

## Task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. Expected utilities are minus minutes, so they are negative. Write the numbers rounded to one decimal place. The tests accept an error of up to 0.002.

### Part B: implementation

Implement two functions in `task.py`, following the pseudocode:

- `value_of_information(network, evidence, variable, ask, decide)`: the VPI of `variable` given the observations `evidence`;
- `best_test(network, evidence, tests, ask, decide)`: a tuple (test name, VPI − cost) for the test with the largest positive surplus, or `None` when no test pays off. Skip tests of variables already in `evidence`. On a tie, the test that comes first in `tests` wins.

`evidence` is a dict {variable: `True` or `False`}. `ask(network, variable, evidence)` returns {`True`: *p*, `False`: 1 − *p*}, like `enumeration_ask` in lesson 6.2. `decide(evidence)` returns a tuple (the best action, its expected utility), like `best_action` in lesson 6.3. `tests` is a dict {test name: (variable, cost in minutes)}. Neither function changes `evidence`.

The tests check:

- `value_of_information` on decisions with two states (including one in which the information changes nothing) and on the diagnostics network for several sets of symptoms;
- that the VPI agrees with the reference one, also for random observations, and so is never negative;
- that the weights are probabilities given the observations: cases in which the observations change the chance of a fault a lot;
- `best_test`: the best test that is not the cheapest, skipping a known variable, no test worth its cost, a test cheaper and dearer than its value, an empty set of tests, and a tie in both orders;
- that neither function changes `evidence`.

`task.py` does not import `introai.probability.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/06_uncertainty/05_value_of_information
```

Start with `value_of_information`, then write `best_test`.

### Acceptance criteria

- All of the lesson's tests pass.
- You can explain why with all four symptoms the battery test is worth 0.
- You can explain why running every test loses more minutes than running none, although it leaves a fault less often.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **Values with probability 0.** The tests do not use variables with a value that is impossible given the observations. `decide` could then raise an error; the reference version skips such values.
- **Whether the costs make sense.** The costs of the tests and repairs are examples. What happens with other costs is for you to check in experiment 5.
- **Understanding.** Passing tests do not prove that you can explain why a test can be worth 0.
- **Getting around the import ban.** The test detects a plain import of `introai.probability.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. What each test is worth with different symptoms.
2. When to stop testing: one robot, test after test.
3. Three policies on 605 robots: no tests, tests chosen by `best_test`, and every test.
4. Tests worth more together than apart, and a search over all sets of symptoms.
5. Your turn: your own test costs.

## Review questions

1. Why can the value of perfect information not be negative? Can a particular test result lower the expected utility?
2. With all four symptoms the battery test is worth 0, although we do not know whether the battery is worn. Why?
3. Give an example of two tests each worth 0 on its own but worth a lot together. What will myopic test selection do then?
4. The battery test is sometimes wrong. Is such a test worth more or less than a test that is never wrong? Why?
5. A test drive checks the robot in motion, but the robot then drives next to people. How would you include that in the decision about the test? Is it enough to add a few minutes to its cost?

## If you get stuck

<details>
<summary>Hint 1: value_of_information</summary>

Compute `now = decide(evidence)[1]`. Then for each pair `value, p` from `ask(network, variable, evidence).items()` add `p * decide({**evidence, variable: value})[1]`. The result is that sum minus `now`. The expression `{**evidence, variable: value}` makes a new dict and leaves `evidence` unchanged.

</details>

<details>
<summary>Hint 2: best_test</summary>

Start with `best = None`. For each pair `name, (variable, cost)` from `tests.items()`, skip the variables that are in `evidence`, and for the others compute `net = value_of_information(...) - cost`. Replace `best` with the tuple `(name, net)` when `net > 0` and (`best is None` or `net > best[1]`).

</details>

<details>
<summary>Hint 3: Part A</summary>

Without information, compute the expected utility of the ramp and of the lift and take the larger. With information, take for each state the better of the two actions in that state, and average these values with the weights 0.7 and 0.3. The VPI is the difference.

</details>

## Key takeaways

- Information is worth as much as it improves the decision on average: VPI = Σ P(*x* | **e**) · EU(α<sub>*x*</sub>) − EU(α).
- VPI is never negative, and it is 0 when no result changes the decision, even if the result is unknown.
- A test pays off when its VPI is larger than its cost.
- Myopic test selection is simple and often good, but the values of tests do not add up, and a pair of tests can be worth more than each one alone.
- Running every test is not the most careful choice: it costs more than it gives.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/06_uncertainty/05_value_of_information/](../../../solutions/06_uncertainty/05_value_of_information/).
- In lesson 6.6 a classifier learns to recognize the repair from data about robots instead of from a ready network.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, section 16.6 (the value of information, its properties, an information-gathering agent, nonmyopic information gathering).
- R. A. Howard, "Information value theory", *IEEE Transactions on Systems Science and Cybernetics* 2(1), 1966, pp. 22–26.
