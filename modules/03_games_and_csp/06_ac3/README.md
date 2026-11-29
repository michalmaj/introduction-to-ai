**English** | [Polski](README.pl.md)

# Lesson 3.6 — Constraint propagation with AC-3

**Optional** · Prerequisites: 3.5 Backtracking with heuristics and forward checking (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- check whether an arc is consistent and narrow a domain with `revise`;
- trace the AC-3 algorithm by hand and say which arcs go back on the queue;
- explain why the result of AC-3 does not depend on the order of the arcs;
- compare MAC with forward checking: what we gain and what we pay;
- show a problem that is arc consistent and still has no solution.

## The problem

In lesson 3.5, after three steps on the three-colour map, mazowieckie had only red left, pomorskie only green, and warmińsko-mazurskie, which borders both, red or green. Nothing could be left for WN, but forward checking did not notice, because it looks only at the neighbours of the variable just assigned. The search walked on into a dead end.

We need a method that carries the effects of narrowing further: since MZ can only be red, WN cannot be red, and since PM can only be green, WN cannot be green.

## Intuition

Forward checking removes values from the domains of the assigned variable's neighbours and stops there. Constraint propagation goes further: every narrowing of a domain may narrow the neighbours' domains, then their neighbours', and so on, until nothing changes any more. Sometimes a domain becomes empty this way, and then we know there is no solution. Sometimes every domain is left with one value, and then the solution is ready without any search.

## Formal model and pseudocode

### Arc consistency

An **arc** is an ordered pair of neighbours (*X*, *Y*). Every binary constraint between *X* and *Y* gives two arcs: (*X*, *Y*) and (*Y*, *X*). The arc (*X*, *Y*) is **consistent** when every value in the domain of *X* has at least one value in the domain of *Y* that goes with it. Such a value is called a **support**. A problem is **arc consistent** when all its arcs are consistent.

The procedure `revise(X, Y)` removes from the domain of *X* the values that have no support in *Y*. Afterwards the arc (*X*, *Y*) is consistent.

### AC-3

The AC-3 algorithm (AIMA, Fig. 6.3) keeps a queue of arcs to check:

```text
function AC-3(csp, domains, queue) returns domains or failure
    while queue is not empty do
        (X, Y) ← remove the first arc from queue
        if REVISE(csp, domains, X, Y) then
            if the domain of X is empty then return failure
            for each Z in neighbours(X) − {Y} do
                add (Z, X) to queue, unless it is already there
    return domains

function REVISE(csp, domains, X, Y) returns true or false
    revised ← false
    for each x in the domain of X do
        if no y in the domain of Y goes with x then
            remove x from the domain of X
            revised ← true
    return revised
```

At the start the queue holds every arc, in both directions. The key moment is when the domain of *X* changes. The values of the neighbours *Z* may have had their support in one of the removed values of *X*, so the arcs (*Z*, *X*) must be checked again. The arc (*Y*, *X*) need not be, because the removed values of *X* had no support in *Y*, so they could not support any value of *Y*.

### Cost

Let *c* be the number of binary constraints and *d* the largest domain. There are 2*c* arcs. The arc (*Z*, *X*) goes back on the queue only when the domain of *X* shrinks, which can happen at most *d* times. Each arc is therefore checked at most *O*(*d*) times, and one call of `revise` compares every pair of values, which costs *O*(*d*<sup>2</sup>). In total AC-3 costs *O*(*c*·*d*<sup>3</sup>).

### The result does not depend on the order

A value removed by `revise` has no support in the neighbour's current domain, and domains only shrink, so it would have none later either. Any order of the arcs therefore removes only values that would have to go anyway. AC-3 ends when no arc can remove anything more. The result is the largest domains in which every arc is consistent, and there is only one. The order affects only the number of checks.

## Trace it by hand

### Worked example

The variables *X*, *Y*, *Z* have domains {1, 2, 3}, and the constraints are *X* < *Y* and *Y* < *Z*. The queue starts with the arcs (*X*, *Y*), (*Y*, *X*), (*Y*, *Z*), (*Z*, *Y*). In the table, "X" in the header means the first variable of the arc:

<!-- generated:ac3-table example=ac3_worked lang=en -->
| Step | Arc | Removed from X | Domain of X | Added to the queue |
|---|---|---|---|---|
| 1 | (X, Y) | 3 | {1, 2} | — |
| 2 | (Y, X) | 1 | {2, 3} | — |
| 3 | (Y, Z) | 3 | {2} | (X, Y) |
| 4 | (Z, Y) | 1, 2 | {3} | — |
| 5 | (X, Y) | 2 | {1} | — |

The queue is empty. Result: X {1}, Y {2}, Z {3}.
<!-- /generated -->

- **Step 1.** *X* = 3 has no larger *Y*, so it goes. *X* has no neighbour other than *Y*, so nothing goes back on the queue.
- **Step 2.** *Y* = 1 has no smaller *X*. The arc (*Z*, *Y*) is already waiting in the queue, so it is not added twice.
- **Step 3.** *Y* = 3 has no larger *Z*. The domain of *Y* changed, so the arc (*X*, *Y*) goes back on the queue: the values of *X* may have lost their support.
- **Steps 4–5.** *Z* loses 1 and 2, and *X* loses 2, because *Y* has only 2 left.

*X* was narrowed twice. A version that never puts arcs back would end with *X* ∈ {1, 2}.

### Your turn

The variables *A*, *B*, *C*, *D* have domains {1, 2, 3, 4}. The constraint graph:

<!-- generated:constraint-graph example=ac3_exercise -->
```mermaid
graph LR
    A((A)) ---|"A #lt; B"| B((B))
    B ---|"B #lt; C"| C((C))
    C ---|"C ≠ D"| D((D))
    A ---|"A + D = 5"| D
```
<!-- /generated -->

Trace AC-3. Start with every arc in both directions, in the order of the variables *A*, *B*, *C*, *D* and their neighbours. The result does not depend on the order, so you may also go your own way. Write the domains at the end of AC-3 in `AC3_DOMAINS` as sets, for example `{"A": {1, 2}, ...}`.

## Maintaining arc consistency (MAC)

AC-3 can run once, before the search, but it can also run after every assignment, in place of forward checking. That is **MAC** (*maintaining arc consistency*): after assigning *X* = *x*, the domain of *X* is just {*x*}, and the queue starts with the arcs (*Z*, *X*) for every unassigned neighbour *Z*. At first MAC does the same as forward checking. The difference appears when some neighbour loses values: forward checking stops there, while AC-3 goes on to check that neighbour's neighbours.

In the example from lesson 3.5, after assigning KP = 🟦, MAC removes red from WN, because MZ can only be red, and then green, because PM can only be green. The domain of WN becomes empty, so the search backtracks at once.

MAC costs more checks per assignment, but usually needs fewer assignments. Assignments and checks of the reference version, both with MRV:

| Problem | MRV + FC | MRV + MAC |
|---|---|---|
| map, 3 colours (no solution) | 45 / 429 | 9 / 597 |
| 20 queens | 145 / 5,973 | 52 / 39,766 |
| sudoku `hard` | 1,383 / 52,047 | 633 / 209,045 |
| day `peak` | 16 / 2,397 | 16 / 26,560 |
| day `overbooked` (no solution) | 42 / 3,109 | 12 / 7,607 |

## Properties and limitations

| | AC-3 |
|---|---|
| Result | the largest domains in which every arc is consistent; the same for any order of the arcs |
| Time | *O*(*c*·*d*<sup>3</sup>) |
| Memory | *O*(*c*) for the queue |
| What it guarantees | no removed value belongs to any solution, so an empty domain proves there is no solution; no empty domain does not prove that a solution exists |

Arc consistency is a necessary condition, not a sufficient one:

- **The three-colour map is arc consistent.** Every colour of a voivodeship has another colour as support at each neighbour, so AC-3 removes nothing. Yet there is no solution. The obstacle is the cycle of WP's seven neighbours from lesson 3.5, and AC-3 cannot see it, because it always looks at one pair of variables.
- **The `overbooked` day loses 22 values, but no domain becomes empty.** AC-3 does not see that nine hours of refrigerated deliveries will not fit into the eight hours of ramp R1, because that is a condition on all the refrigerated deliveries at once, not on pairs.
- **Sudoku: naked singles yes, hidden ones no.** AC-3 solves the `easy` sudoku in 6,620 checks. It finds **naked singles**: a cell with only one digit left removes it from all its neighbours. On the `medium` sudoku, however, it stops with 51 of the 81 cells decided. It does not see **hidden singles**. After AC-3, in row 2 (counting from 0) digit 3 can only go in cell (2, 5), whose domain is {3, 4}. Each arc, however, looks at two cells, and no pair implies that this cell must hold 3. That knowledge comes only from "all different" as one global constraint on the whole row.

Arc consistency is one of several levels of consistency:

- **node consistency:** every value meets the unary constraints. In lesson 3.4 we ensured it when building the domains;
- **arc consistency:** every value has a support at every neighbour;
- **path consistency:** every consistent pair of values of two variables has a support in every third variable. It notices, for example, that a triangle of voivodeships cannot be coloured with two colours, which arc consistency does not see.

Higher levels find more contradictions but cost more and more. In practice arc consistency is the most common, together with special algorithms for global constraints.

## Common mistakes

1. **One pass over the arcs.** Each arc is checked once, and no arc goes back on the queue. A variable whose domain must shrink a second time keeps values without support.
2. **Arcs put back the wrong way round.** After *X* changes, the arcs (*X*, *Z*) go on the queue instead of (*Z*, *X*). It is the values of the neighbours *Z* that may have lost their support, not the values of *X*.
3. **Support from every value.** `revise` keeps a value of *X* only if **every** value of *Y* goes with it. One is enough.
4. **An empty domain that nobody notices.** AC-3 does not check whether a domain became empty and returns domains with an empty one instead of reporting failure.
5. **Arcs in one direction.** The starting queue holds only the arc (*X*, *Y*) for each constraint. Values of *Y* without support in *X* stay.

The lesson's tests catch each of these mistakes.

## Task

### Part A: AC-3 by hand

Fill in the dictionary `AC3_DOMAINS` in `task.py` for the problem in "Your turn".

### Part B: implementation

Implement two functions in `task.py`:

- `revise(csp, domains, x, y)` removes from `domains[x]` the values without support in `domains[y]`. It changes the dictionary `domains` in place and returns `True` if it removed anything;
- `ac3(csp, domains=None, arcs=None)` returns the domains after AC-3, or `None` when one becomes empty. It starts from `domains` (by default `csp.domains`) and from the queue `arcs` (by default every arc in both directions). It works on a copy, so the dictionary it was given does not change.

The parameter `arcs` lets `ac3` serve as MAC: in the notebook your function gets the domains after an assignment and the arcs (*Z*, *X*) towards the assigned variable. `task.py` does not import `introai.csp.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/03_games_and_csp/06_ac3
```

The tests check `revise` on single arcs and compare the result of `ac3` with the reference version on five problems. The result does not depend on the order of the arcs, so it must match exactly.

### Acceptance criteria

- All the lesson's tests pass.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **The cost.** A version with a stack instead of a queue, or one that does not check whether an arc is already waiting in the queue, gives the same result, usually with more checks. On the `medium` sudoku the stack makes 1.4 times as many, and the queue with repeats 2.3 times as many. The tests accept both.
- **The order of the arcs.** For the same reason: there is only one result.
- **Understanding.** Passing tests do not prove that you can explain why the arc (*Y*, *X*) does not go back on the queue.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. How many generated sudoku does AC-3 solve on its own, without search, with 24, 28, 32, 36 and 40 givens?
2. MAC or forward checking: how many assignments and checks does each cost on five problems?
3. Arc consistency is not enough: what does AC-3 do with the three-colour map and with the `overbooked` day?

## Review questions

1. Why does the result of AC-3 not depend on the order in which arcs are taken off the queue?
2. After the domain of *X* changes at the arc (*X*, *Y*), the arcs (*Z*, *X*) go back on the queue. Why not (*X*, *Z*), and why not (*Y*, *X*)?
3. What does the three-colour map show about the strength and the weakness of arc consistency?
4. MAC or forward checking: what do we gain and what do we pay? When does MAC pay off?
5. What is a hidden single in sudoku, and why does AC-3 with "≠" constraints not see it?

## If you get stuck

<details>
<summary>Hint 1: revise</summary>

Build a tuple of the values `vx` in `domains[x]` for which `any(csp.satisfies(x, vx, y, vy) for vy in domains[y])`. If it is shorter than `domains[x]`, store it in `domains[x]` and return `True`.

</details>

<details>
<summary>Hint 2: the queue</summary>

Use `collections.deque` and a set `queued` of the arcs waiting in the queue. Take arcs with `popleft()` and remove them from the set. The default arcs are `[(x, y) for x in csp.variables for y in csp.neighbours(x)]`, that is every constraint in both directions.

</details>

<details>
<summary>Hint 3: what to add after a change</summary>

When `revise(csp, domains, x, y)` returns `True`, first check whether `domains[x]` is empty. If not, add the arc `(z, x)` for every `z` in `csp.neighbours(x)` except `y`. The arrow points at the variable that changed.

</details>

## Key takeaways

- The arc (*X*, *Y*) is consistent when every value of *X* has a support in *Y*. AC-3 makes every arc consistent and adds the arcs (*Z*, *X*) after every change of *X*.
- The result of AC-3 does not depend on the order of the arcs. It costs *O*(*c*·*d*<sup>3</sup>).
- MAC is AC-3 after every assignment: fewer assignments at the cost of more checks.
- An empty domain proves there is no solution, but arc consistency does not prove that one exists. AC-3 always looks at two variables at a time, so it cannot see odd cycles, conditions on total hours or hidden singles.

## What next

- After your own attempt, compare with the solution and answers in [solutions/03_games_and_csp/06_ac3/](../../../solutions/03_games_and_csp/06_ac3/).
- This is the last CSP lesson in module 3. The delivery day comes back in optional lesson 4.5, where a genetic algorithm solves it.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sec. 6.2 (constraint propagation, AC-3, path consistency and *k*-consistency) and 6.3.2 (MAC).
- A. K. Mackworth, *Consistency in networks of relations*, Artificial Intelligence 8(1), 1977, pp. 99–118.
