**English** | [Polski](answers.pl.md)

# Lesson 3.5 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/03_games_and_csp/05_backtracking/README.md).

## Part A

Answer:

```python
MRV_CHOICE = "LD"
DOMAINS_AFTER_FC = {
    "KP": {"green"},
    "OP": {"red", "green"},
    "SL": {"red"},
    "WP": {"red", "green"},
}
```

**Domains after the two assignments.** MZ = red removes red from KP, LU, LD, PD, SK and WN. SK = green removes green from LU, LD, MA, PK and SL (MZ is already assigned). What is left:

| Voivodeship | Domain | Unassigned neighbours |
|---|---|---|
| lubelskie (LU) | 🟦 | PK, PD: 2 |
| łódzkie (LD) | 🟦 | KP, OP, SL, WP: 4 |
| KP, PD, WN | 🟩🟦 | |
| MA, PK, SL | 🟥🟦 | |
| the others | 🟥🟩🟦 | |

**The MRV choice.** LU and LD have one value each. The tie is broken by the number of unassigned neighbours: LD has 4 and LU 2, so MRV chooses LD. Counting all neighbours gives LD 6 and LU 4, the same result by chance, but for the wrong reason.

**Forward checking after LD = blue.** The unassigned neighbours of LD are KP, OP, SL and WP. Each loses blue: KP has only green left, OP and WP red or green, and SL only red. The most common mistake is starting from the full domains instead of those after the two assignments. KP and SL would then end up with two colours.

## Part B

The reference solution:

- MRV computes for each unassigned variable a key (the size of its current domain, minus the number of unassigned neighbours) and takes the `min` over `csp.variables`. `min` returns the first of equal ones, which takes care of the last tie rule;
- LCV sorts `domains[var]` with `sorted` and the key "how many values would this value remove from the unassigned neighbours". `sorted` is stable, so ties keep the domain order;
- forward checking starts from `dict(domains)`, gives the assigned variable its single value and returns `None` at the first empty domain;
- the search is the lesson's pseudocode with an inner function `backtrack(assignment, domains)`.

Alternatives:

- [no_redundant_check.py](alternatives/no_redundant_check.py) skips `csp.consistent`. With forward checking this is safe: every value left in a current domain has already been checked against every assigned neighbour. It saves some checks.
- [functional_backtracking.py](alternatives/functional_backtracking.py) builds a new assignment dictionary `{**assignment, var: value}` at each level. Nothing has to be removed after backtracking, because the caller keeps its own, shorter assignment.

## Review questions

### 1. MRV without forward checking on the queens

MRV compares the current domains, and without forward checking nothing changes them. Every column has *n* values to the very end. The degree breaks the tie, but the queens' graph is complete, so every unassigned column has the same number of unassigned neighbours. The last rule remains: the first column in order. That is exactly what plain backtracking chooses, so both searches take the same steps: 113 assignments on 8 queens.

A good answer includes:

- the observation that without FC the domains do not change;
- a tie in degree too, because the graph is complete;
- the conclusion that MRV comes down to the order of the variables.

### 2. Fail first, fail last

Every variable must be assigned in the end, so the order of the variables does not change what has to be done, only when a conflict shows up. The variable with the smallest domain will reveal a dead end soonest, so it pays to start with it. Only one value is needed, so it pays to choose the one that leaves the most options and most likely leads to a solution. Both rules serve the same goal: the smallest possible search tree.

A good answer includes:

- the difference: every variable must be assigned, while only one value is needed;
- the conclusion that both heuristics make the tree smaller.

### 3. LCV on the hard sudoku

LCV is a heuristic: it scores a value by how much it removes from the neighbours right now, not by whether it leads to a solution. The value that constrains least today may lead into a large subtree with no solution. One such choice high in the tree is enough for the search to spend thousands of assignments in a dead end. On the `hard` sudoku LCV makes 3,039 assignments instead of 1,383. On top of that, every value's score costs checks, so there are almost four times as many checks. The same happens on the `peak` day: 2,076 assignments instead of 16.

A good answer includes:

- the remark that LCV judges locally and can be wrong;
- the effect of one bad choice high in the tree;
- the cost of scoring the values.

### 4. Why three colours are not enough

Wielkopolskie borders seven voivodeships: ZP, PM, KP, LD, OP, DS and LB. They themselves form a cycle: ZP–PM–KP–LD–OP–DS–LB–ZP. A cycle of odd length cannot be coloured with two colours, because the colours would have to alternate, and the seventh voivodeship would get the colour of the first. The cycle therefore needs three colours, and WP borders each of them and needs a fourth.

A good answer includes:

- the cycle of WP's seven neighbours;
- the argument that an odd cycle needs three colours;
- the conclusion that WP needs a fourth.

### 5. Backjumping

After a failure, plain backtracking goes back to the most recently assigned variable, even if it had nothing to do with the conflict, and tries its remaining values. Backjumping records which assignments caused the conflict (the conflict set) and goes straight back to the latest of them. The variables between it and the failure are skipped, because changing their values would not help anyway.

A good answer includes:

- the conflict set, the assignments responsible for the failure;
- going back to the latest of them, skipping unrelated variables.

## Experiments

Results of the reference implementation. In `"mine"` mode the table may differ if your functions break ties or count costs differently.

- **Experiment 1.** Where the problems overlap with the lesson's table, the numbers are the same. The exception is FC on 20 queens and the `medium` sudoku: the notebook has a limit of 300,000 events and shows "> limit", while the lesson measured those two cells without a limit. The "plain" and "MRV" columns are identical for the queens, for the reason in question 1. On the map MRV helps even without FC, because the degree breaks the ties, and the degree changes with every assignment. LCV reduces the number of assignments on the queens (75 → 39 on eight, 145 → 31 on twenty) but increases the number of checks, because scoring the values costs checks too. The reference `backtracking_search` makes as many checks as the "MRV+FC+LCV" column. Your own version may make somewhat more or fewer, for example when it skips `csp.consistent`.
- **Experiment 2.** With a limit of a million events plain backtracking gets to *n* = 17, and FC alone to *n* = 19. MRV + FC and MRV + FC + LCV get to 40 and usually need from a few dozen to a few hundred assignments. The lines are jagged because the number of assignments depends on how early the first solution lies in the search order, and that changes irregularly with *n*. LCV does not always help: for more than half of the values of *n* (for example 11, 13 and 36) it makes more assignments than MRV + FC alone.
- **Experiment 3.** The search finds four colours at once, without backtracking: 16 assignments. Proving that three colours are not enough costs 45 assignments and 429 checks. The search does not see the cycle around WP; it checks the cases one by one: after WP is assigned, every choice of colours on the cycle ends with some domain wiped out.
