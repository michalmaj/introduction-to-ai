**English** | [Polski](README.pl.md)

# Lesson 4.5 — A genetic algorithm for scheduling

**Optional** · Prerequisites: 4.3 Ant colony optimization (ACO) and 3.5 Backtracking with heuristics and forward checking (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- write a delivery schedule as an individual of a genetic algorithm;
- turn hard constraints into a penalty in the cost function and choose its weight;
- compute by hand the conflicts, waiting and cost of a schedule, and the child of a uniform crossover;
- implement the functions from which a ready genetic algorithm builds the plan of a day;
- explain when a genetic algorithm beats the backtracking of lesson 3.5, and when it does not.

## The problem

In lessons 3.4 and 3.5 you scheduled a day at the warehouse: every delivery gets a ramp and an hour so that all the rules are kept. Backtracking with MRV and forward checking did it in a flash. But it returned the first valid plan it found, not the best one.

In a real warehouse trucks arrive at different times, and every hour a driver spends at the gate costs money. A delivery cannot start before its truck arrives, and the warehouse wants the total **waiting** to be as short as possible. On the `rush` day (twelve trucks, most of them in the morning) the first plan from backtracking makes the trucks wait 21 hours in all, and it is possible to get down to 9.

So the problem has two layers: **hard constraints** (the plan must be valid) and a **goal** (among valid plans we want the one with the shortest waiting). Backtracking handles the first very well, and a genetic algorithm can help with the second.

## Intuition

The genetic algorithm of lesson 4.2 needs three things: an encoding of an individual, a fitness function and operators. We write the plan of a day simply as a dictionary: for every delivery a pair (ramp, start hour). That is one gene per delivery.

The constraints are the trouble. Crossing two valid plans often gives an invalid one: two deliveries at the same ramp at the same hour. We could reject such plans, but then for a long time we would have no valid individuals at all. Instead, we let plans break rules and add a **penalty** for every broken rule. A plan with conflicts is then simply very expensive, and selection weeds it out by itself.

## Formal model and pseudocode

### Arrivals and waiting

Every delivery has an arrival hour *a* of its truck. A day without arrivals (like the days of lesson 3.4) is treated as if every truck arrived at opening time. The package gives it as `day.arrival(delivery)`. A delivery of duration *d* started at *s* occupies the hours [*s*, *s* + *d*), as in lesson 3.4. The **waiting** of a plan is the sum of *s* − *a* over all deliveries.

### Placements and conflicts

We split the rules of lesson 3.4 into two groups.

- **Rules of one delivery:** working hours (*s* ≥ opening, *s* + *d* ≤ closing), cold (a refrigerated delivery only at a refrigerated ramp) and arrival (*s* ≥ *a*). For every delivery we list all pairs (ramp, hour) that keep them. These are its **placements**, the domain of lesson 3.4. Random plans and mutations choose only from them, so they never break these rules.
- **Rules of pairs of deliveries:** ramp (two deliveries at one ramp may not overlap), forklift (two deliveries with the same forklift may not overlap, even at different ramps) and order (the first delivery of a pair must end before the second starts). A plan may break these rules. Every break is one **conflict**: we count it once per pair and rule.

The intervals are half-open. A delivery that ends at 10 and one that starts at 10 do not overlap.

### Cost with a penalty

The cost of a plan is

cost = *w* · conflicts + waiting,

where *w* is the **penalty weight**. The algorithm minimises the cost. The weight decides how many hours of waiting are worth "paying" to remove one conflict. With *w* = 1 a conflict costs as much as an hour of waiting, so the algorithm readily breaks rules if the trucks wait less that way. With a very large *w* every plan with a conflict is worse than every valid one, but differences in waiting become hard to see against the penalty. Experiment 3 shows both extremes.

### Crossover and mutation

- **Uniform crossover:** the child takes the gene of each delivery from one of the parents, each with probability ½. Unlike the tours of lesson 4.2 there is no permutation to break here: every gene is independent, so the child is always a well-formed plan (although it may have conflicts).
- **Mutation:** each delivery, with probability `rate`, gets a new random placement.

Both operators make a new dictionary. The parents stay in the population unchanged, because one of them may be the elite.

### Pseudocode

The loop of the genetic algorithm is ready in `task.py`. You practised it in lesson 4.2:

```text
function GENETIC-ALGORITHM(day, rng, size, generations, rate, w, k)
    population ← size schedules from RANDOM-SCHEDULE(day, rng)
    costs ← COST(day, s, w) for each schedule s
    history ← [min(costs)]
    repeat generations times
        children ← [the cheapest schedule]                       ▷ elitism
        while |children| < size do
            a, b ← the cheapest of k schedules drawn with rng, twice
            append MUTATE(day, CROSSOVER(a, b, rng), rng, rate) to children
        population ← children;  costs ← COST of each
        append min(costs) to history
    return the cheapest schedule, history
```

You write the functions this loop uses:

```text
function PLACEMENTS(day, delivery)       ▷ ramps in file order, then hours ascending
    return every (ramp, s) with s ≥ ARRIVAL(delivery), s + duration ≤ closes,
           and a refrigerated ramp if the delivery is refrigerated

function CONFLICTS(day, schedule)
    count ← 0
    for each pair of deliveries (a, b):
        if same ramp and [s_a, s_a + d_a) overlaps [s_b, s_b + d_b) then count ← count + 1
        if a and b need the same forklift (not None) and they overlap then count ← count + 1
    for each precedence pair (first, second):
        if s_first + d_first > s_second then count ← count + 1
    return count

function COST(day, schedule, w) = w · CONFLICTS(day, schedule) + WAITING(day, schedule)
```

### What a genetic algorithm cannot do

- **Prove that there is no plan.** On the `overbooked` day (lesson 3.4) the algorithm gets stuck at one conflict. It does not know whether a plan exists and it has not found it yet, or whether there is none at all. Backtracking goes through the space systematically, so it knows.
- **Guarantee validity.** Even with a large penalty the result can have a conflict if the budget was too small. The plan has to be checked at the end.
- **Replace propagation where constraints are dense.** On the `peak` day, where every ramp-hour is taken, crossing two almost valid plans rarely gives a valid one. The algorithm often ends with one conflict, while backtracking with forward checking finds a plan at once.

A genetic algorithm gains the upper hand when there are many valid plans and we are looking for the best among them. That is the case on the `rush` day.

## Trace it by hand

### Worked example

The `mini` day of lesson 3.4 with arrival hours. A plan, penalty weight 10:

<!-- generated:schedule-table example=schedule_worked lang=en -->
The day: opens 8, closes 12; ramps R1 (refrigerated), R2; order: A before C. Weight 10.

| Delivery | Duration | Refrigerated | Forklift | Arrives | Ramp | Start | End | Waiting |
|---|---|---|---|---|---|---|---|---|
| A | 2 | yes | — | 8 | R1 | 8 | 10 | 0 |
| B | 1 | no | W | 9 | R2 | 9 | 10 | 0 |
| C | 2 | no | W | 8 | R2 | 9 | 11 | 1 |

Conflicts:

- ramp R2: B [9, 10) and C [9, 11);
- forklift W: B [9, 10) and C [9, 11);
- order A → C: A ends at 10, C starts at 9.

Cost = 10 · 3 + 1 = 31.
<!-- /generated -->

B and C stand at the same ramp and overlap in the hours [9, 10), so that is a ramp conflict. They also have the same forklift W, so that is a second conflict, although it concerns the same pair. The third conflict is the order: A must end before C, but it ends at 10, while C starts at 9.

### Your turn

**The cost of a plan.** The same day, another plan:

<!-- generated:schedule-table example=schedule_exercise lang=en show=inputs -->
The day: opens 8, closes 12; ramps R1 (refrigerated), R2; order: A before C. Weight 10.

| Delivery | Duration | Refrigerated | Forklift | Arrives | Ramp | Start |
|---|---|---|---|---|---|---|
| A | 2 | yes | — | 8 | R1 | 9 |
| B | 1 | no | W | 9 | R2 | 9 |
| C | 2 | no | W | 8 | R2 | 10 |
<!-- /generated -->

Compute the conflicts, the waiting and the cost (weight 10). Write them in `CONFLICTS`, `WAITING` and `COST`.

**The child of a crossover.** Parent P is the plan of the previous exercise, and parent Q is another plan. A number was drawn for each delivery:

<!-- generated:schedule-table example=crossover_exercise lang=en show=inputs -->
A delivery's gene comes from P when the drawn number is below 0.5, and from Q otherwise. Weight 10.

| Delivery | P | Q | Draw |
|---|---|---|---|
| A | (R1, 9) | (R1, 8) | 0.7 |
| B | (R2, 9) | (R2, 11) | 0.2 |
| C | (R2, 10) | (R1, 10) | 0.5 |
<!-- /generated -->

Write the child in `CHILD` (for example `{"A": ("R1", 8), ...}`), and its cost with weight 10 in `CHILD_COST`.

## Properties

| | A genetic algorithm with a penalty |
|---|---|
| A generation | as many cost evaluations as plans in the population |
| Memory | the whole population of plans |
| Stops | after the given number of generations |
| Validity of the result | not guaranteed; depends on the penalty weight and the budget |
| Optimality | no |
| Proof that there is no plan | no |

In the reference version a population of 100 plans for 200 generations on the `rush` day takes about 0.2 s.

### Limitations

- **No guarantees.** The genetic algorithm does not prove that there is no plan, and does not guarantee that the plan it finds satisfies all the rules.
- **The penalty weight has to be tuned.** Too small, and rules get broken; too large, and it hides the goal.
- **The result depends on chance.** Different seeds give different plans, so the results of many runs are compared.
- **When there are few correct plans, backtracking is better.** The genetic algorithm has the edge when there are many correct plans and we look for the best of them.

## Common mistakes

1. **Starting before the truck arrives.** The placements start at the warehouse's opening instead of at the arrival. The plan then looks excellent, because nobody waits, but deliveries start before their trucks are there.
2. **Cold goods at a warm ramp.** The placements of a refrigerated delivery include every ramp.
3. **Touching is not overlapping.** A `<=` comparison instead of `<` counts as a conflict two deliveries of which one ends at 10 and the other starts at 10. The algorithm then rejects valid plans.
4. **Forgetting the forklifts.** The conflicts leave out the forklift rule. Two deliveries with the same forklift at different ramps at the same hour go unpunished.
5. **Waiting since the morning.** Waiting is counted from the warehouse's opening, not from the arrival. A truck that arrived at 12 and started at 12 then "waits" six hours.
6. **A penalty without a weight.** The cost is conflicts + waiting, without multiplying by the weight. One conflict then costs as much as an hour of waiting, and the algorithm prefers breaking rules.
7. **A parent changed in place.** Crossover writes the second parent's genes into the first parent's dictionary and returns it. The parent in the population turns into the child, although its cost was computed earlier.
8. **Mutation that ignores the rate.** Every delivery gets a new placement, whatever `rate` is. Every child is then in effect a random plan.
9. **Mutating the parent.** Mutation changes the dictionary it was given and returns it. In the given loop `mutate` gets the child that crossover has just built, so nothing breaks, but only because crossover makes a new dictionary. A function that changes its argument breaks the population as soon as someone calls it on one of its plans.
10. **No forklift is not a shared forklift.** The comparison `a.forklift == b.forklift` is `True` also for two deliveries that need no forklift at all, because `None == None`. There are then too many conflicts, and valid plans look invalid.
11. **Randomness from the random module.** Random plans, crossover or mutation use functions of the `random` module instead of the methods of `rng`. A run with the same seed then gives something different every time.

The lesson's tests catch each of these mistakes.

## Task

### Part A: cost and child by hand

Fill in the constants `CONFLICTS`, `WAITING`, `COST`, `CHILD` and `CHILD_COST` in `task.py` as described in "Your turn".

### Part B: implementation

Implement seven functions in `task.py`:

- `placements(day, delivery)`: the list of placements (ramp, hour);
- `random_schedule(day, rng)`: a plan in which every delivery has a placement chosen with `rng.choice` from its placements;
- `waiting(day, schedule)`: the sum of start − arrival;
- `conflicts(day, schedule)`: the number of breaks of the ramp, forklift and order rules, counted once per pair and rule; a delivery that needs no forklift has `forklift` equal to `None` and shares no forklift with anyone;
- `cost(day, schedule, weight)`: weight · conflicts + waiting;
- `crossover(a, b, rng)`: a new plan, each gene from `a` or `b` with probability ½;
- `mutate(day, schedule, rng, rate)`: a new plan, each delivery with probability `rate` at a new random placement.

The function `genetic_algorithm` at the end of the file is ready and uses them: do not change it. Do not change the plans you are given either; make new dictionaries. Make every random choice with `rng`.

The tests check `placements`, `waiting`, `conflicts` and `cost` exactly, and crossover and mutation by their properties over many seeds. At the end they run the ready algorithm with your functions on the `rush` day: in at least 8 of 10 seeds it must find a valid plan with a waiting of at most 13 hours.

`task.py` does not import `introai.optimize.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/04_nature_inspired/05_ga_for_scheduling
```

Start with `placements`, `waiting` and `conflicts`, which use no randomness.

### Acceptance criteria

- All the lesson's tests pass.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **The order of the placements.** The tests compare them as sets.
- **The choice of the penalty weight.** The run of the algorithm in the tests uses weight 10. Experiment 3 shows how the weight changes the result.
- **Speed.** Slow code passes, but the experiments in the notebook will take long.
- **Understanding.** Passing tests do not prove that you can explain why on the `overbooked` day the genetic algorithm will not find a plan and does not know why.
- **Getting around the import ban.** The test detects a plain import of `introai.optimize.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. How does the genetic algorithm cope with feasibility alone on the `small`, `peak` and `overbooked` days?
2. How much waiting does the backtracking plan give, and how much the plans of the genetic algorithm on the `rush` day?
3. How does the penalty weight affect validity and waiting?
4. Your turn: what changes when the goal is different?

## Review questions

1. Why do we build the rules of hours, cold and arrival into the placements, but turn the rules of ramp, forklift and order into a penalty?
2. With weight 1 the algorithm found a valid plan in no seed. Explain it with an example: what does a plan with one conflict cost, and what does a valid one cost?
3. On the `overbooked` day the genetic algorithm ended with one conflict. What can you say about the day, and what can you not?
4. The backtracking of lesson 3.5 found a plan with waiting 21. How would you change backtracking to look for the plan with the least waiting? What would it cost?
5. When would you choose a genetic algorithm to build a plan, and when backtracking?

## If you get stuck

<details>
<summary>Hint 1: placements</summary>

These are two loops: over the ramps (skip the non-refrigerated ones if the delivery is refrigerated) and over the hours from `day.arrival(delivery)` to `day.closes - delivery.duration` inclusive.

</details>

<details>
<summary>Hint 2: overlapping intervals</summary>

The intervals [*s*<sub>1</sub>, *e*<sub>1</sub>) and [*s*<sub>2</sub>, *e*<sub>2</sub>) overlap exactly when *s*<sub>1</sub> < *e*<sub>2</sub> and *s*<sub>2</sub> < *e*<sub>1</sub>. Go over all pairs of deliveries (`for i, a in enumerate(...)` and `for b in ...[i + 1:]`), and check the ramp and the forklift separately for each pair.

</details>

<details>
<summary>Hint 3: the algorithm finds no valid plan</summary>

Check in turn: whether `cost` multiplies the conflicts by the weight; whether `mutate` changes a delivery only with probability `rate`; whether crossover and mutation make new dictionaries instead of changing a parent (the elite must survive unchanged); whether two deliveries without a forklift (`forklift` is `None`) are kept from counting as a forklift conflict.

</details>

## Key takeaways

- The plan of a day can be written as an individual: one gene (ramp, hour) per delivery.
- Rules of one delivery go into the placements, and rules of pairs become a penalty: cost = weight · conflicts + goal.
- The penalty weight is a parameter: too small lets rules be broken, too large hides the goal.
- A genetic algorithm does not prove that there is no plan and does not guarantee validity. Backtracking does both, but does not optimise a goal.
- A genetic algorithm has the upper hand when there are many valid plans and we are looking for the best among them.

## What next

- After your own attempt, compare with the solution and answers in [solutions/04_nature_inspired/05_ga_for_scheduling/](../../../solutions/04_nature_inspired/05_ga_for_scheduling/).
- The optional lesson [4.6](../06_boids/README.md) shows how order appears in a fleet of robots from local rules, and [4.7](../07_metaphor_zoo/README.md) takes a critical look at "nature-inspired" methods.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sections 4.1.4 (evolutionary algorithms) and 6 (constraint satisfaction problems).
- A. E. Eiben, J. E. Smith, *Introduction to Evolutionary Computing*, 2nd ed., Springer, 2015, chapter 13 (constraint handling).
- C. A. Coello Coello, *Theoretical and numerical constraint-handling techniques used with evolutionary algorithms: a survey of the state of the art*, Computer Methods in Applied Mechanics and Engineering 191(11–12), 2002, pp. 1245–1287.
- G. Syswerda, *Uniform crossover in genetic algorithms*, in: *Proceedings of the Third International Conference on Genetic Algorithms*, 1989, pp. 2–9.
