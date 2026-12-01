**English** | [Polski](answers.pl.md)

# Lesson 4.2 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/04_nature_inspired/02_genetic_algorithms/README.md).

## Part A

The answer:

```python
CROSSOVER_CHILDREN = [[6, 5, 1, 8, 2, 4, 7, 3], [7, 1, 5, 2, 8, 6, 4, 3]]
TOURNAMENT_WINNERS = [5, 3, 2]
ROULETTE = [0.3704, 0.2963, 0.1852, 0.1481]
```

**The first child, OX(parent 1, parent 2):**

<!-- generated:ga-table example=ox_exercise lang=en -->
| | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Parent 1 | 3 | 7 | **1** | **8** | **2** | 6 | 4 | 5 |
| Parent 2 | 6 | 1 | 5 | 2 | 8 | 4 | 7 | 3 |
| Child | 6 | 5 | **1** | **8** | **2** | 4 | 7 | 3 |

1. The child keeps parent 1's segment at positions 2…4: [1, 8, 2].
2. Parent 2's genes from position 5 on, wrapping around: [4, 7, 3, 6, 1, 5, 2, 8].
3. Without the genes of the segment: [4, 7, 3, 6, 5].
4. They fill positions 5, 6, 7, 0, 1 in this order.
<!-- /generated -->

**The second child, OX(parent 2, parent 1).** The child keeps parent 2's segment at positions 2…4: [5, 2, 8]. Parent 1's genes from position 5 on, wrapping around: [6, 4, 5, 3, 7, 1, 8, 2]. Without the genes of the segment: [6, 4, 3, 7, 1]. They fill positions 5, 6, 7, 0, 1 in this order, so the child is [7, 1, 5, 2, 8, 6, 4, 3].

**Tournaments:**

<!-- generated:ga-table example=tournament_exercise lang=en -->
| Individual | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Tour length | 58 | 44 | 61 | 44 | 70 | 52 |

Tournaments: [0, 2, 5], [4, 3, 1], [2, 4].

Winners: 5, 3, 2.
<!-- /generated -->

In the second tournament individuals 3 and 1 have the same length, 44. Individual 3 wins, because it comes first in the list of contestants. The answer is indices, not lengths.

**Roulette:**

<!-- generated:ga-table example=roulette_exercise lang=en -->
| Individual | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Tour length | 20 | 25 | 40 | 50 |
| 1/L | 0.0500 | 0.0400 | 0.0250 | 0.0200 |
| Probability | 0.3704 | 0.2963 | 0.1852 | 0.1481 |

Sum of 1/L: 0.1350.
<!-- /generated -->

The tour of length 20 is chosen two and a half times as often as the tour of length 50, because 50/20 = 2.5.

## Part B

The reference solution follows the lesson's pseudocode. The elite is chosen by `lengths.index(min(lengths))`, the first of the shortest tours. Mutation changes only the new child, through `reverse_segment`, which returns a new list.

Alternatives:

- [sorted_population.py](alternatives/sorted_population.py) sorts the population by length in every generation. The elite is then the first tour, and tournaments compare indices into the sorted population.
- [contestants_with_replacement.py](alternatives/contestants_with_replacement.py) draws contestants with replacement, through `rng.choices`. A tour can then enter a tournament twice, so selection is a little weaker, but the algorithm works.
- [two_elites.py](alternatives/two_elites.py) passes the two best tours into the next generation instead of one.
- [crossover_by_positions.py](alternatives/crossover_by_positions.py) writes OX as a loop over the free positions instead of list slices.

## Review questions

### 1. Queens and tours

In the AIMA encoding every string of 8 digits is a valid placement: there is one queen in each column, and repeated digits only mean queens in the same row, which attack each other. The fitness punishes that, but the placement exists. A tour has a constraint a digit string does not have: every stop must appear exactly once. One-point crossover does not respect it, so in experiment 1 as many as 985 children of 1000 were not tours. If the queens were encoded as a permutation (one queen in every row and every column), attacks within rows would disappear, but one-point crossover would again break the permutation, and OX or another permutation operator would be needed.

A good answer includes:

- the observation that every digit string is a valid placement of queens;
- the permutation constraint of tours and the effect of one-point crossover;
- the conclusion that encoding and operators have to be chosen together.

### 2. What elitism is for

Selection is random, and a child is sometimes worse than its parents, so without elitism the best tour may not pass into the next generation. The history of the best lengths then stops being non-increasing: some generations are worse than the ones before. The version without elitism (population 60, 150 generations, mutation 0.5) did not find the optimum 124 in any of 10 seeds, and a tour no longer than 130 in only one; the worst ended with length 182. The version with elitism: the optimum in 9 seeds, and a tour no longer than 130 in all 10.

A good answer includes:

- the cause: random selection and children worse than their parents;
- the effect on the history: the best length can grow;
- the remark that elitism costs one place in the population and reduces diversity a little.

### 3. Strong selection and rare mutation

A large *k* makes the best tours become parents almost always, and rare mutation changes almost nothing. The population quickly fills with copies of a few tours: it loses diversity. Crossing two equal tours gives the same tour, so the search stops before it finds the best one: premature convergence. In experiment 3, with mutation 0.05, 9 different tours of 60 were left after 50 generations. In experiment 2 a population of 20 with mutation 0.05 did not find the optimum in any seed.

A good answer includes:

- the loss of diversity as the mechanism;
- the name of the phenomenon: premature convergence;
- data from experiment 2 or 3.

### 4. Why the genetic algorithm lost to annealing

Annealing spends every evaluation on one small move from the current, usually good, tour, so towards the end of the run almost every step goes downhill or along a plateau. A child from OX and random mutation is usually far from both parents and most often worse than them. The genetic algorithm spends most of its 20,000 evaluations on tours that add nothing, and it has no mechanism to refine a good tour in detail. On 40 cells it ended with tours of 342–398, and annealing with 200–204.

It does not follow that the genetic algorithm is worse in general. The result is about this problem, this encoding and these operators. Crossover helps where good solutions are made of independent good parts. That is the case, for example, in schedules with constraints, which come back in lesson 4.5. On tours a genetic algorithm works well only with local search. That no method wins on all problems is what the no free lunch theorem of lesson 4.7 says.

A good answer includes:

- what each method spends its tour evaluations on;
- the missing local refinement in the GA;
- a conclusion limited to this problem and these operators;
- an example of where crossover may help, or a mention of the memetic algorithm.

### 5. Is the memetic algorithm better than annealing?

No, this is not proof yet. One run of the memetic algorithm measured 164,230 tours, more than eight times as many as annealing in experiment 4 (20,000). A fair comparison needs the same budget: annealing with a budget of 220,000 evaluations finds a tour of length 200 in every seed, as experiment 3 of lesson 4.3 shows. Also, five seeds is few, and both methods reached the same best known length, so we cannot see which is better. We would need a harder order, more seeds and the same budget, counted in evaluations or in time.

A good answer includes:

- the difference in budgets (164,230 against 20,000 evaluations);
- the conditions of a fair comparison: the same budget, many seeds, a problem on which the methods differ;
- the remark that the budget can be counted in evaluations or in time, and the result may depend on it.

## Measurements from the notebook

The reference version, the same computer as for the earlier lessons:

| Measurement | Result |
|---|---|
| One-point crossover, 1000 pairs with 12 stops | 985 children are not tours; 2.2 stops missing on average |
| Order crossover, the same pairs | 0 children that are not tours |
| Seeds of 10 reaching 124, 9000 evaluations: population 20 / 60 / 150, mutation 0.05 | 0 / 5 / 8 |
| the same, mutation 0.2 | 4 / 7 / 7 |
| the same, mutation 0.5 | 6 / 9 / 1 |
| Different tours in a population of 60, generations 0 / 10 / 25 / 50 / 100, mutation 0.05 | 60 / 48 / 26 / 9 / 15 |
| the same, mutation 0.5 | 60 / 60 / 58 / 57 / 60 |
| 40 cells, 20,000 evaluations: GA (population 100) | 342, 344, 354, 364, 398 |
| 40 cells, 20,000 evaluations: annealing | 200, 200, 200, 200, 204 |
| Memetic algorithm, population 20, 10 generations | 200 in all 5 seeds; 164,230 evaluations per run |
