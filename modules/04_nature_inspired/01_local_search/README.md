**English** | [Polski](README.pl.md)

# Lesson 4.1 — Local search and simulated annealing

**Core** · Prerequisites: 2.5 Comparing search strategies (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- describe a problem by a complete state, an objective function and a neighbourhood instead of a sequence of actions;
- trace hill climbing with 2-opt moves by hand and point out a local optimum;
- compute the probability that simulated annealing accepts a worse solution;
- implement hill climbing and simulated annealing for the order of picking in a warehouse;
- explain why local methods give no guarantee of optimality and when they are good enough anyway.

## The problem

A warehouse robot gets an order: a list of cells next to shelves where it has to pick up goods. It leaves the dock, visits all the cells in any order and comes back. The order of the visits decides how far it drives. This is almost the same problem as collecting parcels in lesson 2.5 and the optional lesson 2.7 (there the robot did not return to the dock), only much larger.

In lesson 2.5 A\* solved it exactly: a state was the pair (the robot's cell, the set of parcels still on the floor). With six parcels it needed over 6800 expansions, and roughly twice as many with each further parcel. A real order has dozens of lines. For 40 cells there are 40! ≈ 8 · 10<sup>47</sup> orders. The exact algorithm with the best known worst-case time guarantee, the Held–Karp dynamic programme, solves an order of 16 cells in under half a second in pure Python, but every two extra cells make it about five times slower. For 40 cells it would run for years and run out of memory.

We need a method that quickly finds a **good** tour, even if it cannot prove that it is the **best** one.

## Intuition

Instead of building a tour step by step, take any complete tour at once and improve it. If a small change makes the tour shorter, keep it. Repeat until no small change helps.

Imagine walking in the mountains in fog and wanting to get as low as possible. You only see the ground around you, so you go where it falls most steeply. You will reach the bottom of a valley, but you do not know whether there is a deeper one behind the ridge. This is **local search**: it remembers only the current solution and looks only at its neighbours. That is why it is fast and needs little memory, but it can get stuck.

Simulated annealing adds a little chance. Sometimes it goes uphill, to cross a ridge into another valley. At first it does so often, and later less and less.

## Formal model and pseudocode

### The complete-state formulation

In module 2 a state described **part** of a solution (where the robot is, what it has collected), and actions added further steps to it. That is an **incremental formulation**. Local search uses a **complete-state formulation**: a state is a whole solution, here a whole tour, and its neighbours are tours that differ from it a little. It is the same problem in a new representation. We are not looking for a path to a goal, but for the best state.

An order has stops numbered 1…*n*, and the dock is number 0. A tour is a list of stop numbers, each exactly once. The dock is left out, because every tour starts and ends there. The distance *d*(*a*, *b*) is the number of robot steps between two cells, found by BFS from lesson 2.2. The **objective function** is the length of the tour [*t*<sub>0</sub>, …, *t*<sub>*n*−1</sub>]:

*L* = *d*(0, *t*<sub>0</sub>) + *d*(*t*<sub>0</sub>, *t*<sub>1</sub>) + … + *d*(*t*<sub>*n*−1</sub>, 0).

We want to minimise it. All states together with their objective values form a **landscape**: short tours are valleys, long tours are hills.

### The neighbourhood

The neighbourhood says which tours count as close. Two natural choices:

- **Swap:** two stops exchange places. From [1, 2, 3, 4, 5] we get, for example, [1, 4, 3, 2, 5].
- **2-opt move (*i*, *j*):** reverse the part of the tour from position *i* to position *j* inclusive. From [1, 2, 3, 4, 5] the move (1, 3) gives [1, 4, 3, 2, 5], and the move (0, 4) reverses the whole tour.

Positions count from 0, and moves are ordered by *i*, then by *j*. Both neighbourhoods have *n*(*n* − 1)/2 neighbours. They differ in what they change. A 2-opt move removes only two edges from the tour and adds two new ones, because the middle part is simply driven the other way. A swap changes as many as four edges. A 2-opt move can therefore untangle a tour that crosses itself without spoiling the rest. Experiment 3 in the notebook shows how much this matters.

Distances are symmetric, so reversing the whole tour, the move (0, *n* − 1), gives a tour of the same length. Every tour has at least one neighbour of the same length.

### Hill climbing

**Hill climbing**, in its steepest-ascent version, checks all neighbours at every step and moves to the best one if it is better than the current state. The name comes from maximisation. We minimise the length, so we go downhill, but the algorithm is the same.

```text
function BEST-NEIGHBOUR(problem, tour) returns a move or None
    best_length ← L(tour); best_move ← None
    for i ← 0 to n − 2 do
        for j ← i + 1 to n − 1 do
            length ← L(2-OPT(tour, i, j))
            if length < best_length then
                best_length ← length; best_move ← (i, j)
    return best_move

function HILL-CLIMBING(problem, tour) returns a tour
    loop
        move ← BEST-NEIGHBOUR(problem, tour)
        if move = None then return tour
        tour ← 2-OPT(tour, move)
```

The comparison is strict (`<`). That is why of two equally good moves the first in order stays, and a neighbour of the same length does not count as an improvement. Without it, hill climbing would go back and forth forever between a tour and its reversal.

### Local optima, plateaus and restarts

Hill climbing ends at a **local optimum**: a state no neighbour of which is better. It need not be the **global optimum**, the best state of all. The landscape also has **plateaus**, areas where many neighbours have the same value. Hill climbing then does not know where to go.

Two simple remedies:

- **Sideways moves:** we allow a move to a neighbour of the same value, but only a limited number of times in a row. Without a limit the algorithm could wander around a plateau forever.
- **Random restarts** (random-restart hill climbing): we run hill climbing many times from random tours and keep the best result. If one climb reaches the global optimum with probability *p*, then *k* independent restarts reach it at least once with probability 1 − (1 − *p*)<sup>*k*</sup>.

### Simulated annealing

Annealing is a process from metallurgy: hot metal cools slowly, and its atoms have time to settle into a low-energy state. **Simulated annealing** carries the idea over to search. At every step it draws one neighbour at random instead of checking them all. It always accepts a better neighbour, and a worse one only with some probability. If the new tour is longer by Δ > 0, then at temperature *T* it is accepted with probability

*P* = e<sup>−Δ/*T*</sup>.

At a high temperature *P* is close to 1 and the algorithm wanders almost at random. At a low one *P* is close to 0 and the algorithm behaves like hill climbing with randomly drawn moves. The larger the worsening, the smaller the chance. Some values:

| Δ | *T* = 10 | *T* = 2 | *T* = 0.5 |
|---|---|---|---|
| 1 | 0.905 | 0.607 | 0.135 |
| 5 | 0.607 | 0.082 | 0.000 05 |
| 20 | 0.135 | 0.000 05 | ≈ 0 |

The temperature comes from a **schedule**: a function of the step number *t*. We use the exponential schedule from AIMA: *T*(*t*) = *k*·e<sup>−λ*t*</sup> for *t* below the limit, and 0 afterwards. In the course package it is `exponential_schedule(k, lam, limit)`. When the temperature falls to zero, the algorithm stops.

```text
function SIMULATED-ANNEALING(problem, tour, schedule, rng) returns a tour
    current ← tour; best ← tour
    L_current ← L(tour); L_best ← L_current
    for t ← 1, 2, … do
        T ← schedule(t)
        if T = 0 then return best
        (i, j) ← a random move drawn with rng
        next ← 2-OPT(current, i, j)
        L_next ← L(next)                        ▷ the only measurement in a step
        Δ ← L_next − L_current
        if Δ ≤ 0 or rng.random() < e^(−Δ/T) then
            current ← next; L_current ← L_next
            if L_current < L_best then best ← current; L_best ← L_current
```

This is the pseudocode from AIMA (Fig. 4.5) with one change: AIMA returns the current state at the end, we return the best one the algorithm has seen. At the end the temperature is low, so usually they are the same, but with too short a cooling the current tour can be worse than the best one, and remembering the best costs nothing.

Theory says that if the temperature falls slowly enough, annealing finds the global optimum with probability approaching 1. "Slowly enough", however, usually means longer than going through all states. In practice the schedule is chosen by experiment.

### Exploration and exploitation

Hill climbing only **exploits**: it goes where things are better right away. Random restarts and worse moves in annealing are **exploration**: trying places that look worse now but may lead somewhere better. If you did the optional lesson 3.8, you saw the same trade-off in the UCB1 formula. The temperature in annealing shifts it over time: much exploration at the start, almost pure exploitation at the end. Later lessons of this module show other knobs for the same trade-off.

### Local search for constraint satisfaction problems

Local search also works on the problems of module 3. The classic example from AIMA is 8 queens: a state is a board with one queen in each column, a neighbour is a board with one queen moved within its column, and the objective is the number of pairs of queens that attack each other. Steepest hill climbing solves only about 14% of random boards, and it stops after 3–4 moves on average, whether it succeeded or not. With 100 sideways moves it solves about 94%.

For constraint satisfaction problems AIMA gives the **min-conflicts** method: start from a complete assignment, then at each step take a random variable that violates some constraint and give it the value that breaks the fewest constraints. It solves 1000 queens in a few hundred steps, while in lesson 3.5 even backtracking with MRV and forward checking needed over a hundred assignments for 20 queens. Min-conflicts does not replace backtracking, though: it cannot tell that a problem has no solution.

### Limitations

- **No guarantee.** Local search does not know whether it has found the optimum. Nor can it prove that a problem has no solution.
- **Dependence on the neighbourhood.** A bad neighbourhood makes a landscape full of local optima. The choice of neighbourhood often matters more than the choice of algorithm.
- **Parameters.** Annealing needs a starting temperature and a cooling rate, and good values depend on the problem.
- **Randomness.** The result depends on the seed, so methods are compared over many runs, not one.

## Trace it by hand

### Worked example

An order of four cells. On the map D is the dock and the digits are the stop numbers:

<!-- generated:picking-map example=two_opt_worked -->
```text
##########################################
#........................................#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#........................................#
#.##3##.##.##.##.##.##.##.##.##.##.##.##.#
#2##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##1##.##.##.##.##.##.##.##.##.##.#
#........................................#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##4##.##.##.##.##.##.##.##.##.##.##.#
#D.......................................#
##########################################
```
<!-- /generated -->

The distances (0 is the dock):

<!-- generated:distance-table example=two_opt_worked -->
| | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **0** | 0 | 15 | 8 | 12 | 7 |
| **1** | 15 | 0 | 13 | 11 | 8 |
| **2** | 8 | 13 | 0 | 6 | 13 |
| **3** | 12 | 11 | 6 | 0 | 11 |
| **4** | 7 | 8 | 13 | 11 | 0 |
<!-- /generated -->

Hill climbing starts from the tour [1, 2, 3, 4]. At every step it checks the six 2-opt moves and takes the shortest neighbour (in bold):

<!-- generated:two-opt-table example=two_opt_worked lang=en -->
**Step 1.** Tour [1, 2, 3, 4], length 52.

| Move (i, j) | Tour | Length |
|---|---|---|
| (0, 1) | [2, 1, 3, 4] | 50 |
| **(0, 2)** | **[3, 2, 1, 4]** | **46** |
| (0, 3) | [4, 3, 2, 1] | 52 |
| (1, 2) | [1, 3, 2, 4] | 52 |
| (1, 3) | [1, 4, 3, 2] | 48 |
| (2, 3) | [1, 2, 4, 3] | 64 |

Shortest neighbour: move (0, 2), length 46 < 52.

**Step 2.** Tour [3, 2, 1, 4], length 46.

| Move (i, j) | Tour | Length |
|---|---|---|
| **(0, 1)** | **[2, 3, 1, 4]** | **40** |
| (0, 2) | [1, 2, 3, 4] | 52 |
| (0, 3) | [4, 1, 2, 3] | 46 |
| (1, 2) | [3, 1, 2, 4] | 56 |
| (1, 3) | [3, 4, 1, 2] | 52 |
| (2, 3) | [3, 2, 4, 1] | 54 |

Shortest neighbour: move (0, 1), length 40 < 46.

**Step 3.** Tour [2, 3, 1, 4], length 40.

| Move (i, j) | Tour | Length |
|---|---|---|
| (0, 1) | [3, 2, 1, 4] | 46 |
| (0, 2) | [1, 3, 2, 4] | 52 |
| (0, 3) | [4, 1, 3, 2] | 40 |
| (1, 2) | [2, 1, 3, 4] | 50 |
| (1, 3) | [2, 4, 1, 3] | 52 |
| (2, 3) | [2, 3, 4, 1] | 48 |

No neighbour is shorter than 40: a local optimum, so the climb stops.
<!-- /generated -->

Two details. The move (0, 3) always gives the same length as the current tour, because it reverses the whole tour. In step 2 the move (0, 2) goes back to the start tour, which is longer, so hill climbing will not take it. Hill climbing needs no memory of visited states, because it never moves to a state that is not strictly better.

Hill climbing stopped at a tour of length 40. Going through all 24 orders shows that this is also the global optimum, but hill climbing itself does not know it.

### Your turn

Another order of four cells:

<!-- generated:picking-map example=two_opt_exercise -->
```text
##########################################
#........................................#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#........................................#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##3##.##4##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#........................................#
#.##.##.##.##1##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##2##.##.##.##.##.##.##.##.##.##.##.#
#D.......................................#
##########################################
```
<!-- /generated -->

<!-- generated:distance-table example=two_opt_exercise -->
| | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **0** | 0 | 16 | 7 | 10 | 16 |
| **1** | 16 | 0 | 11 | 12 | 6 |
| **2** | 7 | 11 | 0 | 9 | 9 |
| **3** | 10 | 12 | 9 | 0 | 10 |
| **4** | 16 | 6 | 9 | 10 | 0 |
<!-- /generated -->

1. Hill climbing starts from the tour [1, 2, 3, 4]. Compute the lengths of all six 2-opt neighbours and write them in `NEIGHBOUR_LENGTHS`.
2. Which move does steepest hill climbing make? Write it in `BEST_MOVE`.
3. Continue the climb until no neighbour is shorter. Write the length of the tour where it stops in `LOCAL_OPTIMUM_LENGTH`.
4. Compute the probability that annealing accepts a move for the pairs (Δ, *T*) = (4, 10), (4, 2), (12, 10) and (−6, 2). Write them in `ACCEPTANCE`, rounded to four decimals. You may compute them in Python: `math.exp(-4 / 10)`.

## Properties

| | Steepest hill climbing | Simulated annealing |
|---|---|---|
| A step | *n*(*n* − 1)/2 tour evaluations | one tour evaluation |
| Memory | the current tour | the current and the best tour |
| Stops | at a local optimum | when the temperature falls to zero |
| Optimality | no (a local optimum) | no; only with unrealistically slow cooling |
| Randomness | no (except the start tour) | yes; the result depends on the seed |

In the reference version one climb on the 40-stop order and annealing with 20,000 steps take about 0.07 s each.

## Common mistakes

1. **Reversing one position short.** The slice `tour[i:j]` does not include position *j*. The move then reverses positions *i*…*j* − 1, and the move (*i*, *i* + 1) changes nothing.
2. **Changing the tour in place.** `two_opt` reverses the part inside the list it was given and returns it. Hill climbing then compares its next neighbours with a tour that is no longer the current one.
3. **The first better move instead of the best one.** `best_neighbour` returns the first move that shortens the tour instead of checking them all. That is a different algorithm (first-choice hill climbing), and it reaches different local optima than steepest hill climbing.
4. **The tie rule turned around.** A `<=` comparison between neighbours keeps the last of two equally good moves instead of the first.
5. **One step instead of a climb.** `hill_climbing` makes the best move once and returns the tour. It must repeat until `best_neighbour` returns `None`.
6. **The wrong sign in the exponent.** `math.exp(delta / temperature)` gives a number above 1 for Δ > 0, so every worse move is accepted. At a low temperature the result is too large for a float and the program stops with `OverflowError`.
7. **Annealing without worse moves.** Only moves that do not make the tour longer are accepted. That is hill climbing with random moves, and it gets stuck in every local optimum that has no neighbours of the same length.
8. **A temperature that never falls.** The temperature is read once, for *t* = 1, and used until the end. The algorithm then wanders through the whole run as it did at the start.
9. **Returning the last tour.** Annealing returns the current tour instead of the best one it has seen. With too short a cooling the current tour can be much longer.
10. **Randomness from the random module.** Moves or acceptance decisions are drawn with `random.sample` or `random.random` instead of the methods of `rng`. A run with the same seed then gives something different every time.
11. **Measuring the same tour again.** Annealing measures the current tour anew at every step instead of remembering its length. The result is the same, but every step uses two measurements instead of one, so the budget by which the experiments compare methods no longer adds up.

The lesson's tests catch each of these mistakes.

## Task

### Part A: hill climbing by hand

Fill in the constants `NEIGHBOUR_LENGTHS`, `BEST_MOVE`, `LOCAL_OPTIMUM_LENGTH` and `ACCEPTANCE` in `task.py` as described in "Your turn". The test accepts probabilities within 0.005.

### Part B: implementation

Implement five functions in `task.py`:

- `two_opt(tour, i, j)`: a new tour with positions *i*…*j* reversed; `tour` itself stays unchanged;
- `best_neighbour(problem, tour)`: the move (*i*, *j*) to the shortest neighbour if it is strictly shorter than `tour`, otherwise `None`. Of equal moves the first stays;
- `hill_climbing(problem, tour)`: steepest hill climbing from `tour`, returning the local optimum;
- `acceptance_probability(delta, temperature)`: 1 for Δ ≤ 0, otherwise e<sup>−Δ/*T*</sup>;
- `simulated_annealing(problem, tour, schedule, rng)`: annealing as in the pseudocode, returning the best tour it has seen.

Measure tours only with `problem.tour_length(tour)`. The tests count these measurements, so do not add up distances yourself. In annealing, measure each new tour once and keep the lengths of the current and the best tour in variables, as in the pseudocode: the measurements are the budget by which the experiments compare methods. Make every random choice with `rng`, for example `rng.sample(range(n), 2)` and `rng.random()`.

The tests compare hill climbing with the reference version move by move. They check annealing with fixed seeds: on the 12-stop order (`small_order()`) it must find the shortest tour, of length 124, in at least 8 of 10 seeds.

`task.py` does not import `introai.optimize.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/04_nature_inspired/01_local_search
```

Start with `two_opt`, then `best_neighbour` and `hill_climbing`. The annealing tests make sense only once `acceptance_probability` passes.

### Acceptance criteria

- All the lesson's tests pass.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **The quality of annealing on other problems.** The tests check two small problems. On a large order your cooling schedule may need other parameters.
- **Speed.** Slow code passes if it fits within the step limit, but it will get in your way in the notebook.
- **How the move is drawn.** The tests accept any way that uses `rng` and can give every pair *i* < *j*.
- **Understanding.** Passing tests do not prove that you can explain why annealing leaves a local optimum while hill climbing does not.
- **Getting around the import ban.** The test detects a plain import of `introai.optimize.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. How fast does the time of the exact Held–Karp algorithm grow with the number of cells?
2. Where do 30 climbs from random tours of the 40-stop order end?
3. Which neighbourhood, swap or 2-opt, gives shorter tours with the same budget?
4. How does the starting temperature affect annealing?
5. How do hill climbing and min-conflicts cope with the queens problem?
6. What does the best tour found look like on the map?

## Review questions

1. Why will `best_neighbour` never choose the move (0, *n* − 1)? What would happen if the comparison were not strict?
2. How does the complete-state formulation differ from the incremental formulation of module 2? What is a state and what is an action in each?
3. Hill climbing stopped at a tour of length 210, and the best known has 200. What can you do to get lower, and what does each option cost?
4. Why does annealing at a very high temperature throughout the run work worse than at a moderate one, even though it explores more?
5. Annealing and min-conflicts can find a solution of a very large problem. What can they not do that systematic search can, such as BFS from module 2 or backtracking from lesson 3.5?

## If you get stuck

<details>
<summary>Hint 1: two loops in best_neighbour</summary>

The outer loop goes over *i* from 0 to *n* − 2, the inner one over *j* from *i* + 1 to *n* − 1. Remember the length of the current tour as the best so far, and change it only when a neighbour is strictly shorter. At the end you then know at once whether any move helped.

</details>

<details>
<summary>Hint 2: a random move</summary>

`i, j = sorted(rng.sample(range(n), 2))` gives two different positions in increasing order. Every pair comes up with the same probability.

</details>

<details>
<summary>Hint 3: annealing does not find short tours</summary>

Check in turn: whether the temperature is read at every step, `schedule(t)`, with *t* growing; whether a worse move is accepted with probability e<sup>−Δ/*T*</sup> rather than always rejected; whether you remember and return the best tour, not the current one. If results differ between runs with the same seed, you use the `random` module somewhere instead of `rng`.

</details>

## Key takeaways

- Local search works on whole solutions: it remembers the current state and moves to its neighbours.
- Hill climbing always ends at a local optimum, which need not be global. Sideways moves and random restarts help but guarantee nothing.
- The neighbourhood defines the landscape. For tours 2-opt works much better than swapping two stops.
- Simulated annealing accepts worse solutions with probability e<sup>−Δ/*T*</sup>, and the temperature falls according to the schedule.
- Local methods prove neither optimality nor that there is no solution. But they work where exact methods no longer cope.

## What next

- After your own attempt, compare with the solution and answers in [solutions/04_nature_inspired/01_local_search/](../../../solutions/04_nature_inspired/01_local_search/).
- Lesson 4.2 develops a whole population of tours instead of one: a genetic algorithm. The 2-opt move comes back there as a mutation.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sections 4.1 (local search) and 6.4 (min-conflicts).
- S. Kirkpatrick, C. D. Gelatt, M. P. Vecchi, *Optimization by simulated annealing*, Science 220(4598), 1983, pp. 671–680.
- N. Metropolis et al., *Equation of state calculations by fast computing machines*, The Journal of Chemical Physics 21(6), 1953, pp. 1087–1092.
- G. A. Croes, *A method for solving traveling-salesman problems*, Operations Research 6(6), 1958, pp. 791–812.
- M. Held, R. M. Karp, *A dynamic programming approach to sequencing problems*, Journal of the Society for Industrial and Applied Mathematics 10(1), 1962, pp. 196–210.
