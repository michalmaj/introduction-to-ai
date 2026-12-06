**English** | [Polski](README.pl.md)

# Lesson 6.2 — Probabilistic inference and Bayesian networks

**Core** · Prerequisites: 6.1 Conditional probability and Bayes' rule (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- compute a conditional probability from the joint distribution by summing over the hidden variables;
- read off a Bayesian network which variables depend on each other, and write the joint distribution as a product of tables;
- recognize three structures, a chain, a common cause and a common effect, and explain what explaining away is;
- implement inference by enumeration (ENUMERATION-ASK) and measure how its cost grows;
- compare the exact result with sampling and say when sampling is useful.

## The problem

The warehouse's service team diagnoses robots. A robot may have a worn battery, a charger fault or an overloaded motor. These faults are not visible from the outside. The symptoms are: a red battery light, slow charging, slow driving, a hot motor. Every symptom has several possible causes, and every cause produces several symptoms, though not always.

The technician wants to know how likely each fault is given the symptoms in front of them. In lesson 6.1 one hypothesis and one sensor were enough. Here there are eight variables, and they depend on each other in different ways. We need a way to write this knowledge down without a table of all combinations, and to draw conclusions from it.

If you did lessons 5.2–5.3: the rule `battery_light_red & charging_slow => power_fault` concluded a power fault with certainty. A Bayesian network says by how much each symptom changes the probability of a fault. It also works when nobody checked some of the symptoms, or when the symptoms contradict each other.

## Intuition

The battery light is red. The technician thinks: "The light comes on when the power supply misbehaves. The power supply usually fails because of a worn battery, sometimes because of the charger. Batteries wear out more often than chargers break, so my bet is the battery." Then they check the charging: it is slow. "Slow charging happens with a worn battery, but much more often with a broken charger. Now both causes are about equally likely."

The technician reasons locally: from the fault to the power supply, from the power supply to the light. They do not picture all 256 combinations of the eight variables. A Bayesian network writes down exactly this kind of local knowledge, and lets us compute from it everything that the full table would give.

## Inference from the joint distribution

We split the variables into three groups: the query variable *X* (for example *battery_worn*), the evidence **e**, the variables with known values (for example *battery_light_red* = T), and the hidden variables **y**, everything else. From the joint distribution we get the answer by summing over all values of the hidden variables and normalizing:

$$P(X \mid \mathbf{e}) = \alpha \sum_{\mathbf{y}} P(X, \mathbf{e}, \mathbf{y}).$$

This is the same normalization as in lesson 6.1. The trouble is the joint distribution itself: for *n* binary variables it has 2<sup>*n*</sup> cells. Eight variables are 256 numbers that somebody would have to estimate. Thirty variables are over a billion. Nobody knows such numbers, and even if someone did, they would not fit in memory.

## A Bayesian network

A **Bayesian network** is a directed graph without cycles. The nodes are variables, and an arrow *A* → *B* says that *A* directly influences *B*. Every node has a **conditional probability table**: the probability of its value for each combination of its parents' values. A node without parents simply has its prior.

### The robot diagnostics network

The network in `data/networks/robot_diagnostics.txt` has three faults, an intermediate state *power_fault* and four symptoms:

<!-- generated:network-diagram network=robot_diagnostics -->
```mermaid
flowchart TD
    battery_worn
    charger_fault
    motor_overload
    power_fault
    battery_light_red
    charging_slow
    robot_slow
    motor_hot
    battery_worn --> power_fault
    charger_fault --> power_fault
    power_fault --> battery_light_red
    battery_worn --> charging_slow
    charger_fault --> charging_slow
    power_fault --> robot_slow
    motor_overload --> robot_slow
    motor_overload --> motor_hot
```
<!-- /generated -->

A power fault depends on the battery and the charger. The red light depends only on the power supply. Slow charging depends directly on the battery and the charger, because a charger slows charging down even while the power supply still works. Slow driving has two causes: the power supply and an overload. A hot motor depends only on the overload.

In the file every node is a header followed by indented rows. A node without parents has one row with P(T). A node with parents has a row for each combination of their values, in the order of the header, and P(T) at the end of the row:

```text
battery_worn
    0.05

robot_slow | power_fault motor_overload
    T T 0.95
    T F 0.70
    F T 0.80
    F F 0.05
```

The row `F T 0.80` reads: when the power supply works (F) and the motor is overloaded (T), the robot is slow with probability 0.80. The table stores only P(T). P(F) is always 1 − P(T).

### The joint distribution as a product

The network determines the whole joint distribution. The probability of a full assignment is a product of one factor per variable: the probability of its value given its parents' values:

$$P(x_1, \ldots, x_n) = \prod_{i=1}^{n} P(x_i \mid \text{parents}(X_i)).$$

The diagnostics network needs 19 numbers (1 + 1 + 1 + 4 + 2 + 4 + 4 + 2) instead of 255. In a network where every node has at most *k* parents there are at most *n* · 2<sup>*k*</sup> numbers, not 2<sup>*n*</sup>.

### What the graph says about independence

The product works because the network assumes something about independence: **every node is conditionally independent of its non-descendants given its parents**. Once we know whether the motor is overloaded, a hot motor says nothing more about the battery or the light. Three basic structures show when information flows through the network:

- **a chain** *battery_worn* → *power_fault* → *battery_light_red*: the light says something about the battery, but once we know the state of the power supply, the light adds nothing;
- **a common cause** *motor_hot* ← *motor_overload* → *robot_slow*: a hot motor makes slow driving more likely, because both point to an overload. Once we know the state of the motor, the symptoms stop depending on each other;
- **a common effect** *battery_worn* → *power_fault* ← *charger_fault*: the battery and the charger fail independently. But once we observe a power fault (or one of its effects, such as the light), they become dependent: if the battery is to blame, the charger is probably fine.

The last structure is **explaining away**. P(*charger_fault* | *power_fault*) ≈ 0.233, but once we learn that the battery is worn, it drops to about 0.022: the worn battery explains the power fault, and the charger is no longer needed as an explanation. A logic in which a sentence is only true or false cannot express this reasoning, because neither cause follows from the observation for certain.

The general criterion that reads every conditional independence off the graph is **d-separation**. In this lesson the three structures above are enough.

## Inference by enumeration

To answer a question we do not need to build the whole table. It is enough to put the product of the network's tables into the sum from inference from the joint distribution. For the common-cause network of the worked example:

$$P(o \mid h) = \alpha \sum_{s} P(o)\, P(h \mid o)\, P(s \mid o),$$

where *o* is the overload, *h* a hot motor and *s* slow driving. The **ENUMERATION-ASK** algorithm of Russell and Norvig computes such a sum recursively: it goes through the variables in topological order, takes the factor of an evidence variable, and sums over both values of a hidden variable.

The topological order (parents before children) is necessary. A variable's factor depends on its parents' values, so when we reach it, the parents must already have values. The list `network.variables` is in exactly this order.

### Pseudocode

```text
function PROBABILITY(bn, V, v, assignment) returns a number
    p ← the entry of V's table for the values of parents(V) in assignment,
        listed in the order of parents(V)
    return p if v is true else 1 − p

function JOINT-PROBABILITY(bn, assignment) returns a number
    return the product of PROBABILITY(bn, V, assignment[V], assignment) over all V in bn.VARS

function ENUMERATION-ASK(X, e, bn) returns a distribution over X
    for each value x of X do                                   ▷ true, then false
        Q(x) ← ENUMERATE-ALL(bn.VARS, e extended with X = x)    ▷ a copy of e
    return NORMALIZE(Q)

function ENUMERATE-ALL(vars, e) returns a number
    if vars is empty then return 1.0
    V ← FIRST(vars)                                            ▷ vars in topological order
    if V has a value v in e then
        return PROBABILITY(bn, V, v, e) × ENUMERATE-ALL(REST(vars), e)
    else
        return Σ over v of PROBABILITY(bn, V, v, e ∪ {V = v})
                          × ENUMERATE-ALL(REST(vars), e ∪ {V = v})
```

### Cost and approximations

Enumeration goes through all values of the hidden variables, so for *n* variables it runs in O(*n* · 2<sup>*n*</sup>) time. In experiment 3 every two extra nodes make a question about four times longer. The same products are also computed many times over. The **variable elimination** algorithm stores intermediate results and is much faster for networks of a simple shape. In general, though, exact inference in Bayesian networks is NP-hard.

That is why large networks are **sampled**. Rejection sampling draws whole assignments according to the tables, from parents to children. It throws away those that disagree with the evidence and counts how often *X* is true in the rest. With rare evidence it throws away almost everything. Likelihood weighting fixes the evidence and weights each sample by the probability of the evidence given the sample's values. Both methods are in the course package, and experiment 4 compares them with the exact result.

### Limitations

- **Where the tables come from.** The numbers of the diagnostics network are made up for the lesson. A real service team has to estimate them from the repair history or from experts, and every diagnosis depends on them (experiment 6).
- **Binary variables only.** In this lesson every variable has two values. Bayesian networks allow more values, and even continuous variables. The idea is the same, only the tables are larger, and for continuous variables integrals replace the sums.
- **Cost.** Enumeration works for a dozen or at most twenty-odd variables. Larger networks need variable elimination or sampling.
- **The structure is an assumption too.** A missing arrow is a claim of independence. If it is false, the network computes a wrong answer without warning.

## Trace it by hand

### Worked example: a common cause

An overloaded motor heats up and slows the robot down:

<!-- generated:network-diagram network=overload_worked -->
```mermaid
flowchart TD
    motor_overload
    motor_hot
    robot_slow
    motor_overload --> motor_hot
    motor_overload --> robot_slow
```
<!-- /generated -->

<!-- generated:network-tables network=overload_worked lang=en -->
In the tables P(X) means P(X = T | the parents' values), and P(X = F) = 1 − P(X).

**motor_overload** (no parents)

| P(motor_overload) |
|---|
| 0.1 |

**motor_hot**, parent: motor_overload

| motor_overload | P(motor_hot) |
|---|---|
| T | 0.7 |
| F | 0.05 |

**robot_slow**, parent: motor_overload

| motor_overload | P(robot_slow) |
|---|---|
| T | 0.8 |
| F | 0.1 |
<!-- /generated -->

<!-- generated:enumeration-trace example=overload_worked lang=en -->
**Question 1:** P(motor_overload | motor_hot = T). Hidden variables: robot_slow.

| motor_overload | robot_slow | Factors | Product |
|---|---|---|---|
| T | T | 0.1 · 0.7 · 0.8 | 0.056 |
| T | F | 0.1 · 0.7 · 0.2 | 0.014 |
| F | T | 0.9 · 0.05 · 0.1 | 0.0045 |
| F | F | 0.9 · 0.05 · 0.9 | 0.0405 |

- factors in the order of the network's variables: motor_overload, motor_hot, robot_slow;
- sum for motor_overload = T: 0.056 + 0.014 = 0.07;
- sum for motor_overload = F: 0.0045 + 0.0405 = 0.045;
- after normalizing, P(motor_overload = T | motor_hot = T) = 0.07 / (0.07 + 0.045) ≈ 0.609.

**Question 2:** P(motor_overload | motor_hot = T, robot_slow = T). Hidden variables: none.

| motor_overload | Factors | Product |
|---|---|---|
| T | 0.1 · 0.7 · 0.8 | 0.056 |
| F | 0.9 · 0.05 · 0.1 | 0.0045 |

- factors in the order of the network's variables: motor_overload, motor_hot, robot_slow;
- sum for motor_overload = T: 0.056;
- sum for motor_overload = F: 0.0045;
- after normalizing, P(motor_overload = T | motor_hot = T, robot_slow = T) = 0.056 / (0.056 + 0.0045) ≈ 0.926.
<!-- /generated -->

A hot motor lifts the probability of an overload from 0.1 to about 0.61. Slow driving, a second observation of the same cause, lifts it to about 0.93. The second question has no hidden variables, so each sum has a single term.

### Your turn

**Exercise 1.** The tables of the robot diagnostics network are:

<!-- generated:network-tables network=robot_diagnostics lang=en -->
In the tables P(X) means P(X = T | the parents' values), and P(X = F) = 1 − P(X).

**battery_worn** (no parents)

| P(battery_worn) |
|---|
| 0.05 |

**charger_fault** (no parents)

| P(charger_fault) |
|---|
| 0.02 |

**motor_overload** (no parents)

| P(motor_overload) |
|---|
| 0.1 |

**power_fault**, parents: battery_worn, charger_fault

| battery_worn | charger_fault | P(power_fault) |
|---|---|---|
| T | T | 0.99 |
| T | F | 0.9 |
| F | T | 0.8 |
| F | F | 0.01 |

**battery_light_red**, parent: power_fault

| power_fault | P(battery_light_red) |
|---|---|
| T | 0.9 |
| F | 0.03 |

**charging_slow**, parents: battery_worn, charger_fault

| battery_worn | charger_fault | P(charging_slow) |
|---|---|---|
| T | T | 0.95 |
| T | F | 0.3 |
| F | T | 0.9 |
| F | F | 0.05 |

**robot_slow**, parents: power_fault, motor_overload

| power_fault | motor_overload | P(robot_slow) |
|---|---|---|
| T | T | 0.95 |
| T | F | 0.7 |
| F | T | 0.8 |
| F | F | 0.05 |

**motor_hot**, parent: motor_overload

| motor_overload | P(motor_hot) |
|---|---|
| T | 0.7 |
| F | 0.05 |
<!-- /generated -->

A robot has a worn battery, but a working charger and a motor that is not overloaded. The power supply misbehaves, the light is red, charging is normal, the robot drives slowly, and the motor is not hot. That is: *battery_worn* = T, *charger_fault* = F, *motor_overload* = F, *power_fault* = T, *battery_light_red* = T, *charging_slow* = F, *robot_slow* = T, *motor_hot* = F. Fill in `JOINT` in `task.py` with the probability of this full assignment.

**Exercise 2.** A small network with a common effect: a red light can be caused by a worn battery or by a charger fault.

<!-- generated:network-diagram network=battery_exercise -->
```mermaid
flowchart TD
    battery_worn
    charger_fault
    battery_light_red
    battery_worn --> battery_light_red
    charger_fault --> battery_light_red
```
<!-- /generated -->

<!-- generated:network-tables network=battery_exercise lang=en -->
In the tables P(X) means P(X = T | the parents' values), and P(X = F) = 1 − P(X).

**battery_worn** (no parents)

| P(battery_worn) |
|---|
| 0.1 |

**charger_fault** (no parents)

| P(charger_fault) |
|---|
| 0.05 |

**battery_light_red**, parents: battery_worn, charger_fault

| battery_worn | charger_fault | P(battery_light_red) |
|---|---|---|
| T | T | 0.95 |
| T | F | 0.9 |
| F | T | 0.8 |
| F | F | 0.02 |
<!-- /generated -->

<!-- generated:enumeration-trace example=battery_exercise lang=en show=inputs -->
**Question 1:** P(battery_worn | battery_light_red = T).

**Question 2:** P(battery_worn | charger_fault = T, battery_light_red = T).
<!-- /generated -->

Fill in `task.py`:

- `P_BATTERY_GIVEN_LIGHT`: the answer to question 1;
- `P_BATTERY_GIVEN_LIGHT_AND_CHARGER`: the answer to question 2.

## Properties

| | Enumeration (ENUMERATION-ASK) |
|---|---|
| Result | exact |
| Time | O(*n* · 2<sup>*n*</sup>) for *n* variables; exponential in the number of hidden variables |
| Memory | O(*n*): the depth of the recursion |
| Order of variables | topological: parents before children |
| A question without evidence | the variable's prior (for a node with parents, its marginal distribution) |
| Evidence with probability 0 | an error: both sums are zero and there is nothing to normalize |

## Common mistakes

1. **False read as True.** `probability` returns the table entry for the value `False` as well. The table stores only P(T), so for `False` you need 1 − P(T).
2. **Parents in the wrong order.** `probability` lists the parents' values alphabetically instead of in the order of `node.parents`. For *robot_slow*, whose parents are *power_fault* and *motor_overload*, it then picks the wrong row.
3. **Evidence without its factor.** `enumerate_all` skips the factor of an evidence variable, as if a known value had no probability. The evidence then stops changing anything.
4. **Sums not normalized.** `enumeration_ask` returns the two sums without dividing by their total. That is P(*X*, **e**), not P(*X* | **e**).
5. **Evidence always True.** For an evidence variable we take the factor of the value `True`, although the evidence says `False`.
6. **Variables in alphabetical order.** `enumeration_ask` goes through the variables sorted alphabetically. When it reaches a variable whose parent has no value yet, the table has no matching row.
7. **Changing the evidence.** `enumeration_ask` writes the query into the evidence dict it was given. The next question with the same dict then gets someone else's value.

The lesson's tests catch each of these mistakes.

## Task

### Part A: by hand

Fill in the constants of both exercises in "Your turn" in `task.py`. Write `JOINT` with at least three significant digits, for example `0.0123`; the test accepts an error of up to 2%. Round the other probabilities to three decimal places; the tests accept an error of up to 0.002.

### Part B: implementation

Implement three functions in `task.py`, following the pseudocode:

- `probability(network, variable, value, assignment)`: P(*variable* = *value* | the parents' values in `assignment`). It ignores the other variables in `assignment`;
- `joint_probability(network, assignment)`: the probability of a full assignment, the product of `probability` over all variables;
- `enumeration_ask(network, query, evidence)`: a dict `{True: p, False: 1 − p}`. It does not change the `evidence` dict. Write the ENUMERATE-ALL helper as you see fit.

A network is a `BayesNet` object:

- `network.variables` is the list of variable names in topological order;
- `network[name]` is a node with the fields `parents` (a tuple of names) and `cpt`. The dict `cpt` maps a tuple of the parents' values, in the order of `parents`, to P(T). A node without parents has the single key `()`.

An assignment and the evidence are dicts {variable name: `True` or `False`}.

The tests check:

- `probability` for a node without parents, with one and with two parents, for both values, with parents in an order that is not alphabetical, and with extra variables in the assignment;
- `joint_probability` on examples, and that the sum over all 256 assignments of the diagnostics network is 1;
- `enumeration_ask` on the diagnostics network (with no evidence, with true and false evidence, the explaining-away pairs) and on random networks whose topological order is not alphabetical. The result is compared with the reference version;
- that `enumeration_ask` does not change the evidence.

`task.py` does not import `introai.probability.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/06_uncertainty/02_bayesian_networks
```

Start with `probability`, then write `joint_probability`, and finally `enumeration_ask`.

### Acceptance criteria

- All of the lesson's tests pass.
- You can explain explaining away with the battery and the charger.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **How `enumeration_ask` computes.** The recursion of the pseudocode, a sum of `joint_probability` over all completions of the hidden variables, or computing P(*X*, **e**) and P(**e**) separately give the same result, and all of them pass.
- **The speed of your code**, as long as it stays within the step limit. Experiment 3 shows how fast your code is.
- **Evidence with probability 0.** The tests never pass it. Your function may raise any error then.
- **Understanding.** Passing tests do not prove that you can explain why news about the battery changes the verdict on the charger.
- **Ways around the import ban.** The test detects a plain import of `introai.probability.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. A diagnosis from symptoms: the probability of each fault for several sets of symptoms.
2. Explaining away in the diagnostics network.
3. How does the time of enumeration grow with the number of nodes?
4. Rejection sampling and likelihood weighting against the exact result.
5. The robot in the flooded hall: where water probably stands, and what happens when the robot takes risks.
6. Your turn: change a table in a copy of the network.

## Review questions

1. How many numbers does it take to write down the joint distribution of 20 binary variables directly? And a network in which every node has at most three parents?
2. Why must ENUMERATE-ALL go through the variables in topological order? What happens with alphabetical order?
3. The battery and the charger are independent a priori. Why do they stop being independent once a red light is observed? Give the direction of the change and explain it in words.
4. A hot motor and slow driving depend on each other. When do they stop? Which structure of the lesson describes this?
5. When does rejection sampling waste most of its work? How does likelihood weighting deal with that?

## If you get stuck

<details>
<summary>Hint 1: probability</summary>

Take the node `node = network[variable]`. The row's key is `tuple(assignment[p] for p in node.parents)`, and `node.cpt[key]` is P(T). For `value` equal to `False` return `1 - p`.

</details>

<details>
<summary>Hint 2: joint_probability</summary>

Start with `result = 1.0`, and for every variable in `network.variables` multiply `result` by `probability(network, v, assignment[v], assignment)`.

</details>

<details>
<summary>Hint 3: enumeration_ask</summary>

Write a helper `enumerate_all(network, variables, assignment)` following the pseudocode. Call it twice with `network.variables`: with `{**evidence, query: True}` and with `{**evidence, query: False}`. Writing `{**evidence, query: value}` makes a new dict, so the evidence does not change. Finally divide both numbers by their sum.

</details>

## Key takeaways

- Every question about a conditional probability is a sum over the hidden variables followed by normalization.
- A Bayesian network writes the joint distribution as a product of small tables: P(*x*<sub>1</sub>, …, *x*<sub>*n*</sub>) = ∏ P(*x*<sub>*i*</sub> | parents).
- A missing arrow is an assumption of independence. A node is independent of its non-descendants given its parents.
- With a common effect, observing the effect makes the causes dependent: one cause explains the effect, and the other becomes less likely.
- Enumeration is exact but exponential. Large networks need variable elimination or sampling.

## What next

- After your own attempt, compare with the solution and answers in [solutions/06_uncertainty/02_bayesian_networks/](../../../solutions/06_uncertainty/02_bayesian_networks/).
- Lesson 6.3 asks what to do with these probabilities: which repair to choose when each one costs time and a robot with a fault loses a shift.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sec. 12.3 (inference from the joint distribution) and 13.1–13.4 (Bayesian networks, enumeration, variable elimination, sampling).
- J. Pearl, *Probabilistic Reasoning in Intelligent Systems*, Morgan Kaufmann, 1988 (Bayesian networks, d-separation, explaining away).
