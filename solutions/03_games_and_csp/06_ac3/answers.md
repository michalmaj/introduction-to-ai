**English** | [Polski](answers.pl.md)

# Lesson 3.6 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/03_games_and_csp/06_ac3/README.md).

## Part A

Answer:

```python
AC3_DOMAINS = {"A": {1, 2}, "B": {2, 3}, "C": {3, 4}, "D": {3, 4}}
```

AC-3 in the order of the reference version:

<!-- generated:ac3-table example=ac3_exercise lang=en -->
| Step | Arc | Removed from X | Domain of X | Added to the queue |
|---|---|---|---|---|
| 1 | (A, B) | 4 | {1, 2, 3} | — |
| 2 | (A, D) | — | {1, 2, 3} | — |
| 3 | (B, A) | 1 | {2, 3, 4} | — |
| 4 | (B, C) | 4 | {2, 3} | (A, B) |
| 5 | (C, B) | 1, 2 | {3, 4} | — |
| 6 | (C, D) | — | {3, 4} | — |
| 7 | (D, A) | 1 | {2, 3, 4} | (C, D) |
| 8 | (D, C) | — | {2, 3, 4} | — |
| 9 | (A, B) | 3 | {1, 2} | (D, A) |
| 10 | (C, D) | — | {3, 4} | — |
| 11 | (D, A) | 2 | {3, 4} | (C, D) |
| 12 | (C, D) | — | {3, 4} | — |

The queue is empty. Result: A {1, 2}, B {2, 3}, C {3, 4}, D {3, 4}.
<!-- /generated -->

The key steps:

- *A* < *B* removes 4 from *A* and 1 from *B*, and *B* < *C* removes 4 from *B* and 1 and 2 from *C*;
- *A* + *D* = 5 carries the domain of *A* over to *D*: *D* = 5 − *A*;
- after *B* changes, the arc (*A*, *B*) goes back on the queue, and *A* loses 3, because *B* has only {2, 3} left. *A* is narrowed twice, so a version that never puts arcs back ends with *A* ∈ {1, 2, 3};
- the change of *A* comes back through the arc (*D*, *A*), and *D* loses 2;
- *C* ≠ *D* removes nothing: every value of *C* has a different value in *D* as support.

The most common mistakes are missing the second narrowing of *A* or removing a value through *C* ≠ *D*. That constraint removes something only when some domain has a single value.

## Part B

The reference solution is the lesson's pseudocode: `revise` builds a new tuple of the values with support, and `ac3` keeps a `deque` queue and a set of the arcs waiting in it. The first thing `ac3` does is copy the domains with `dict(...)`, so the argument stays unchanged and `revise` only ever changes the copy.

Alternatives:

- [stack_ac3.py](alternatives/stack_ac3.py) takes arcs from a stack, not a queue. The result is the same, and the number of checks is usually a little higher: 20,151 instead of 14,069 on the `medium` sudoku.
- [set_domains.py](alternatives/set_domains.py) keeps the domains as sets and removes the values without support with a set difference. The tests compare domains as sets, so such a result is correct too.
- [queue_with_duplicates.py](alternatives/queue_with_duplicates.py) does not check whether an arc is already waiting in the queue. The same arc is sometimes checked several times in a row. The result does not change, but the `medium` sudoku takes 32,073 checks.

## Review questions

### 1. The order of the arcs

`revise` removes a value when it has no support in the neighbour's current domain. Domains only shrink, so nothing will save that value later: in any order it would have to go in the end. AC-3 stops when no arc removes anything more, that is at the largest domains in which every arc is consistent. There is only one such set of domains. The order therefore changes only the number of checks.

A good answer includes:

- the observation that a removed value never regains support, because domains only shrink;
- the conclusion that the result is the one largest set of arc-consistent domains.

### 2. Which arcs go back on the queue

After *X* changes, the values of the neighbours *Z* that were supported only by the removed values of *X* may have lost their support. The arc (*Z*, *X*) checks that. The arc (*X*, *Z*) checks the values of *X* against *Z*, and the domain of *Z* has not changed, so no support has gone. The arc (*Y*, *X*) need not be checked either: the removed values of *X* had no support in *Y*, so they went with no value of *Y* and could not support any of them.

A good answer includes:

- the argument for (*Z*, *X*): the values of *Z* may have lost their support;
- the argument against (*X*, *Z*): *Z* did not change;
- the argument against (*Y*, *X*): the removed values supported nothing in *Y*.

### 3. The three-colour map

AC-3 removes nothing from the map, because with three colours every colour of a voivodeship has two other colours at a neighbour as support. Yet there is no solution. The strength of arc consistency is cheap detection of contradictions between pairs of variables. Its weakness: it cannot see causes that involve many variables at once, such as the odd cycle of WP's seven neighbours from lesson 3.5. An empty domain proves there is no solution, but the absence of an empty domain proves nothing.

A good answer includes:

- the observation that the map is arc consistent yet has no solution;
- the cause: AC-3 looks at pairs, while the contradiction involves a cycle;
- the conclusion about AC-3's one-sided guarantee.

### 4. MAC or forward checking

MAC finds dead ends earlier, so it makes fewer assignments: 9 instead of 45 on the three-colour map, 12 instead of 42 on the `overbooked` day. Every assignment, however, costs more checks, because AC-3 goes further than the direct neighbours. On the `peak` day the number of assignments is the same, 16, while there are 11 times as many checks. MAC pays off on tight problems, where forward checking wanders through dead ends for a long time (hard sudoku, proofs that there is no solution), and when an assignment is expensive compared with a check.

A good answer includes:

- the gain: fewer assignments thanks to earlier detection of contradictions;
- the cost: more checks per assignment;
- an example where MAC does not pay off (`peak`) and a condition under which it does.

### 5. A hidden single

A hidden single is a digit that can go in only one cell of a row, column or box, although that cell still has other possible digits. After AC-3 on the `medium` sudoku, digit 3 in row 2 can go only in cell (2, 5), whose domain is {3, 4}. A "≠" constraint, however, joins only two cells, and each pair on its own allows that cell to hold 4. The conclusion "some cell must hold 3, and only one is left" requires looking at the whole row at once, that is the global constraint "all different".

A good answer includes:

- the definition of a hidden single, with an example;
- the explanation that no pair of cells forces that digit;
- the conclusion that a constraint on the whole group is needed.

## Experiments

Results of the reference implementation.

- **Experiment 1.** After AC-3 the `medium` sudoku has 51 of its 81 cells decided, and the unfinished rows show hidden singles, for example 3 in row 2. Of the generated puzzles, AC-3 alone solves 0 of 10 with 24 givens, 1 with 28, 6 with 32, 9 with 36 and 10 with 40. More givens mean more cells with a single digit at the start, and each such digit starts a chain of naked singles. The line rises fastest between 28 and 32 givens.
- **Experiment 2.** The results are those of the lesson's table. MAC reduces the number of assignments everywhere except on the `peak` day, where MRV with forward checking makes no backtrack at all (16 assignments for 16 deliveries). There MAC pays 11 times as many checks for nothing. MAC never makes fewer checks than forward checking on these problems; it comes closest on the map: 597 instead of 429.
- **Experiment 3.** AC-3 removes no colour from the map, and removes 22 values from the `overbooked` day without emptying a domain. Search proves that there is no solution in both cases. The condition "the refrigerated deliveries together take no longer than the cooled ramp is open" involves all the refrigerated deliveries at once. Propagation would see it as a global resource constraint, for example a *cumulative* constraint known from scheduling systems.
