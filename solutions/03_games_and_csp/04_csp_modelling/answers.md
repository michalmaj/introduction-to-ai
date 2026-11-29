**English** | [Polski](answers.pl.md)

# Lesson 3.4 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/03_games_and_csp/04_csp_modelling/README.md).

## Part A

Answer:

```python
DOMAIN_SIZES = {"A": 3, "B": 8, "C": 6}
VIOLATIONS = ["ramp", "none", "hours", "order", "cold", "forklift"]
```

**Domains.** The day runs from 8:00 to 12:00.

| Delivery | Ramps | Starts | Values |
|---|---|---|---|
| A (2 h, refrigerated) | R1 only | 8, 9, 10 | 1 · 3 = 3 |
| B (1 h) | R1, R2 | 8, 9, 10, 11 | 2 · 4 = 8 |
| C (2 h) | R1, R2 | 8, 9, 10 | 2 · 3 = 6 |

The most common mistake is a start at 11 for a two-hour delivery (it would end at 13) or leaving out the start at 10, after which the delivery ends exactly at 12.

**Plans.**

| Plan | Answer | Why |
|---|---|---|
| 1 | `"ramp"` | A occupies R1 from 8 to 10, and B stands at R1 from 9 to 10 |
| 2 | `"none"` | B (9–10) and C (10–12) touch at R2, forklift W finishes B at 10 and starts C at 10, and A ends at 10, exactly when C starts |
| 3 | `"hours"` | C starts at 11 and takes 2 hours, so it would end at 13 |
| 4 | `"order"` | A ends at 11, and C starts at 10 |
| 5 | `"cold"` | A is refrigerated but stands at R2 |
| 6 | `"forklift"` | B (10–11 at R1) and C (10–12 at R2) need forklift W at the same time |

In plan 6, B starts at R1 at 10, exactly when A ends, so the ramp rule holds. It is a good test of whether touching is counted as a clash.

## Part B

The reference solution builds the domains in two loops, over the ramps and over the starts, and skips ramps without cooling for refrigerated deliveries. The constraints are made in a loop over pairs of deliveries: a `"ramp"` constraint for every pair, `"forklift"` for pairs with the same forklift, and finally `"order"` for the pairs on the order list. A helper `apart(da, db)` builds the "do not overlap" relation for two durations, so the lambda does not capture a loop variable.

Alternatives:

- [combined_relation.py](alternatives/combined_relation.py) has one constraint per pair of deliveries that checks the ramp, the forklift and the order together. The constraint graph is the same; only the split of the rules into constraints changes.
- [busy_hours_sets.py](alternatives/busy_hours_sets.py) describes a delivery by its set of busy hours and checks overlap as an intersection of sets. It filters the domains from the product of all ramps and hours and returns them as sets, so the order of values is arbitrary.

## Review questions

### 1. The ramp and the start as one variable

The ramp rule says: if two deliveries stand at the same ramp, their hours do not overlap. So it involves the ramp and the start of one delivery and the ramp and the start of the other. With separate variables for the ramp and the start, that is a constraint on four variables, not two. When a delivery's value is the pair (ramp, start), the same rule joins only two variables. So do the forklift and order rules. The price is larger domains: the number of ramps times the number of starts.

A good answer includes:

- the observation that the ramp rule needs both the ramp and the hours of both deliveries;
- the conclusion that with two variables per delivery the constraint would have four variables;
- the cost of joining them: a larger domain.

### 2. A complete constraint graph

Every pair of deliveries can clash, because any two may end up at the same ramp. The problem does not fall apart into independent pieces, and every decision can restrict every other one. In lesson 3.5 this means that after each assignment forward checking goes through all the remaining deliveries, and the degree heuristic cannot tell the deliveries apart, because each has the same number of neighbours.

A good answer includes:

- the cause: the ramp rule involves every pair;
- the conclusion that the problem cannot be split into independent parts.

### 3. A lunch break and a shared ramp

A lunch break concerns one delivery at a time, so it is a unary rule: from each delivery's domain we remove the starts whose hours [*s*, *s* + *d*) overlap 12:00–13:00, that is those with *s* < 13 and *s* + *d* > 12. The condition "D3 and D5 at the same ramp" concerns two deliveries, so it is a new binary constraint, for example `Constraint(("D3", "D5"), lambda x, y: x[0] == y[0], "same ramp")`.

A good answer includes:

- the break as a narrowing of the domains with a correct overlap condition;
- the shared ramp as a binary constraint on the pair D3, D5.

### 4. Eight queens: 8<sup>8</sup> instead of C(64, 8)

The "column → row" model puts exactly one queen in each column from the start. The space therefore holds no placement with two queens in one column, and each of those would be wrong anyway. The space shrinks from 4,426,165,368 to 16,777,216, more than 260 times, and the "different columns" constraint disappears because the model itself satisfies it.

A good answer includes:

- the rule "one queen per column" built into the choice of variables;
- a comparison of the sizes of the spaces;
- the conclusion that a good model removes some constraints instead of checking them.

### 5. The 810 constraints of sudoku

There are 27 groups (rows, columns, boxes), each with 9 cells, that is C(9, 2) = 36 pairs. That makes 972 pairs, but a pair of cells in one row and one box belongs to two groups, and so does a pair in one column and one box. There are 2 · 9 · 3 · 3 = 162 such pairs: each of the 9 boxes has 3 rows with 3 pairs each and 3 columns with 3 pairs each. That leaves 972 − 162 = 810. Counting neighbours gives the same result: each cell has 20, and 81 · 20 / 2 = 810.

A good answer includes:

- 27 groups of 36 pairs;
- subtracting the pairs counted twice, or the count through 20 neighbours.

## Experiments

Results of the reference implementation. Times depend on the computer.

| Problem | Variables | Constraints | Complete assignments |
|---|---|---|---|
| map, 4 colours | 16 | 34 | 4.29 · 10<sup>9</sup> |
| 8 queens | 8 | 28 | 1.68 · 10<sup>7</sup> |
| sudoku `medium` | 81 | 810 | 2.47 · 10<sup>54</sup> |
| day `mini` | 3 | 5 | 144 |
| day `small` | 8 | 33 | 8.40 · 10<sup>8</sup> |
| day `overbooked` | 9 | 41 | 5.88 · 10<sup>9</sup> |
| day `peak` | 16 | 127 | 2.63 · 10<sup>21</sup> |

- **Experiment 1.** "Generate and test" on `mini` checks 144 assignments and finds 4 plans: A always stands at R1 from 8, B at R2 at 8 or 9, and C at 10 at R1 or R2. One test of an assignment of the `small` day takes about 4 µs, so all of them would take about an hour. The `peak` day has only twice as many deliveries, but its space is 3 · 10<sup>12</sup> times larger, because the size grows exponentially with the number of variables. One more hour adds one more start at every ramp to each domain.
- **Experiment 2.** The solver finds a plan for `small` after 398 constraint checks, and for `peak` after 2,397. You can see that `peak` is filled to the hour: no ramp has a gap. The `peak` plan is not the only one: ramps R2, R3 and R4 do not differ in anything, so swapping whole rows gives more valid plans.
- **Experiment 3.** The refrigerated deliveries take 9 hours together, and the only cooled ramp is open for 8. The solver proves there is no plan after 3,109 checks, although there are 5.88 · 10<sup>9</sup> complete assignments. With cooling at R2 a plan is found after 485 checks. A longer day (`closes=15`) is enough too, because R1 then has 9 hours.
