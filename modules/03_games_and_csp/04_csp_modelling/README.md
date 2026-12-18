**English** | [Polski](README.pl.md)

# Lesson 3.4 — Modelling constraint satisfaction problems

**Core** · Prerequisites: 2.5 Comparing search strategies (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- write a problem as a CSP: variables, domains and constraints;
- tell unary, binary and global constraints apart and turn "all different" into pairs;
- draw a constraint graph and say what it tells you about the problem;
- count the assignments in a problem's space and explain why CSP search assigns one variable at a time;
- build a model of a warehouse delivery day that accepts valid schedules and rejects wrong ones.

## The problem

During the day several trucks arrive at the warehouse. Each must be unloaded at one of the ramps, and unloading takes from one hour to several. Some goods are refrigerated and may only go to a ramp with cooling. Two trucks will not fit at one ramp at the same time. Some deliveries must finish before another starts, and a forklift cannot work in two places at once.

The shift manager asks only one thing: can the day be planned so that everything fits? There is no shortest path or best move to find. Every plan that meets all the conditions is equally good.

## Intuition

In module 2 a state was a black box: the algorithm could only expand it and test whether it was a goal. Here a solution is made of many small decisions, and the conditions usually concern two decisions at a time. When the algorithm can see these conditions, it can drop a whole branch at the first conflict instead of building a complete plan and only then checking whether it is good.

That is why the problem has to be written down well first. This lesson is about the model; the next two are about using it.

## Formal model

### A CSP as (X, D, C)

A constraint satisfaction problem (CSP) has three parts:

- **X** — a set of variables *X*<sub>1</sub>, …, *X*<sub>*n*</sub>;
- **D** — for each variable its **domain** *D*<sub>*i*</sub>, the values it may take;
- **C** — a set of **constraints**. Each is a pair ⟨scope, relation⟩: the scope lists the variables it involves, and the relation says which combinations of their values are allowed.

In the course a constraint is written as `Constraint((x, y), relation, name)`, where `relation(value_of_x, value_of_y)` returns `True` for an allowed pair:

```python
from introai.csp import CSP, Constraint

csp = CSP(
    ["X", "Y"],
    {"X": (1, 2, 3), "Y": (1, 2, 3)},
    [Constraint(("X", "Y"), lambda x, y: x < y, "X < Y")],
)
```

### Kinds of constraints

- **Unary** constraints involve one variable, for example "a refrigerated delivery only at a cooled ramp". They need no constraint of their own: narrowing the domain at once is enough. The course's `CSP` class accepts only constraints on two variables, and when you try to add a unary one it suggests exactly that.
- **Binary** constraints involve two variables, for example "neighbouring voivodeships have different colours". Every model in this module is built from them.
- **Global** constraints involve any number of variables. The most common is "all different" (*AllDiff*). It can always be written as a set of "≠" constraints, one for each pair of variables. Lesson 3.6 shows what that costs.

There are also **preferences**, soft conditions such as "better in the morning than in the evening". They turn the satisfaction problem into an optimization problem. This module has none: a plan is either good or bad.

### Assignments and solutions

An **assignment** gives values to some variables, for example {*X* = 1}. An assignment is:

- **partial** when some variable is missing, and **complete** when all are there;
- **consistent** when it breaks no constraint between the assigned variables.

A **solution** is a complete, consistent assignment. In code an assignment is a dictionary, and `csp.is_solution(assignment)` checks that the assignment is complete, that every value belongs to its variable's domain and that no constraint is broken.

### The constraint graph

The variables are the nodes of a graph, and each binary constraint joins its two variables with an edge. The graph shows which decisions affect each other. A problem without edges falls apart into independent pieces, and a complete graph means that every decision can clash with every other.

## Three classic examples

### Map colouring

The sixteen Polish voivodeships (provinces) must be coloured so that neighbours differ. The variables are the voivodeships, the domain is the colours, and a "≠" constraint joins every pair of neighbours. There are 34 land borders. The names are Polish:

<!-- generated:neighbour-table example=map_4 lang=en -->
| Voivodeship | Neighbours |
|---|---|
| dolnośląskie (DS) | lubuskie (LB), opolskie (OP), wielkopolskie (WP) |
| kujawsko-pomorskie (KP) | łódzkie (LD), mazowieckie (MZ), pomorskie (PM), warmińsko-mazurskie (WN), wielkopolskie (WP) |
| lubelskie (LU) | mazowieckie (MZ), podkarpackie (PK), podlaskie (PD), świętokrzyskie (SK) |
| lubuskie (LB) | dolnośląskie (DS), wielkopolskie (WP), zachodniopomorskie (ZP) |
| łódzkie (LD) | kujawsko-pomorskie (KP), mazowieckie (MZ), opolskie (OP), śląskie (SL), świętokrzyskie (SK), wielkopolskie (WP) |
| małopolskie (MA) | podkarpackie (PK), śląskie (SL), świętokrzyskie (SK) |
| mazowieckie (MZ) | kujawsko-pomorskie (KP), lubelskie (LU), łódzkie (LD), podlaskie (PD), świętokrzyskie (SK), warmińsko-mazurskie (WN) |
| opolskie (OP) | dolnośląskie (DS), łódzkie (LD), śląskie (SL), wielkopolskie (WP) |
| podkarpackie (PK) | lubelskie (LU), małopolskie (MA), świętokrzyskie (SK) |
| podlaskie (PD) | lubelskie (LU), mazowieckie (MZ), warmińsko-mazurskie (WN) |
| pomorskie (PM) | kujawsko-pomorskie (KP), warmińsko-mazurskie (WN), wielkopolskie (WP), zachodniopomorskie (ZP) |
| śląskie (SL) | łódzkie (LD), małopolskie (MA), opolskie (OP), świętokrzyskie (SK) |
| świętokrzyskie (SK) | lubelskie (LU), łódzkie (LD), małopolskie (MA), mazowieckie (MZ), podkarpackie (PK), śląskie (SL) |
| warmińsko-mazurskie (WN) | kujawsko-pomorskie (KP), mazowieckie (MZ), podlaskie (PD), pomorskie (PM) |
| wielkopolskie (WP) | dolnośląskie (DS), kujawsko-pomorskie (KP), lubuskie (LB), łódzkie (LD), opolskie (OP), pomorskie (PM), zachodniopomorskie (ZP) |
| zachodniopomorskie (ZP) | lubuskie (LB), pomorskie (PM), wielkopolskie (WP) |
<!-- /generated -->

### *n* queens

Place *n* queens on an *n* × *n* board so that no two attack each other. A good model uses what we know in advance: every column holds exactly one queen. Variable *Q*<sub>*i*</sub> is column *i*, and its value is the row of the queen in that column. Every pair of columns has one constraint: different rows and different diagonals, that is |*Q*<sub>*i*</sub> − *Q*<sub>*j*</sub>| ≠ |*i* − *j*|.

Every column is linked to every other, so the constraint graph is complete. For four queens:

<!-- generated:constraint-graph example=queens_4 -->
```mermaid
graph LR
    v0((0)) --- v1((1))
    v0 --- v2((2))
    v0 --- v3((3))
    v1 --- v2
    v1 --- v3
    v2 --- v3
```
<!-- /generated -->

The choice of variables matters. With eight queens the "column → row" model has 8<sup>8</sup> = 16,777,216 assignments. A model that picks any 8 of the 64 squares has C(64, 8) = 4,426,165,368, more than 260 times as many.

### Sudoku

The variables are the 81 cells, and the domain of an empty cell is the digits 1–9. A given cell has a one-digit domain. The rule of the game concerns 27 groups: 9 rows, 9 columns and 9 boxes of 3 × 3, each with different digits. These are 27 "all different" constraints, which we write as pairs. Each group gives C(9, 2) = 36 pairs, 972 in total. A pair of cells in one row and one box, however, is counted twice, and so is a pair in one column and one box. There are 162 such pairs, which leaves 972 − 162 = 810 "≠" constraints. Every cell has 20 neighbours: 8 in its row, 8 in its column and 4 more in its box.

## CSP as search

A CSP can be solved with the ordinary search of module 2. A state is a partial assignment, the initial state is the empty assignment, and an action gives a value to one variable. The goal is a complete, consistent assignment.

Take *n* variables with *d* values each. If any unassigned variable may be assigned at each level, the first level has *n*·*d* branches, the second (*n* − 1)·*d*, and so on. The tree then has *n*!·*d*<sup>*n*</sup> leaves, while there are only *d*<sup>*n*</sup> complete assignments. The same assignment appears *n*! times, in different orders.

The order does not matter: {*X* = 1, *Y* = 2} is the same as {*Y* = 2, *X* = 1}. We say that a CSP is **commutative**. It is therefore enough to assign one fixed variable at each level of the tree. The tree then has *d*<sup>*n*</sup> leaves, and every solution lies at depth *n*. That is why CSPs are searched depth first: BFS would keep a whole level in memory, and the solutions are at the very bottom anyway (the strategies are compared in [lesson 2.5](../../02_search/05_comparing_strategies/README.md)).

## The warehouse day as a CSP

### Five rules

A warehouse day has opening hours, ramps (some with cooling) and a list of deliveries. Each delivery takes a whole number of hours, may need cooling and may need one of the forklifts. A plan gives each delivery a ramp and a start hour. A delivery of *d* hours that starts at *s* occupies the hours [*s*, *s* + *d*), so a delivery that ends at 10:00 and one that starts at 10:00 do not clash.

A plan is valid when it keeps five rules:

1. **hours:** every delivery starts no earlier than opening and ends no later than closing;
2. **cold:** a refrigerated delivery goes to a ramp with cooling. An ordinary delivery may go to any ramp;
3. **ramp:** two deliveries at one ramp do not overlap in time;
4. **order:** if the pair (*a*, *b*) is on the order list, *a* ends no later than *b* starts;
5. **forklift:** two deliveries that need the same forklift do not overlap in time, even at different ramps.

The days are stored in `data/schedules/*.toml` files and loaded with `DeliveryDay.from_file`. The smallest, `mini`, looks like this:

| | |
|---|---|
| Hours | 8:00–12:00 |
| Ramps | R1 with cooling, R2 without cooling |
| Deliveries | A: 2 h, refrigerated; B: 1 h, forklift W; C: 2 h, forklift W |
| Order | A before C |

### The model

A variable is a delivery, and its value is a pair (ramp, start hour), for example `("R1", 8)`. The rules then fall naturally into two groups:

- **rules 1 and 2** concern one delivery, so they are unary and go into the domains. A delivery's domain is every pair (ramp, start) at which it fits into the hours and stands at a suitable ramp;
- **rules 3–5** concern two deliveries, so they are binary constraints. The ramp rule joins every pair of deliveries, the forklift rule only pairs with the same forklift, and the order rule the pairs on the list.

The ramp rule involves every pair, so the constraint graph of a delivery day is complete.

Why are the ramp and the start one variable and not two? If delivery *a*'s ramp and its start were separate variables, the ramp rule for the pair *a*, *b* would involve four variables at once: two ramps and two starts. Such a constraint is not binary. Joining both decisions into one value brings every rule down to pairs.

## Trace it by hand

### Worked example

The `small` day runs from 6:00 to 14:00 and has three ramps: R1 with cooling, R2 and R3 without.

| Delivery | Time | Refrigerated | Forklift |
|---|---|---|---|
| D1 | 2 h | yes | — |
| D2 | 3 h | yes | — |
| D3 | 2 h | yes | — |
| D4 | 3 h | no | — |
| D5 | 2 h | no | W1 |
| D6 | 1 h | no | W1 |
| D7 | 2 h | no | W1 |
| D8 | 4 h | no | — |

Order: D4 before D6 and D1 before D5.

**Domains.**

- D1 is refrigerated, so it can only be at R1. It takes 2 hours and must end by 14:00, so it may start at 6, 7, …, 12. That makes 7 values: `("R1", 6)`, …, `("R1", 12)`.
- D4 may stand at any of the three ramps. It takes 3 hours, so it starts at 11 at the latest. That is 6 starts times 3 ramps, 18 values.
- The others are counted the same way: D2 has 6 values, D3 7, D5 21, D6 24, D7 21 and D8 15.

There are 7 · 6 · 7 · 18 · 21 · 24 · 21 · 15 = 840,157,920 complete assignments.

**Constraints.** The ramp rule gives 28 constraints, one for each of the C(8, 2) pairs. Forklift W1 is needed by D5, D6 and D7, which gives 3 pairs. The order list adds 2 pairs. That is 33 constraints in total.

**Checking a plan.** Take the plan D1 = (R1, 7), D2 = (R1, 9), D3 = (R1, 12), D4 = (R2, 7), D5 = (R2, 10), D6 = (R2, 13), D7 = (R3, 6), D8 = (R3, 8):

- R1: D1 occupies 7–9, D2 9–12, D3 12–14. The deliveries touch but do not overlap;
- R2: D4 7–10, D5 10–12, D6 13–14. R3: D7 6–8, D8 8–12;
- order: D4 ends at 10 and D6 starts at 13. D1 ends at 9 and D5 starts at 10;
- forklift W1: D7 6–8, D5 10–12, D6 13–14; nothing overlaps.

Every rule holds, so this is a solution.

### Your turn

Take the `mini` day from the table above.

1. Count how many values each delivery's domain has after rules 1 and 2. Write the results in `DOMAIN_SIZES`.
2. Check six plans. Each breaks at most one rule. Write the name of the broken rule in `VIOLATIONS`: `"hours"`, `"cold"`, `"ramp"`, `"order"` or `"forklift"`, and `"none"` for a valid plan.

| Plan | A | B | C |
|---|---|---|---|
| 1 | (R1, 8) | (R1, 9) | (R2, 10) |
| 2 | (R1, 8) | (R2, 9) | (R2, 10) |
| 3 | (R1, 8) | (R2, 9) | (R2, 11) |
| 4 | (R1, 9) | (R2, 8) | (R2, 10) |
| 5 | (R2, 8) | (R1, 9) | (R1, 10) |
| 6 | (R1, 8) | (R1, 10) | (R2, 10) |

## Properties

The size of the assignment space in this lesson's examples:

| Problem | Variables | Constraints | Complete assignments |
|---|---|---|---|
| map, 4 colours | 16 | 34 | 4<sup>16</sup> ≈ 4.3 · 10<sup>9</sup> |
| 8 queens | 8 | 28 | 8<sup>8</sup> ≈ 1.7 · 10<sup>7</sup> |
| sudoku `medium` (57 empty cells) | 81 | 810 | 9<sup>57</sup> ≈ 2.5 · 10<sup>54</sup> |
| day `mini` | 3 | 5 | work it out in exercise 1 |
| day `small` | 8 | 33 | ≈ 8.4 · 10<sup>8</sup> |
| day `peak` | 16 | 127 | ≈ 2.6 · 10<sup>21</sup> |

"Generate and test", which goes through every complete assignment, is enough for `mini`. For `small`, checking every assignment would take about an hour on an ordinary laptop, for `peak` several hundred million years, and for sudoku far longer than the universe has existed. Lesson 3.5 shows how backtracking search skips almost all of this space.

### Limitations

- **A person builds the model.** The choice of variables and domains decides whether the rules can be written as binary constraints and how large the space of assignments is.
- **A CSP looks for a consistent assignment, not the best one.** When we want the shortest or cheapest plan, optimization is needed, as in the optional lesson 4.5.
- **The rules are hard.** The model expresses neither preferences nor rules that may be broken at some price.
- **The space grows exponentially.** "Generate and test" is enough only for the `mini` day. Lesson 3.5 and the optional lesson 3.6 show how to prune the search.

## Common mistakes

1. **The last start left out.** A delivery of *d* hours may start at *closing* − *d* and end exactly at closing. `range(opening, closing - d)` loses this last start.
2. **Cold goods at any ramp.** The domain is built from every ramp without checking cooling. The model then accepts plans with frozen food at an ordinary ramp.
3. **Touching counted as overlap.** "Do not overlap" written with a strict inequality rejects two deliveries of which one ends at 10 and the other starts at 10. The hours are half-open intervals, so such a plan is valid.
4. **Order by start times.** The order constraint only checks that *a* starts before *b*. The rule requires *a* to finish before *b* starts.
5. **The order turned around.** The pair (*a*, *b*) is read as "*b* before *a*". The model then rejects every valid plan.
6. **A forklift checked at one ramp only.** The forklift constraint compares the hours only when both deliveries stand at the same ramp. A forklift, however, cannot be in two places at once.
7. **A lambda that remembers the last delivery.** The order relation is built in a loop as `lambda x, y: x[1] + duration <= y[1]`. The lambda reads `duration` only when it is called, and by then the variable holds the value from the loop's last pass. Every order constraint then uses the duration of the delivery in the last pair on the list.

The lesson's tests catch each of these mistakes.

## Task

### Part A: domains and rules by hand

Fill in the dictionary `DOMAIN_SIZES` and the list `VIOLATIONS` in `task.py` for the `mini` day from "Your turn".

### Part B: a model of the delivery day

Implement `delivery_csp(day)` in `task.py`. It returns a `CSP` for any day:

- the variables are the names of the deliveries in `day.deliveries`, in that order;
- a delivery's value is a tuple `(ramp name, start hour)`. A tuple, not a list, because values must be hashable;
- the domains already keep the hours and cooling rules;
- the ramp, order and forklift rules are binary constraints. Name them `"ramp"`, `"order"` and `"forklift"`: the test messages give the name of the constraint that rejected a plan.

From the day you can read `day.opens`, `day.closes`, `day.ramps` (fields `name`, `refrigerated`), `day.deliveries` (fields `name`, `duration`, `refrigerated`, `forklift`) and `day.precedence` (pairs of names). `task.py` does not import `introai.csp.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/03_games_and_csp/04_csp_modelling
```

The tests check the domains on three days, that valid plans are accepted and that plans breaking one rule are rejected. At the end the course's reference solver looks for a plan on your model. The messages name the delivery, the value and the rule the mistake concerns.

### Acceptance criteria

- All the lesson's tests pass.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **Every plan.** The tests check a few valid plans and a few wrong ones. A model that passes may still be wrong in a case nobody checked.
- **The order of values in a domain.** Domains are compared as sets. The order matters only for search in lesson 3.5, and before running the solver the tests put your model in a fixed order.
- **Constraint names.** They only serve the messages. A model with one combined constraint per pair passes too.
- **Understanding.** Passing tests do not prove that you can justify your choice of variables.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. How large are the assignment spaces of the map, the queens, sudoku and the three delivery days? How long does "generate and test" take on `mini`, and how long would it take on `small`?
2. What do the plans that the solver finds on your model for `small` and `peak` look like?
3. The `overbooked` day has no plan. What must change in the warehouse for it to have one?

## Review questions

1. Why do the ramp and the start hour form one variable and not two?
2. The constraint graph of a delivery day is complete. What does that tell you about the problem?
3. How would you add a lunch break from 12:00 to 13:00 during which no delivery runs? And the condition "D3 and D5 at the same ramp"?
4. Why does the "column → row" model of eight queens have 8<sup>8</sup> assignments rather than C(64, 8)? What do we gain?
5. Where do the 810 constraints of sudoku come from?

## If you get stuck

<details>
<summary>Hint 1: the domains</summary>

For each delivery build a list of pairs `(ramp.name, start)` in two loops: over the ramps (skip a ramp without cooling if the delivery is refrigerated) and over the starts from `day.opens` to the last one with `start + duration <= day.closes`. Check the result on the `mini` day: the number of values of delivery A should match your answer to Part A.

</details>

<details>
<summary>Hint 2: "do not overlap"</summary>

Delivery *a* occupies [*x*, *x* + *d*<sub>*a*</sub>) and *b* occupies [*y*, *y* + *d*<sub>*b*</sub>). They do not overlap when one ends before the other starts: `x + da <= y or y + db <= x`. The ramp constraint's relation gets two values `(ramp, start)` and may return `True` at once if the ramps differ.

</details>

<details>
<summary>Hint 3: a lambda in a loop</summary>

A lambda defined in a loop sees the loop's variables only when it is called, that is, their last values. If the relation uses a delivery's duration, pass it as a default argument: `lambda x, y, d=a.duration: x[1] + d <= y[1]`, or build the relation in a separate function.

</details>

## Key takeaways

- A CSP is variables, domains and constraints. A solution is a complete, consistent assignment.
- Unary constraints narrow domains, and global ones can be written as pairs. The choice of variables decides whether every rule can be written as a binary constraint.
- The constraint graph shows which decisions affect each other.
- Assignments are commutative, so CSP search assigns one variable per level and has *d*<sup>*n*</sup> leaves instead of *n*!·*d*<sup>*n*</sup>.

## What next

- After your own attempt, compare with the solution and answers in [solutions/03_games_and_csp/04_csp_modelling/](../../../solutions/03_games_and_csp/04_csp_modelling/).
- [Lesson 3.5](../05_backtracking/README.md) solves these models with backtracking search: it chooses the order of variables and values and prunes the domains after every assignment.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sec. 6.1 (the definition of a CSP and examples).
- R. Dechter, *Constraint Processing*, Morgan Kaufmann, 2003, ch. 1–2.
