**English** | [Polski](answers.pl.md)

# Lesson 4.1 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/04_nature_inspired/01_local_search/README.md).

## Part A

The answer:

```python
NEIGHBOUR_LENGTHS = {(0, 1): 56, (0, 2): 52, (0, 3): 62, (1, 2): 62, (1, 3): 48, (2, 3): 56}
BEST_MOVE = (1, 3)
LOCAL_OPTIMUM_LENGTH = 44
ACCEPTANCE = [0.6703, 0.1353, 0.3012, 1.0]
```

The whole climb, step by step:

<!-- generated:two-opt-table example=two_opt_exercise lang=en -->
**Step 1.** Tour [1, 2, 3, 4], length 62.

| Move (i, j) | Tour | Length |
|---|---|---|
| (0, 1) | [2, 1, 3, 4] | 56 |
| (0, 2) | [3, 2, 1, 4] | 52 |
| (0, 3) | [4, 3, 2, 1] | 62 |
| (1, 2) | [1, 3, 2, 4] | 62 |
| **(1, 3)** | **[1, 4, 3, 2]** | **48** |
| (2, 3) | [1, 2, 4, 3] | 56 |

Shortest neighbour: move (1, 3), length 48 < 62.

**Step 2.** Tour [1, 4, 3, 2], length 48.

| Move (i, j) | Tour | Length |
|---|---|---|
| (0, 1) | [4, 1, 3, 2] | 50 |
| **(0, 2)** | **[3, 4, 1, 2]** | **44** |
| (0, 3) | [2, 3, 4, 1] | 48 |
| (1, 2) | [1, 3, 4, 2] | 54 |
| (1, 3) | [1, 2, 3, 4] | 62 |
| (2, 3) | [1, 4, 2, 3] | 50 |

Shortest neighbour: move (0, 2), length 44 < 48.

**Step 3.** Tour [3, 4, 1, 2], length 44.

| Move (i, j) | Tour | Length |
|---|---|---|
| (0, 1) | [4, 3, 1, 2] | 56 |
| (0, 2) | [1, 4, 3, 2] | 48 |
| (0, 3) | [2, 1, 4, 3] | 44 |
| (1, 2) | [3, 1, 4, 2] | 44 |
| (1, 3) | [3, 2, 1, 4] | 52 |
| (2, 3) | [3, 4, 2, 1] | 56 |

No neighbour is shorter than 44: a local optimum, so the climb stops.
<!-- /generated -->

For example, the neighbour (1, 3) is the tour [1, 4, 3, 2]: *d*(0, 1) + *d*(1, 4) + *d*(4, 3) + *d*(3, 2) + *d*(2, 0) = 16 + 6 + 10 + 9 + 7 = 48. The neighbour (0, 3) has the same length as the start, 62, because it is the whole tour driven the other way. Going through all 24 orders confirms that 44 is the global optimum of this order.

**Acceptance probabilities:**

- Δ = 4, *T* = 10: e<sup>−0.4</sup> ≈ 0.6703;
- Δ = 4, *T* = 2: e<sup>−2</sup> ≈ 0.1353;
- Δ = 12, *T* = 10: e<sup>−1.2</sup> ≈ 0.3012;
- Δ = −6: the tour is shorter, so annealing always accepts it, with probability 1.

The same worsening by 4 is accepted 67% of the time at *T* = 10, and only 14% at *T* = 2.

## Part B

The reference solution follows the lesson's pseudocode. `best_neighbour` compares strictly (`<`), so of equal moves the first stays, and a neighbour of the same length is not an improvement. `simulated_annealing` draws a move with `sorted(rng.sample(range(n), 2))` and remembers the best tour it has seen.

Alternatives:

- [min_with_key.py](alternatives/min_with_key.py) picks the shortest neighbour with `min`. On ties `min` returns the first element, so the tie rule holds.
- [recursive_hill_climbing.py](alternatives/recursive_hill_climbing.py) writes the climb recursively: the local optimum from a tour is the local optimum from its best neighbour.
- [rejection_sampled_moves.py](alternatives/rejection_sampled_moves.py) draws *i* and *j* separately until they differ. The stream of random numbers is different, so with the same seed the results differ too, which the tests allow.
- [acceptance_for_every_move.py](alternatives/acceptance_for_every_move.py) draws a number for every move, also a shorter one. For Δ ≤ 0 the probability is 1, so such a move is still always accepted.

## Review questions

### 1. The move (0, *n* − 1)

The move (0, *n* − 1) reverses the whole tour. Distances are symmetric, so the tour driven the other way has the same length. `best_neighbour` accepts only a strictly shorter neighbour, so it never chooses this move. With a non-strict comparison there would always be an "equally good" move at a local optimum, so `best_neighbour` would never return `None`, and hill climbing would switch forever between a tour and its reversal.

A good answer includes:

- the observation that reversing the whole tour does not change its length (symmetric distances);
- the role of the strict comparison as the stopping condition;
- the consequence of a non-strict comparison: an endless loop.

### 2. Complete state and incremental formulation

In module 2 a state is part of a solution, for example the pair (the robot's cell, the parcels still on the floor), and an action is one robot step or picking up a parcel. A solution is a sequence of actions from the initial state to a goal. In local search a state is a whole solution, a whole tour, and an "action" is a move to a neighbour, for example a 2-opt move. Every state is already a valid solution, only a better or a worse one. There is no goal to reach, only an objective to minimise.

A good answer includes:

- what a state and an action are in both formulations;
- the observation that with complete states every state is a solution;
- the change of question: from "how to reach the goal" to "which state is best".

### 3. How to get below 210

Options:

- **Random restarts:** more climbs from random tours. In experiment 2, 3 climbs in 30 reached 200, so a few dozen restarts will almost surely get there. Cost: each climb on 40 cells takes tens of thousands of tour evaluations.
- **Sideways moves:** allow a move to a neighbour of the same length. It helps on plateaus, but needs a limit so as not to wander forever.
- **Annealing:** accept worse tours with probability e<sup>−Δ/*T*</sup>. Cost: the cooling schedule has to be chosen.
- **A better neighbourhood:** for example moves that carry a whole part of the tour to another place (3-opt). Cost: more neighbours to check at each step.

A good answer includes:

- at least two of these options;
- the cost of each, in time or in parameters to choose;
- the remark that none of them guarantees that 200 is the optimum.

### 4. Too high a temperature

At a very high temperature e<sup>−Δ/*T*</sup> is close to 1 even for large worsenings, so annealing accepts almost every move and behaves like a random walk. It explores a lot but does not exploit: it never goes down to the bottom of any valley. In experiment 4, with *k* = 200 the temperature is still about 1.3 at the end of the run, so a tour longer by 2 is accepted with probability about 0.2. The best tours of five seeds had lengths from 206 to 238, and with *k* = 20 from 200 to 204. Annealing needs a final phase in which the temperature is low enough for the algorithm to go almost only downhill.

A good answer includes:

- the behaviour at a high temperature: almost every move accepted;
- the missing downhill phase at the end of the run;
- the numbers from experiment 4 or your own computation of e<sup>−Δ/*T*</sup>.

### 5. What local methods cannot do

Annealing and min-conflicts prove nothing. They do not know whether the solution found is optimal, and if a problem has no solution they keep searching until the step limit runs out. Backtracking from lesson 3.5 goes through the space systematically, so if it ends without a solution, we know there is none. That is how lesson 3.5 showed that the map of Poland cannot be coloured with three colours.

A good answer includes:

- no proof of optimality and no proof that there is no solution;
- the completeness of backtracking as the source of such a proof;
- an example of a problem without a solution.

## Measurements from the notebook

The reference version, the 40-stop order (best tour known: 200), the same computer as for the earlier lessons:

| Measurement | Result |
|---|---|
| Held–Karp, 8 / 10 / 12 / 14 / 16 cells | 0.000 / 0.003 / 0.015 / 0.08 / 0.44 s |
| 30 climbs from random tours | lengths 200–218; 3 reached 200 |
| Restarts, 50,000 evaluations, swap | 282, 284, 310, 316, 342 |
| Restarts, 50,000 evaluations, 2-opt | 202, 208, 214, 218, 218 |
| Annealing, 20,000 steps, *k* = 1 / 20 / 200 | 200–204 / 200–204 / 206–238 |
| 8 queens, hill climbing without sideways moves / with 100 | 14.8% / 94.6% of 500 boards |
| Min-conflicts, 1000 queens | 712 steps, 0.12 s |

Every two extra cells make Held–Karp about five times slower. For 40 cells that is of the order of 10<sup>8</sup> seconds, that is years, and the dictionary `best` would have about 2 · 10<sup>13</sup> entries.
