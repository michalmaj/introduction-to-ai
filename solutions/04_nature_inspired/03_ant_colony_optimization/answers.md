**English** | [Polski](answers.pl.md)

# Lesson 4.3 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/04_nature_inspired/03_ant_colony_optimization/README.md).

## Part A

The answer:

```python
TRANSITION_PROBABILITIES = {1: 0.1451, 2: 0.3790, 3: 0.1857, 4: 0.2902}
PHEROMONE_AFTER = {
    (0, 1): 0.5,
    (0, 2): 0.3,
    (0, 3): 1.05,
    (1, 2): 0.8,
    (1, 3): 0.55,
    (2, 3): 0.25,
}
```

**The ant's step from the dock:**

<!-- generated:aco-table example=transition_exercise lang=en -->
The ant is at the dock (0). Not visited yet: 1, 2, 3, 4. α = 1, β = 2.

| Stop j | τ | d | η = 1/d | τ^α · η^β | p(j) |
|---|---|---|---|---|---|
| 1 | 2 | 16 | 1/16 | 0.0078 | 0.1451 |
| 2 | 1 | 7 | 1/7 | 0.0204 | 0.3790 |
| 3 | 1 | 10 | 1/10 | 0.0100 | 0.1857 |
| 4 | 4 | 16 | 1/16 | 0.0156 | 0.2902 |

Sum of the weights: 0.0538. Each probability is a weight divided by this sum.
<!-- /generated -->

Stops 1 and 4 are equally far (16), and the edge to 4 carries twice as much pheromone, so 4 is twice as likely as 1. The most likely is stop 2: it has less pheromone than 1 and 4, but it is the nearest (7).

**The pheromone update:**

<!-- generated:aco-table example=pheromone_exercise lang=en -->
ρ = 0.5, q = 1. Ants: [2, 1, 3] with L = 20.

| Edge | τ before | after evaporation | added | τ after |
|---|---|---|---|---|
| (0, 1) | 1 | 0.5 | — | 0.5 |
| (0, 2) | 0.5 | 0.25 | 0.05 | 0.3 |
| (0, 3) | 2 | 1 | 0.05 | 1.05 |
| (1, 2) | 1.5 | 0.75 | 0.05 | 0.8 |
| (1, 3) | 1 | 0.5 | 0.05 | 0.55 |
| (2, 3) | 0.5 | 0.25 | — | 0.25 |
<!-- /generated -->

The ant drove dock → 2 → 1 → 3 → dock, so the deposit 1/20 = 0.05 goes to the edges (0, 2), (1, 2), (1, 3) and (0, 3). The edges (0, 1) and (2, 3) only lose half of their pheromone.

## Part B

The reference solution follows the lesson's pseudocode. `construct_tour` draws the next stop with `rng.choices`, with the probabilities as weights. `update_pheromone` changes the table in place: first evaporation of every entry, then the deposits in both directions. `ant_colony` remembers the best tour of all iterations.

Alternatives:

- [cumulative_roulette.py](alternatives/cumulative_roulette.py) draws the next stop with a roulette written by hand: `rng.random()` compared with the running sums of the probabilities.
- [rows_rebuilt_in_place.py](alternatives/rows_rebuilt_in_place.py) evaporates the pheromone by putting a new list into every row with `row[:] = ...`. The rows stay the same objects, so the table is still changed in place.
- [best_by_min.py](alternatives/best_by_min.py) finds the best tour of an iteration with `min` and only then compares it with the best so far.

## Review questions

### 1. Twice as much pheromone

The distances are equal, so the factors η<sup>β</sup> cancel and the ratio τ<sup>α</sup> is left. With α = 1 the first stop is twice as likely (2<sup>1</sup>), and with α = 2 four times (2<sup>2</sup>). A larger α makes differences in pheromone act more strongly, so the colony follows what it has already found more quickly.

A good answer includes:

- the cancelling of the visibility factor;
- the results 2 and 4;
- the conclusion about the role of α: how strongly pheromone guides the ants.

### 2. Why evaporation

Without evaporation pheromone only accumulates. The trails of the first, random and often poor tours stay forever, and the differences between edges grow without end. Evaporation makes mainly what the ants found recently count, so the colony can abandon worse roads. Too fast evaporation has the opposite effect: edges nobody has used recently quickly lose almost all their pheromone, and a few recent tours start to dominate. In experiment 2, with ρ = 0.8 all ants built the same tour as early as iteration 16. That is stagnation.

A good answer includes:

- the effect of no evaporation: an eternal memory of the first tours;
- the effect of too fast evaporation: stagnation;
- data from experiment 2 or your own explanation of how ρ changes the ratios of pheromone.

### 3. A colony with α = 0 and the "nearest stop" heuristic

The "nearest stop" heuristic is deterministic: from a given start it always builds the same tour. A colony with α = 0 also prefers near stops, but chooses at random, so every ant builds a different tour and sometimes does better than the heuristic. Without pheromone, however, the ants do not learn from each other: every iteration is a new, independent draw. In experiment 1, with α = 0 the colony found the shortest tour in 4 seeds of 10 with β = 3 and in 8 with β = 5. With α = 1 and β = 3 it found it in 10.

A good answer includes:

- the determinism of the heuristic against the randomness of the ants;
- no learning without pheromone;
- data from experiment 1.

### 4. Which budget is fairer

Neither is fairer by itself. The number of evaluations makes sense when evaluating a solution is expensive, for example when it needs a simulation of a whole working day of the warehouse or a trial with a real robot. Then what counts is how many solutions a method has to look at, and ACO does very well. Time makes sense when evaluation is cheap and the limit is how long we may compute. In a warehouse the tour for an order has to be computed within a second or two, and the length of a tour is only a sum of distances from a table, so time matters more, and here annealing wins. Remember also that time depends on the implementation: in a faster language the proportions may differ.

A good answer includes:

- when to count evaluations and when time;
- an example from the warehouse;
- the remark that a comparison by time depends on the implementation.

### 5. How to break stagnation

Options:

- **Bounds on the pheromone** as in the MAX–MIN Ant System: no edge gets too much or too little pheromone, so the ants still sometimes try other roads.
- **Slower evaporation** (smaller ρ) or a smaller α, so that pheromone guides the ants less strongly.
- **Resetting the pheromone** when almost all ants build the same tour.
- **Local search:** improving the ants' tours with 2-opt moves before depositing pheromone. That is what the memetic algorithm does with the genetic algorithm in lesson 4.2. Effective ACO variants for tours do exactly this.

A good answer includes:

- recognising stagnation as the cause;
- at least two of these options;
- the cost of each: more parameters or more computation per iteration.

## Measurements from the notebook

The reference version, the same computer as for the earlier lessons:

| Measurement | Result |
|---|---|
| Seeds of 10 reaching 124, α = 0, β = 0 / 1 / 3 / 5 | 0 / 0 / 4 / 8 |
| the same, α = 1 | 0 / 9 / 10 / 10 |
| the same, α = 2 | 0 / 7 / 8 / 5 |
| Ants with the most common tour, iterations 1 / 10 / 25 / 50 / 100, ρ = 0.05 | 5% / 5% / 10% / 10% / 50% |
| the same, ρ = 0.2 | 5% / 5% / 15% / 80% / 100% |
| the same, ρ = 0.8 | 5% / 35% / 100% / 100% / 100% |
| 40 cells, 5000 evaluations: climbing / annealing / GA / ACO | 464–612 / 200–212 / 344–430 / 202 |
| 40 cells, about 0.7 s: climbing / annealing / GA / ACO | 200–206 / 200 / 272–296 / 202 |
