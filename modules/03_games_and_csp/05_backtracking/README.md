**English** | [Polski](README.pl.md)

# Lesson 3.5 — Backtracking with heuristics and forward checking

**Core** · Prerequisites: 3.4 Modelling constraint satisfaction problems (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- describe backtracking search as depth-first search over partial assignments;
- choose a variable with the MRV heuristic, breaking ties by degree, and order values with the LCV heuristic;
- trace forward checking by hand and recognise a domain wipeout;
- explain why MRV without forward checking does nothing on *n* queens;
- implement these three parts and a search that uses them.

## The problem

In lesson 3.4 the `small` day had 840 million complete assignments, and going through them would take about an hour. The `peak` day has 2.6 · 10<sup>21</sup> of them, and sudoku 10<sup>54</sup>. A solution must therefore be found while looking at almost none of these assignments.

## Intuition

Backtracking search assigns the variables one by one and checks the constraints after each assignment. When a value clashes with something already assigned, it does not go further but tries the next value. When no value fits, it goes back to the previous variable. One clash early in the tree cuts off every assignment that starts the same way.

Two decisions strongly affect how much work is left: which variable to assign now, and in what order to try its values. The third thing is looking ahead: after an assignment, the values that no longer fit can be removed from the neighbours' domains at once, and a dead end can be noticed before the search walks into it.

## Formal model and pseudocode

### Backtracking search

This is the depth-first search of [lesson 2.2](../../02_search/02_bfs_dfs/README.md) over the tree of partial assignments from lesson 3.4: each level assigns one variable. The AIMA algorithm (Fig. 6.5), in a version that passes the current domains explicitly:

```text
function BACKTRACKING-SEARCH(csp) returns a solution or failure
    return BACKTRACK(csp, {}, domains of csp)

function BACKTRACK(csp, assignment, domains) returns a solution or failure
    if assignment is complete then return assignment
    var ← SELECT-UNASSIGNED-VARIABLE(csp, assignment, domains)
    for each value in ORDER-DOMAIN-VALUES(csp, var, assignment, domains) do
        if value is consistent with assignment then
            add {var = value} to assignment
            new ← INFERENCE(csp, var, value, assignment, domains)
            if new ≠ failure then
                result ← BACKTRACK(csp, assignment, new)
                if result ≠ failure then return result
            remove {var = value} from assignment
    return failure
```

`INFERENCE` returns new domains and leaves the old ones untouched. After backtracking it is therefore enough to go back to the old dictionary of domains, with no need to undo changes one by one.

With forward checking the test "value is consistent with assignment" always passes, because FC has already removed the values that conflict with the assignment. We keep it because without FC it is needed. It also counts towards the checks in the table below, so if you leave it out, your number of checks will be smaller.

### Choosing a variable: MRV

The **MRV** (*minimum remaining values*) heuristic chooses the variable with the fewest values left in its current domain. It is also called the "fail first" rule. If some variable cannot be given a value anyway, it is better to find out at once than after assigning ten others.

At the start all domains are usually equal, so MRV needs a tie-break. The course uses this rule:

1. the variable with the smallest current domain wins;
2. on a tie, the one with more **unassigned** neighbours wins (the degree heuristic). Such a variable constrains the most future decisions;
3. on a further tie, the one that comes first in `csp.variables` wins.

### Ordering values: LCV

The **LCV** (*least constraining value*) heuristic tries first the value that constrains the neighbours least. A value's cost is the number of values it would remove from the current domains of the **unassigned** neighbours. Values are sorted by cost, ascending, and values with equal cost keep their domain order (a stable sort). This is the "fail last" rule: we want one solution, so it pays to go where the most options remain.

MRV and LCV pull in opposite directions, but there is no contradiction. Every variable must be assigned anyway, so it pays to start with the hardest one. One value is enough, so it pays to choose the one that leaves the most options.

### Forward checking

After assigning *X* = *x*, **forward checking** goes through the unassigned neighbours of *X* and removes from their domains the values that clash with *x*. If some domain becomes empty, the assignment leads to a dead end, and the next value can be tried at once. Emptying a domain this way is a **domain wipeout**. In the course the function returns new domains, in which *X* keeps only *x*, or `None` on a wipeout.

### Why MRV needs forward checking

MRV compares current domains. Without forward checking the current domains do not change, so every variable has as many values as at the start. In *n* queens every column has *n* values and *n* − 1 neighbours, so MRV always chooses the first unassigned column. The search is then identical to plain backtracking. With 8 queens both make 113 assignments and 2,438 constraint checks, and with 20 queens 199,635 assignments and more than 25 million checks. MRV with forward checking needs 145 assignments on 20 queens.

## Trace it by hand

### Worked example

The map of the voivodeships with three colours: 🟥 red, 🟩 green, 🟦 blue. Three steps of search with MRV, the first value of the domain and forward checking. Each column shows the domains after that step, and **= 🟥** marks a variable that is already assigned:

<!-- generated:fc-table example=map_3 steps=3 lang=en -->
| Voivodeship | Start | WP = 🟥 | LD = 🟩 | KP = 🟦 |
|---|---|---|---|---|
| dolnośląskie (DS) | 🟥🟩🟦 | 🟩🟦 | 🟩🟦 | 🟩🟦 |
| kujawsko-pomorskie (KP) | 🟥🟩🟦 | 🟩🟦 | 🟦 | **= 🟦** |
| lubelskie (LU) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 |
| lubuskie (LB) | 🟥🟩🟦 | 🟩🟦 | 🟩🟦 | 🟩🟦 |
| łódzkie (LD) | 🟥🟩🟦 | 🟩🟦 | **= 🟩** | **= 🟩** |
| małopolskie (MA) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 |
| mazowieckie (MZ) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟦 | 🟥 |
| opolskie (OP) | 🟥🟩🟦 | 🟩🟦 | 🟦 | 🟦 |
| podkarpackie (PK) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 |
| podlaskie (PD) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 |
| pomorskie (PM) | 🟥🟩🟦 | 🟩🟦 | 🟩🟦 | 🟩 |
| śląskie (SL) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟦 | 🟥🟦 |
| świętokrzyskie (SK) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟦 | 🟥🟦 |
| warmińsko-mazurskie (WN) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩 |
| wielkopolskie (WP) | 🟥🟩🟦 | **= 🟥** | **= 🟥** | **= 🟥** |
| zachodniopomorskie (ZP) | 🟥🟩🟦 | 🟩🟦 | 🟩🟦 | 🟩🟦 |

MRV choices: WP (3 values, 7 unassigned neighbours) → LD (2 values, 5 unassigned neighbours) → KP (1 value, 3 unassigned neighbours).
<!-- /generated -->

- **Step 1.** At the start every domain has 3 values, so the degree breaks the tie. Wielkopolskie has 7 neighbours, more than any other, and gets red. Forward checking removes red from its neighbours' domains.
- **Step 2.** The smallest domains, with 2 values each, now belong to the neighbours of WP. Of these, łódzkie has the most unassigned neighbours: KP, MZ, OP, SL and SK, that is 5. Kujawsko-pomorskie has 4. LD gets green.
- **Step 3.** Kujawsko-pomorskie and opolskie have one value each. KP has 3 unassigned neighbours (MZ, PM, WN) and OP only 2 (DS, SL), so KP wins and gets blue.

After the third step MZ has only red left, PM only green, and WN red or green. WN borders both MZ and PM, so no colour will be left for it. Forward checking does not see this, because it checks only the neighbours of the variable just assigned. The conflict shows only when MZ or PM is assigned. Lesson 3.6 shows a method that sees it at once.

### Your turn

Take the three-colour map. Mazowieckie is already red and świętokrzyskie green. Each of these assignments was followed by forward checking. The neighbour table:

<!-- generated:neighbour-table example=map_3 lang=en -->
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

1. Which variable does MRV choose now, with this lesson's tie rule? Write its code in `MRV_CHOICE`.
2. That variable gets blue, and forward checking runs again. Write in `DOMAINS_AFTER_FC` the domains of its **unassigned** neighbours as sets of colours, for example `{"DS": {"red", "green"}}`. Use the English colour names `"red"`, `"green"`, `"blue"`.

## Properties

| | Backtracking with MRV, LCV and forward checking |
|---|---|
| Completeness | yes: with finite domains it finds a solution if one exists and reports when there is none |
| Time | O(*d*<sup>*n*</sup>) in the worst case, like any search over assignments; in practice orders of magnitude less |
| Memory | O(*n*<sup>2</sup>·*d*): each of the *n* levels keeps its own copy of the domains |

Assignments and constraint checks of the reference version. "> 300k" means the search was stopped after 300,000 checks. Two cells of the FC column, for 20 queens and the `medium` sudoku, were measured without a limit, to show what they really cost:

| Problem | plain | MRV | FC | MRV + FC | MRV + FC + LCV |
|---|---|---|---|---|---|
| map, 3 colours (no solution) | 3,165 / 17,751 | 702 / 3,633 | 363 / 2,292 | 45 / 429 | 45 / 792 |
| 8 queens | 113 / 2,438 | 113 / 2,438 | 88 / 1,128 | 75 / 1,053 | 39 / 1,617 |
| 20 queens | > 300k | > 300k | 145,151 / 4,187,648 | 145 / 5,973 | 31 / 31,157 |
| sudoku `medium` | > 300k | > 300k | 32,475 / 1,019,360 | 106 / 4,925 | 98 / 8,397 |
| sudoku `hard` | > 300k | > 300k | > 300k | 1,383 / 52,047 | 3,039 / 198,160 |
| day `peak` | > 300k | > 300k | > 300k | 16 / 2,397 | 2,076 / 119,112 |

What the table shows:

- **MRV without FC does not help on the queens,** for the reason given above. On the map it helps, because the degree breaks the ties, and the degree changes with every assignment.
- **MRV with FC is the biggest gain:** on 20 queens more than 25 million checks become 6 thousand.
- **LCV does not always pay off.** On 8 and 20 queens it reduces the number of assignments, but every value must be scored, which costs checks. On the hard sudoku and on the `peak` day it leads the search down a worse path, and there are more assignments.

## Limitations

- **Forward checking sees only direct neighbours.** A conflict between two unassigned variables, like WN in the example, shows only after a later assignment. Lesson 3.6 on arc consistency deals with this.
- **Backtracking is chronological.** After a failure the search goes back to the most recently assigned variable, even if it had nothing to do with the conflict. In the example, the domain of WN is emptied by the assignments of KP, MZ and PM. If the most recently assigned variable was one unrelated to WN, for example opolskie, plain backtracking goes back to it first and tries its remaining values, although none of them can help. **Backjumping** remembers which assignments caused the conflict and goes straight back to the latest of them. This course does not implement it.

## Common mistakes

1. **MRV without the tie-break.** With equal domains it simply takes the first variable. At the start of the search, when all domains are equal, MRV then chooses blindly.
2. **Degree counted with assigned neighbours.** The function breaks the tie by the number of all neighbours instead of only the unassigned ones. A variable whose neighbours are already assigned constrains no future decisions.
3. **LCV turned around.** The values are sorted from the most constraining, e.g. through `reverse=True` or a reversed sign of the key. That is the opposite of the rule we want.
4. **An empty domain passed on.** Forward checking removes values but does not check whether a domain became empty. The search then goes one level deeper and only there notices that a variable has no value left. The function also breaks its contract, which says to return `None` on a wipeout.
5. **Domains pruned in place.** Forward checking changes the dictionary it was given instead of a copy. After backtracking the search sees domains pruned by a branch that no longer exists.
6. **Forward checking whose result is thrown away.** The search checks whether forward checking returned `None`, but continues with the old domains. MRV then sees full domains, and the search makes millions of checks.
7. **An assignment that is never undone.** After a dead end the variable stays in the assignment. The search still treats it as assigned and misses solutions.
8. **LCV on the full domains.** A value's cost is counted on `csp.domains` instead of the current domains, or LCV sorts the values of `csp.domains[var]`. Values that forward checking has already removed come back into play, and the score no longer says how much a value really takes from the neighbours.

The lesson's tests catch each of these mistakes.

## Task

### Part A: MRV and forward checking by hand

Fill in the constants `MRV_CHOICE` and `DOMAINS_AFTER_FC` in `task.py` for the map in "Your turn".

### Part B: implementation

Implement four functions in `task.py`:

- `select_unassigned_variable(csp, assignment, domains)` returns the variable chosen by MRV with this lesson's tie rule;
- `order_domain_values(csp, var, assignment, domains)` returns a list of the values of `domains[var]` in LCV order;
- `forward_check(csp, var, value, assignment, domains)` returns new domains, or `None` on a wipeout. It does not change the dictionary `domains`;
- `backtracking_search(csp)` returns a solution (a dictionary) or `None`, using the three functions above.

`domains` are the current domains: a dictionary that gives each variable a tuple of its values. It starts as a copy `dict(csp.domains)`. `csp.domains` is read-only. `task.py` does not import `introai.csp.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/03_games_and_csp/05_backtracking
```

Each helper has its own tests on small problems. The search must solve the map, 8 queens, a sudoku and the `small` day, report that the three-colour map and the `overbooked` day have no solution, and stay within 300,000 constraint checks on 20 queens and the `medium` sudoku.

### Acceptance criteria

- All the lesson's tests pass.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **The exact number of checks.** The efficiency test leaves a wide margin: the reference version makes 31,157 and 8,397 checks against a limit of 300,000. A search with a small inefficiency passes.
- **Which solution is found.** When a problem has many solutions, the tests accept any valid one.
- **Memory.** Copying the domains at every level is not measured.
- **Understanding.** Passing tests do not prove that you can explain when LCV does not pay off.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. The heuristics table computed live with your functions: how many assignments and checks does each combination cost on the map, the queens, sudoku and the delivery days?
2. *n* queens for *n* from 4 to 40: how does the number of assignments grow with FC, MRV + FC and MRV + FC + LCV?
3. The map with four and with three colours: what does the colouring look like, and how many assignments does it take to prove that three colours are not enough?

## Review questions

1. Why does MRV without forward checking change nothing on *n* queens?
2. MRV chooses the variable "fail first" and LCV the value "fail last". Why is this not a contradiction?
3. On the hard sudoku LCV doubles the number of assignments. How is that possible, if it picks the values that leave the most options?
4. Why can the map of Poland not be coloured with three colours? Point to the part of the map that decides it.
5. Describe in your own words how backjumping differs from ordinary backtracking.

## If you get stuck

<details>
<summary>Hint 1: MRV</summary>

Go through `csp.variables`, skipping the assigned ones. For each variable compute a key: `(len(domains[var]), -number_of_unassigned_neighbours)`. Choose the variable with the smallest key: `min` returns the first of equal ones, so on a full tie the variable that comes earlier in `csp.variables` wins.

</details>

<details>
<summary>Hint 2: forward checking</summary>

Start with `new = dict(domains)`. For each unassigned neighbour `other`, build a tuple of the values `y` from `domains[other]` for which `csp.satisfies(var, value, other, y)` is true. If it is empty, return `None`; otherwise store it in `new[other]`.

</details>

<details>
<summary>Hint 3: the search</summary>

Write an inner function `backtrack(assignment, domains)` exactly as in the pseudocode. After a failed attempt remove the variable from the assignment (`del assignment[var]`), and try the next value with the old `domains`, not with the ones forward checking returned.

</details>

## Key takeaways

- Backtracking is depth-first search over partial assignments that goes back at the first conflict.
- MRV chooses the hardest variable (fail first), with ties broken by degree. LCV chooses the easiest value (fail last).
- Forward checking prunes the neighbours' domains after each assignment and detects wipeouts early. Without it MRV has nothing to compare.
- Forward checking does not see conflicts between unassigned variables, and plain backtracking goes back chronologically, even to variables that have nothing to do with the conflict.

## What next

- After your own attempt, compare with the solution and answers in [solutions/03_games_and_csp/05_backtracking/](../../../solutions/03_games_and_csp/05_backtracking/).
- Optional lesson [3.6](../06_ac3/README.md) presents AC-3 constraint propagation, which sees conflicts further than forward checking.
- Optional lesson 4.5 solves the same delivery day in a completely different way: with a genetic algorithm.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sec. 6.3 (backtracking search, MRV, LCV, forward checking, backjumping).
- R. M. Haralick, G. L. Elliott, *Increasing tree search efficiency for constraint satisfaction problems*, Artificial Intelligence 14(3), 1980, pp. 263–313.
