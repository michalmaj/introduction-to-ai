**English** | [Polski](README.pl.md)

# Lesson 6.3 — Decisions under uncertainty

**Core** · Prerequisites: 6.2 Probabilistic inference and Bayesian networks (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- compute the expected utility of an action and choose an action by the principle of maximum expected utility;
- explain how expected value differs from utility and where risk aversion comes from;
- draw a simple decision network with a decision node, a chance node and a utility node;
- derive a decision threshold from costs and point out when it fails;
- implement the repair decision for a robot on top of the diagnostics network of lesson 6.2.

## The problem

Lesson 6.2 gave the service team the probabilities of faults. But the team has to do something: replace the battery, repair the charger, reduce the load, order a full service, or let the robot go on. Every repair costs time. A robot left with a fault drops out of work for a whole shift. The most likely fault is not always the one worth fixing first.

A robot on the road has the same trouble. The safe route is certain, but long. The shortcut through the loading zone is shorter, but sometimes blocked, and then it takes much longer. Which route should it take?

In both cases the agent knows the probabilities and knows the consequences, but has to combine them into one decision. This lesson shows how.

## Intuition

The safe route takes 9 minutes. The shortcut takes 5 minutes when it is open and 20 minutes when it is blocked. It is blocked on 20% of the trips. Over 100 trips by the shortcut the robot drives 80 times for 5 minutes and 20 times for 20 minutes, 800 minutes in all, 8 minutes per trip on average. By the safe route it drives 900 minutes. The shortcut wins, although sometimes it turns out worse.

If the shortcut were blocked on 30% of the trips, it would take 9.5 minutes on average and the safe route would be better. So the decision depends on the probability and the costs at once. Neither "the shortcut is usually open" nor "the shortcut can be very long" settles it alone.

## Utility and the principle of maximum expected utility

The **utility** *U*(*a*, *s*) says how good the outcome of action *a* is for the agent when the world is in state *s*. In this lesson utility is minus minutes: the less time lost, the better. The agent does not know the state, but it knows its distribution P(*s* | **e**) given the observations **e**. The **expected utility** of an action is the average of its utilities weighted by that distribution:

$$EU(a \mid \mathbf{e}) = \sum_{s} P(s \mid \mathbf{e})\, U(a, s).$$

The **principle of maximum expected utility** (MEU) says: choose the action with the highest expected utility,

$$a^* = \arg\max_{a}\; EU(a \mid \mathbf{e}).$$

When several actions are equally good, in this lesson we choose the one that comes first in the list of actions. Any tie rule is equally rational, but the tests and examples need one.

The MEU principle does not guarantee a good outcome in every case. Sometimes the shortcut will be blocked. It guarantees something else: over many similar decisions, an agent that follows it loses the least on average.

## Expected value and utility

Utility does not have to be proportional to minutes or money. Suppose the robot carries parts to a production line that stops if the trip takes more than 15 minutes. A stopped line costs as much as 100 minutes of work. A blocked shortcut (20 minutes) then has utility −20 − 100 = −120:

$$EU(\text{shortcut}) = 0.8 \cdot (-5) + 0.2 \cdot (-120) = -28 < -9 = EU(\text{safe}).$$

The average driving time by the shortcut is still shorter, but the shortcut risks something that the minutes alone do not show. Insurance works the same way: we pay a small sure premium although its expected value in money is negative, because a very large loss would be worse for us than its amount suggests. An agent whose utility drops faster and faster as the loss grows (a concave function) is **risk averse**: it prefers a sure outcome to a lottery with the same expected value.

In this lesson utilities are simple: minus minutes. But the downtime of a robot for a whole shift is exactly such a large, sudden cost. We write it down directly as one large number.

## A decision network

A **decision network** is a Bayesian network with two more kinds of nodes. A decision node (a rectangle) is the agent's choice. A utility node (a diamond) says what the outcome is worth. Ordinary chance nodes (rounded) are states of the world. For the shortcut:

```mermaid
flowchart LR
    S(["shortcut blocked?"]) --> U{"driving time"}
    D["choice of route"] --> U
```

For the robot's repair, the chance part is the diagnostics network of lesson 6.2:

```mermaid
flowchart LR
    F(["the robot's faults"]) --> O(["symptoms"])
    F --> U{"time lost"}
    R["repair"] --> U
```

A decision network is evaluated like this: for every value of the decision node, compute the distribution of the chance nodes that the utility depends on, given the known observations. Then compute the expected utility and choose the best decision. The symptoms are observations, and the inference of lesson 6.2 gives the distribution of faults given the symptoms.

## A threshold from costs

With two actions and two states, the decision can be written as a threshold. Let *p* be the probability that the shortcut is blocked. The shortcut and the safe route are equally good when

$$(1 - p) \cdot (-5) + p \cdot (-20) = -9, \qquad p = \frac{9 - 5}{20 - 5} = \frac{4}{15} \approx 0.267.$$

The shortcut pays off when *p* < 0.267, the safe route when *p* > 0.267. The threshold does not depend on how strongly we believe in a blockage. The costs alone fix it. The probability only has to be compared with it.

The same works for the robot in the flooded hall of lesson 6.2. Entering a frontier cell gains one more dry cell, and a short circuit costs as much as *C* cells. The cell has water with probability *p*. Staying gives 0, and entering gives (1 − *p*) · 1 − *p* · *C*, so entering pays off when

$$p < \frac{1}{1 + C}.$$

With a short circuit that costs 5 cells the threshold is 1/6 ≈ 0.17, and with 20 cells about 0.05. But the rule counts a single move. A dry cell is worth more than one cell, because it opens the way further. Experiment 3 shows that this makes the rule too cautious when a short circuit is cheap.

## The repair decision

A robot's state is the set of its faults, for example {*battery_worn*}, or the empty set when the robot is healthy. The diagnostics network gives the distribution of states given the symptoms: the package computes it with the chain rule, through a few questions to ENUMERATION-ASK. The repairs:

| Repair | Cost (minutes) | Fixes |
|---|---|---|
| `wait` (let the robot go on) | 0 | — |
| `replace_battery` | 30 | *battery_worn* |
| `repair_charger` | 60 | *charger_fault* |
| `reduce_load` | 5 | *motor_overload* |
| `full_service` | 150 | all three |

A robot left with any fault after the repair loses a shift: the **downtime** costs 200 minutes. We count the downtime once, however many faults remain, because the robot stands still until the next service anyway. The utility of repair *a* in state *s* is therefore

$$U(a, s) = -\text{cost}(a) - \begin{cases} 200 & \text{if } s \setminus \text{fixes}(a) \neq \emptyset, \\ 0 & \text{otherwise.} \end{cases}$$

### Pseudocode

```text
function EXPECTED-UTILITY(P, U) returns a number
    return the sum over the states s of P of P[s] × U[s]

function BEST-ACTION(P, utilities) returns an action and its expected utility
    best ← none
    for each action a in utilities, in order do
        value ← EXPECTED-UTILITY(P, utilities[a])
        if best is none or value > the value of best then    ▷ strictly: a tie keeps the first
            best ← (a, value)
    return best

function REPAIR-UTILITY(repair, faults, downtime) returns a number
    u ← −repair.cost
    if faults minus repair.fixes is not empty then           ▷ some fault remains
        u ← u − downtime                                     ▷ once, however many remain
    return u
```

### Limitations

- **Where the utilities come from.** Someone has to set the costs of the repairs and of the downtime, and every decision depends on them (experiments 1 and 5). The shift manager, the technician and the warehouse's customer may value the same downtime very differently.
- **Who bears the risk.** The MEU principle adds up losses and gains as if they all belonged to one agent. When a robot drives next to people, the cost of its mistake falls on someone other than whoever sets the utilities. [Lesson 9.2](../../09_modern_ai/02_limits_and_responsibility/README.md) on responsibility for AI systems returns to this.
- **One decision, not a sequence.** Here the agent chooses once. The robot in the hall decides move by move, and the value of a move depends on the moves that follow. [Module 8](../../08_reinforcement_learning/README.md) deals with such decisions. Sometimes it is also better to check something first and decide afterwards. That is the value of information of the optional lesson 6.5.
- **Probabilities from a model.** The decision is only as good as the network's tables. Experiment 4 checks how much it depends on their errors.

## Trace it by hand

### Worked example: the risky shortcut

<!-- generated:eu-table example=shortcut_worked lang=en -->
| State | P(state) | `safe` | `shortcut` |
|---|---|---|---|
| `open` | 0.8 | −9 | −5 |
| `blocked` | 0.2 | −9 | −20 |
| EU | | −9 | −8 |

The most likely state: `open`, P = 0.8. The best action: `shortcut`, EU = −8.
<!-- /generated -->

The most likely state is an open shortcut. This time the best action is also the best for that state, but it does not have to be. The shortcut and the safe route are equally good at *p* = 4/15 ≈ 0.267.

### Worked example: a robot with a red light

The distribution of faults comes from the diagnostics network given the observation *battery_light_red* = T. The states with two and three faults are unlikely, but they are in the table:

<!-- generated:eu-table example=repair_worked lang=en -->
| State | P(state) | `wait` | `replace_battery` | `repair_charger` | `reduce_load` | `full_service` |
|---|---|---|---|---|---|---|
| no faults | ≈ 0.3581 | 0 | −30 | −60 | −5 | −150 |
| battery_worn | ≈ 0.3959 | −200 | −30 | −260 | −205 | −150 |
| charger_fault | ≈ 0.1371 | −200 | −230 | −60 | −205 | −150 |
| motor_overload | ≈ 0.0398 | −200 | −230 | −260 | −5 | −150 |
| battery_worn, charger_fault | ≈ 0.0089 | −200 | −230 | −260 | −205 | −150 |
| battery_worn, motor_overload | ≈ 0.044 | −200 | −230 | −260 | −205 | −150 |
| charger_fault, motor_overload | ≈ 0.0152 | −200 | −230 | −260 | −205 | −150 |
| battery_worn, charger_fault, motor_overload | ≈ 0.001 | −200 | −230 | −260 | −205 | −150 |
| EU | | ≈ −128.4 | ≈ −79.2 | ≈ −161 | ≈ −125.4 | −150 |

The most likely state: battery_worn, P ≈ 0.396. The best action: `replace_battery`, EU ≈ −79.2.
<!-- /generated -->

Waiting is cheap only when the robot is healthy, and that happens in only about 36% of cases. Replacing the battery costs 30 minutes and fixes the most common fault. The full service always costs 150 minutes and is too expensive for these symptoms.

### Your turn

The safe route to the ramp takes 10 minutes. The shortcut takes 4 minutes when it is open and 18 minutes when it is blocked. It is blocked with probability 0.45:

<!-- generated:eu-table example=shortcut_exercise lang=en show=inputs -->
| State | P(state) | `safe` | `shortcut` |
|---|---|---|---|
| `open` | 0.55 | −10 | −4 |
| `blocked` | 0.45 | −10 | −18 |
<!-- /generated -->

Fill in `task.py`:

- `EU_SAFE` and `EU_SHORTCUT`: the expected utility of both routes;
- `BEST`: `"safe"` or `"shortcut"`;
- `BREAK_EVEN`: the probability of a blockage at which both routes are equally good.

## Properties

| | The principle of maximum expected utility |
|---|---|
| Result | the action with the highest expected utility |
| Cost | O(\|*A*\| · \|*S*\|) operations for \|*A*\| actions and \|*S*\| states |
| A tie | the action that comes first in the list wins (this lesson's convention) |
| The best action for the most likely state | does not have to be the best |
| Changing utilities to *k* · *U* + *m*, *k* > 0 | does not change the decision |
| A small change of probabilities | can change the decision when two actions have almost equal expected utility |

## Common mistakes

1. **An average instead of an expectation.** `expected_utility` takes the plain average of the utilities and ignores the probabilities. A rare state then counts as much as a common one.
2. **Deciding for the most likely state.** `best_action` picks the action that is best in the most likely state. With a red light and slow charging (experiment 2) it then repairs the charger, although replacing the battery has a higher expected utility.
3. **The last of equal actions.** `best_action` compares with `>=`, so on a tie the last of the equally good actions wins, not the first.
4. **Forgetting the downtime.** `repair_utility` charges only the cost of the repair. Waiting then always costs 0 and always wins.
5. **Downtime for every fault.** `repair_utility` subtracts the downtime separately for each fault that remains. But a robot with two faults loses the same single shift.
6. **Downtime despite the repair.** `repair_utility` subtracts the downtime whenever the robot had a fault, even when the repair fixed it.

The lesson's tests catch each of these mistakes.

## Task

### Part A: by hand

Fill in the constants of "Your turn" in `task.py`. Round the numbers to three decimal places and write them with a decimal point. Utilities are minus minutes, so the expected utilities are negative. The tests accept an error of up to 0.002.

### Part B: implementation

Implement three functions in `task.py`, following the pseudocode:

- `expected_utility(distribution, utility)`: the sum of P(*s*) · *U*(*s*) over the states of the distribution. The table `utility` may list more states than the distribution;
- `best_action(distribution, utilities)`: a tuple (action, its expected utility) for the best action. On a tie, the action that comes first in `utilities` wins;
- `repair_utility(repair, faults, downtime)`: minus the cost of the repair, and minus the downtime once if any fault remains after the repair.

A distribution is a dict {state: probability}. A utility table is a dict {state: utility}, and `utilities` is a dict {action: utility table}. A repair is `Repair(cost, fixes)`: `repair.cost` is the cost in minutes, and `repair.fixes` a `frozenset` of the faults it fixes. A robot's faults are a `frozenset` too, for example `frozenset({"battery_worn"})`.

The tests check:

- `expected_utility` on examples with two and three states, with a state of probability 1, with states that are sets, and with a table that lists more states than the distribution;
- `best_action` on examples, including one in which the best action for the most likely state is worse, and the tie rule in both orders of the actions;
- `repair_utility` for a healthy robot, a fixed fault, one and two remaining faults, a full service and waiting;
- the whole repair decision for five sets of symptoms: the distribution of faults from the diagnostics network, your utilities and your choice of action, compared with the reference version.

`task.py` does not import `introai.probability.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/06_uncertainty/03_expected_utility
```

Start with `expected_utility`, then write `best_action`, and finally `repair_utility`.

### Acceptance criteria

- All of the lesson's tests pass.
- You can explain why, with a red light and slow charging (experiment 2), it is better to replace the battery although a charger fault is more likely.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **How `best_action` chooses.** A loop and `max` with a key give the same result, because `max` returns the first of equal elements.
- **"Almost equal" ties.** The tie tests use numbers that add up exactly. When results differ by a rounding error, floating-point arithmetic decides the order.
- **Whether the costs make sense.** The numbers of the repairs and the downtime are examples. Judging them is up to you (experiments 1 and 5).
- **Understanding.** Passing tests do not prove that you can explain how a decision differs from a diagnosis.
- **Ways around the import ban.** The test detects a plain import of `introai.probability.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. How does the repair decision depend on the cost of downtime?
2. A cheap repair of a less likely fault: a red light and slow charging.
3. The robot in the flooded hall with a risk threshold derived from the cost of a short circuit.
4. How often does the decision change when the network's tables are off by up to ±20%?
5. Your turn: your own costs of repairs and downtime.

## Review questions

1. Why does the best action not have to be the best for the most likely state? Give an example from the lesson.
2. Derive the general formula for the shortcut's blockage threshold for the times *t*<sub>safe</sub>, *t*<sub>fast</sub> and *t*<sub>slow</sub>. What happens to the threshold as a blocked shortcut takes longer and longer?
3. A warehouse insures itself against fire, although the expected value of the insurance in money is negative. Is that irrational? What does utility explain?
4. In experiment 3 the rule *p* < 1 / (1 + *C*) is too cautious at *C* = 5. Why? What would a better decision have to take into account?
5. Who should set the cost of a robot's downtime and the cost of a short circuit? What changes when the robot works next to people?

## If you get stuck

<details>
<summary>Hint 1: expected_utility</summary>

Go over the pairs `state, p` in `distribution.items()` and sum `p * utility[state]`. You do not need to look at states that are not in the distribution.

</details>

<details>
<summary>Hint 2: best_action</summary>

Start with `best = None`. For every action in `utilities` compute `value = expected_utility(distribution, utilities[action])`. Replace `best` with the tuple `(action, value)` only when `best is None` or `value > best[1]`. On a tie the first action then stays.

</details>

<details>
<summary>Hint 3: repair_utility</summary>

The faults that remain after the repair are `faults - repair.fixes`. If that set is empty, return `-repair.cost`, otherwise `-repair.cost - downtime`.

</details>

## Key takeaways

- A decision combines probabilities with consequences: EU(*a*) = Σ P(*s*) *U*(*a*, *s*), and the MEU principle chooses the action with the highest EU.
- The best action does not have to be the best for the most likely state. A rare but expensive state counts too.
- Utility does not have to be proportional to minutes or money. A concave utility means risk aversion.
- With two actions and two states, a decision is a comparison of a probability with a threshold that the costs alone fix.
- A decision made one move at a time does not see the value of future moves, and someone has to set the numbers in the model and answer for them.

## What next

- After your own attempt, compare with the solution and answers in [solutions/06_uncertainty/03_expected_utility/](../../../solutions/06_uncertainty/03_expected_utility/).
- This is the last core lesson of module 6. The optional lessons can be taken in any order:
  - [6.4 Robot localization with a Bayes filter](../04_bayes_filter/README.md): a robot finds out where it is from an unreliable motion and an unreliable sensor;
  - [6.5 Value of information](../05_value_of_information/README.md): when a test pays off before a repair;
  - [6.6 Naive Bayes classifier](../06_naive_bayes/README.md): a diagnosis learned from data instead of a ready network.
- Next, module 7 shows learning from data, and [module 8](../../08_reinforcement_learning/README.md) decisions made one after another, step by step.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sec. 16.1–16.5 (utility, the MEU principle, attitudes to risk, decision networks).
- J. von Neumann, O. Morgenstern, *Theory of Games and Economic Behavior*, Princeton University Press, 1944 (the axioms of utility).
- D. Kahneman, A. Tversky, "Prospect theory: An analysis of decision under risk", *Econometrica* 47(2), 1979, pp. 263–291 (how people actually decide under risk).
