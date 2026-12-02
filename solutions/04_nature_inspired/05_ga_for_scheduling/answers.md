**English** | [Polski](answers.pl.md)

# Lesson 4.5 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/04_nature_inspired/05_ga_for_scheduling/README.md).

## Part A

The answer:

```python
CONFLICTS = 1
WAITING = 3
COST = 13
CHILD = {"A": ("R1", 8), "B": ("R2", 9), "C": ("R1", 10)}
CHILD_COST = 2
```

**The cost of the plan:**

<!-- generated:schedule-table example=schedule_exercise lang=en -->
The day: opens 8, closes 12; ramps R1 (refrigerated), R2; order: A before C. Weight 10.

| Delivery | Duration | Refrigerated | Forklift | Arrives | Ramp | Start | End | Waiting |
|---|---|---|---|---|---|---|---|---|
| A | 2 | yes | — | 8 | R1 | 9 | 11 | 1 |
| B | 1 | no | W | 9 | R2 | 9 | 10 | 0 |
| C | 2 | no | W | 8 | R2 | 10 | 12 | 2 |

Conflicts:

- order A → C: A ends at 11, C starts at 10.

Cost = 10 · 1 + 3 = 13.
<!-- /generated -->

B ends at 10 and C starts at 10 at the same ramp R2, with the same forklift W. The intervals [9, 10) and [10, 12) only touch, so that is not a conflict. The only conflict is the order: A ends at 11, and C was to start after A, at 10.

**The child of the crossover:**

<!-- generated:schedule-table example=crossover_exercise lang=en -->
A delivery's gene comes from P when the drawn number is below 0.5, and from Q otherwise. Weight 10.

| Delivery | P | Q | Draw | From | Child |
|---|---|---|---|---|---|
| A | (R1, 9) | (R1, 8) | 0.7 | Q | (R1, 8) |
| B | (R2, 9) | (R2, 11) | 0.2 | P | (R2, 9) |
| C | (R2, 10) | (R1, 10) | 0.5 | Q | (R1, 10) |

Conflicts: none.

Cost = 10 · 0 + 2 = 2.
<!-- /generated -->

The child has no conflicts: A at R1 ends at 10, and C at R1 starts at 10, so they touch and the order is kept. Only C waits, two hours (it arrived at 8). The child is better than both parents: two plans with conflicts produced a valid one.

## Part B

The reference solution follows the lesson's pseudocode. `crossover` and `mutate` build new dictionaries, and `conflicts` goes over all pairs of deliveries and checks the ramp, the forklift and the order separately.

Alternatives:

- [crossover_with_choice.py](alternatives/crossover_with_choice.py) chooses the parent of each gene with `rng.choice((a, b))`.
- [conflicts_by_sweep.py](alternatives/conflicts_by_sweep.py) groups deliveries by ramp and by forklift, and checks overlaps within each group on sorted intervals.
- [placements_by_filtering.py](alternatives/placements_by_filtering.py) lists every pair (ramp, hour), then drops those that break the rules.

## Review questions

### 1. Why the two kinds of rules are treated differently

The rules of hours, cold and arrival concern one delivery, so they can be kept when its gene is chosen: we only draw from the placements. Then no plan, random, crossed or mutated, breaks them, and no penalty is needed. The rules of ramp, forklift and order depend on two genes at once. A good gene for one delivery may clash with another delivery's gene, and crossover puts together genes from different parents, so they cannot be guaranteed by choosing genes independently. That is why they stay as a penalty.

A good answer includes:

- the split into rules of one delivery and rules of pairs;
- the observation that the first can be kept "by construction";
- an explanation of why crossover breaks the second.

### 2. Weight 1

With weight 1 one conflict costs as much as an hour of waiting. The best valid plan on the `rush` day has waiting 9, so it costs 9. A plan in which deliveries start right after their trucks arrive, but break a few rules, can cost less: in experiment 3 with weight 1 the algorithm ended with 4–6 conflicts and waiting 0–1, a cost of 4–7. For the algorithm such plans are simply better. The weight must be large enough that removing a conflict pays off more than a few hours of waiting.

A good answer includes:

- a comparison of the cost of a plan with conflicts and of a valid plan;
- data from experiment 3 or your own example;
- a conclusion about choosing the weight.

### 3. One conflict on the `overbooked` day

We can only say that the algorithm found no valid plan. It does not follow that there is none, because a genetic algorithm does not go through the space systematically and may simply have missed it. We know that there is no plan from the backtracking of lesson 3.5, which went through all possibilities with pruning. The day itself also shows the reason: the refrigerated deliveries take 9 hours in all, and the only refrigerated ramp works 8 hours.

A good answer includes:

- the distinction between "did not find" and "does not exist";
- the completeness of backtracking as the source of the proof;
- the cause of infeasibility (optional).

### 4. Backtracking that looks for the least waiting

We must change "return the first solution" into "go through all of them and remember the best", and to make that feasible, prune branches: if the waiting of the deliveries assigned so far is at least that of the best plan found, there is no point going deeper. That is branch and bound. Trying the earliest hours first also helps, because it gives a good plan quickly and with it strong pruning. In the notebook such a function finds the optimum of the `rush` day (9) in about 0.1 s. The cost, however, grows exponentially with the number of deliveries. With dozens of deliveries even a search with pruning can take hours, while the genetic algorithm still runs in a fraction of a second.

A good answer includes:

- remembering the best plan and pruning by waiting;
- a remark on the order of the values tried;
- the exponential cost for large days.

### 5. When to use which

Backtracking when validity is all that matters: when a plan simply has to exist, when the constraints are tight (the `peak` day) or when we must know that there is no plan (the `overbooked` day). A genetic algorithm when there are many valid plans and a goal such as waiting matters, and when the day is too large for an exact search with pruning. A combination often works well: backtracking gives a valid plan to start from, and a genetic algorithm or local search improves it.

A good answer includes:

- at least one situation for each method;
- the argument about proving infeasibility;
- the argument about the goal and the size of the problem.

## Your turn from the notebook

On the `rush` day, plans optimised for the cost "the waiting of refrigerated trucks counts three times" have the same short waiting of the refrigerated trucks (3 hours) as plans optimised for plain waiting, and sometimes a longer total waiting. Less is not possible: before 10 the only refrigerated ramp serves D3 (arrival 7, 3 hours), so D1 or D2 must wait. The best is for D2 (1 hour) to go in at 10 and for D1 to wait until 11. The new goal has little to improve here: with plain waiting the refrigerated trucks waited 3 hours in four seeds of five and 4 in one, and with the new goal 3 in all.

The goal "finish the day as early as possible" takes almost always the value 14 or 15 on this day. Such a flat cost does not tell better plans from worse ones, so selection has nothing to hold on to. It is better combined with a goal that changes with small changes of the plan, for example waiting.

## Measurements from the notebook

The reference version, population 100, 200 generations, mutation 0.1, the same computer as for the earlier lessons:

| Measurement | Result |
|---|---|
| Feasibility alone (weight 1000), conflicts in 5 seeds: `small` / `peak` / `overbooked` | 0 in all / 0 in one, 1 in four / 1 in all |
| Backtracking with MRV and FC: `small` / `peak` / `overbooked` | a plan at once / a plan at once / a proof that there is none |
| `rush`: waiting of the backtracking plan | 21 |
| `rush`: GA, weight 10, 10 seeds | all valid; waiting 9 (6 times), 10 (3 times), 12 |
| `rush`: the least waiting possible (branch and bound) | 9 |
| Weight 1 / 3 / 10 / 30: valid plans of 10 | 0 / 7 / 10 / 10 |
| Weight 3 / 10 / 30: waiting of the valid plans | 9–10 / 9–12 / 9–14 |
