**English** | [Polski](README.pl.md)

# Lesson 4.2 — Genetic algorithms

**Core** · Prerequisites: 4.1 Local search and simulated annealing (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- describe a genetic algorithm: population, encoding, fitness, selection, crossover, mutation and elitism;
- do order crossover (OX), tournament selection and roulette selection by hand;
- explain why ordinary crossover breaks tours and how order crossover fixes it;
- implement a genetic algorithm for the picking order of a warehouse order;
- compare it fairly with annealing from lesson 4.1 and explain the result.

## The problem

In lesson 4.1 local search remembered one tour and improved it in small steps. Hill climbing with random restarts is really many independent attempts that tell each other nothing. What if many tours searched at once and shared what they found?

Evolution suggests such an idea. Organisms that fit their environment better have offspring more often. Offspring inherit traits from both parents, and now and then a mutation appears. After many generations the population is better adapted, although nobody designed it. John Holland described this mechanism as a computational method in the 1970s and called it a **genetic algorithm** (GA).

The task is the same as in lesson 4.1: the shortest tour of the robot through all the cells of an order.

## Intuition

We have a population, say 60 tours. Short tours become parents more often. Two parents make a child that takes a part of one tour and the order of the remaining stops from the other. If one parent serves the left part of the warehouse well and the other the right part, the child has a chance to get both good parts at once. Sometimes the child also gets a small random change, a mutation, so that the population does not get stuck in what it already knows. The children make the next generation, and the best tour passes into it unchanged.

Local search goes from one solution to a neighbouring one. A genetic algorithm combines solutions that may be far apart.

## Formal model and pseudocode

### Population, encoding and fitness

An **individual** is one solution. Its representation, on which the operators work, is the **genotype**, and the solution it describes is the **phenotype**. Here the genotype is a list of stop numbers, for example [3, 1, 4, 2], and the phenotype is the robot's drive: dock, cell 3, cell 1, cell 4, cell 2, dock. Such a genotype is a **permutation**: every stop appears exactly once. The choice of encoding decides which operators make sense. This holds throughout the course: the representation decides what an algorithm can do with it.

The **fitness function** says how good an individual is. Genetic algorithms traditionally maximise it, and we minimise the tour length *L*. Where we need a positive number that grows with quality, we take the fitness 1/*L*. Where a comparison is enough, we simply compare lengths: the shorter tour is better.

### Selection

Selection chooses the parents. Better individuals should be chosen more often, but not exclusively, because then the population would quickly become uniform.

- **Roulette** (fitness-proportionate selection): individual *k* is chosen with probability equal to its fitness divided by the sum of all fitnesses. For tours of lengths 20 and 40 the fitnesses are 1/20 and 1/40, so the first tour is chosen twice as often as the second.
- **Tournament** (tournament selection): draw *k* individuals and choose the best of them. It needs neither a positive fitness nor a sum, and its strength is easy to tune with *k*. In this lesson you get the drawn contestants as a list of indices. The one with the shortest tour wins, and on a tie the one listed earlier.
- **Rank:** the probability depends on the place in the ranking, not on the value of the fitness. We mention it only for completeness.

### Crossover

**Crossover** makes a child from two parents. In the AIMA example an individual in the 8-queens problem is a string of 8 digits: the digit at position *c* is the row of the queen in column *c*. **One-point crossover** chooses a cut point and glues the start of the first parent to the end of the second. From the parents 32752411 and 24748552 with a cut after the third digit we get 32748552. Every string of digits is a valid placement of queens, so this works.

For tours it does not work. From the parents [1, 2, 3, 4] and [4, 3, 2, 1] with a cut after the second position we get [1, 2, 2, 1]: stops 1 and 2 appear twice, and 3 and 4 not at all. Such a child is not a tour. Experiment 1 in the notebook shows that with 12 stops this happens to nearly every child.

**Order crossover** (OX) keeps the permutation. For parents *p*<sub>1</sub>, *p*<sub>2</sub> and cut points *i* ≤ *j*:

1. The child gets the part *p*<sub>1</sub>[*i*…*j*] at the same positions.
2. Take the genes of *p*<sub>2</sub> starting at position *j* + 1, wrapping around to the start of the list, and skip those already in the child.
3. Put them in order into the free positions, also from *j* + 1 with wrap-around.

The child thus inherits a part of one parent's tour and the order of the remaining stops from the other. Crossover does not change the parents: both stay in the population and may be chosen again.

### Mutation

**Mutation** brings in a small random change that comes from neither parent. Here, with probability `mutation_rate`, the child gets the reversal of a random segment, the 2-opt move of lesson 4.1. `task.py` has a ready function `reverse_segment`. Mutation changes only the new child, never tours already in the population.

### Elitism

**Elitism** copies the best individual into the next generation unchanged. Without it the best tour can be lost, because selection is random and children are sometimes worse than their parents. With elitism the best length in the population never grows.

### Pseudocode

```text
function GENETIC-ALGORITHM(problem, size, generations, rng, mutation_rate, k)
    population ← size random tours
    history ← [the best length in population]
    repeat generations times
        children ← [the best tour of population]                 ▷ elitism
        while |children| < size do
            a ← TOURNAMENT(population, k contestants drawn with rng)
            b ← TOURNAMENT(population, k contestants drawn with rng)
            child ← OX(a, b, i, j) for random cut points i < j
            with probability mutation_rate: reverse a random segment of child
            append child to children
        population ← children
        append the best length in population to history
    return the best tour of population, history
```

The algorithm returns the best tour of the last population and the history: the list of the best lengths in every generation, from the initial population to the last one.

### Diversity and premature convergence

Crossover can combine good parts only when the parents differ. When selection is strong and mutation rare, within a few dozen generations the population fills with copies of a few tours. This is **premature convergence**: crossing two equal tours gives the same tour, so only mutation is still at work. In experiment 3, with mutation 0.05, of 60 different tours 9 are left after 50 generations.

This is again the trade-off between exploration and exploitation. Strong selection and elitism exploit what is already good, and mutation and the diversity of the population explore. Here the size of the tournament and the mutation rate play the role of the temperature in annealing.

### Limitations

- **No guarantee.** Like local search, a genetic algorithm does not know whether it has found the optimum.
- **Many parameters.** Population size, number of generations, mutation rate, tournament size: each affects the result, and good values depend on the problem.
- **Operators depend on the encoding.** Permutations need special operators such as OX. Bad operators make invalid solutions or destroy what the parents had that was good.
- **On tours a GA alone is weak.** Crossover and random mutation rarely hit an improvement, and every child costs one tour evaluation. In experiment 4, on the order with 40 cells and with the same budget of 20,000 evaluations, annealing finds tours of length 200–204, and the genetic algorithm 342–398. In practice a GA is combined with local search: a **memetic algorithm**, which you try in the last cell of the notebook.

## Trace it by hand

### Worked example

Order crossover for parents with 8 stops and cut points *i* = 3, *j* = 5. In bold is the part of the first parent that the child keeps:

<!-- generated:ga-table example=ox_worked lang=en -->
| | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Parent 1 | 1 | 2 | 3 | **4** | **5** | **6** | 7 | 8 |
| Parent 2 | 8 | 6 | 4 | 2 | 7 | 5 | 3 | 1 |
| Child | 8 | 2 | 7 | **4** | **5** | **6** | 3 | 1 |

1. The child keeps parent 1's segment at positions 3…5: [4, 5, 6].
2. Parent 2's genes from position 6 on, wrapping around: [3, 1, 8, 6, 4, 2, 7, 5].
3. Without the genes of the segment: [3, 1, 8, 2, 7].
4. They fill positions 6, 7, 0, 1, 2 in this order.
<!-- /generated -->

Check: the child has every stop exactly once. The stops outside the part (3, 1, 8, 2, 7) appear in it in the same order as in the second parent, counting from position 6.

### Your turn

**Crossover.** Do order crossover for the parents:

<!-- generated:ga-table example=ox_exercise lang=en show=inputs -->
| | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Parent 1 | 3 | 7 | 1 | 8 | 2 | 6 | 4 | 5 |
| Parent 2 | 6 | 1 | 5 | 2 | 8 | 4 | 7 | 3 |

Cut points: i = 2, j = 4.
<!-- /generated -->

Write the two children in `CROSSOVER_CHILDREN`: OX(parent 1, parent 2) and OX(parent 2, parent 1), both with the same cut points.

**Tournaments.** A population has six tours with the lengths:

<!-- generated:ga-table example=tournament_exercise lang=en show=inputs -->
| Individual | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Tour length | 58 | 44 | 61 | 44 | 70 | 52 |

Tournaments: [0, 2, 5], [4, 3, 1], [2, 4].
<!-- /generated -->

Each tournament is a list of the indices of the drawn contestants. Write the index of the winner of each tournament in `TOURNAMENT_WINNERS`.

**Roulette.** A population has four tours with the lengths:

<!-- generated:ga-table example=roulette_exercise lang=en show=inputs -->
| Individual | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Tour length | 20 | 25 | 40 | 50 |
<!-- /generated -->

The fitness of a tour is 1/*L*. Write in `ROULETTE` the probability that roulette selection picks each of them, rounded to four decimals.

## Properties

| | Genetic algorithm |
|---|---|
| A generation | as many tour evaluations as individuals in the population |
| Memory | the whole population |
| Stops | after the given number of generations |
| Optimality | no |
| Randomness | yes; the result depends on the seed |
| Best length over the generations | with elitism it never grows |

In the reference version a population of 60 tours for 150 generations on the 12-stop order takes about 0.04 s.

## Common mistakes

1. **One-point crossover on tours.** Gluing the start of one parent to the end of the other gives a list in which some stops repeat and others are missing. That is not a tour, and `problem.tour_length` raises an error.
2. **Filling from the start.** The free positions of the child are filled from position 0 with the second parent's genes from its start. The result is a valid permutation, but a different operator than OX.
3. **A parent changed in place.** The child is built in the first parent's list. The parent in the population turns into the child, although its length was measured earlier.
4. **Fitness turned upside down.** The tournament picks the longest tour. The worst tours become parents, and elitism only protects the best tour the population already has.
5. **The tie rule turned around.** A `<=` comparison makes the later of two equally long tours in the list of contestants win.
6. **Forgetting the elite.** The best tour does not pass into the next generation. The best length can then grow from one generation to the next.
7. **Mutating a parent instead of the child.** The reversal changes the tour chosen in the tournament, a tour that is still in the population, often the elite. The recorded lengths no longer match the tours.
8. **Randomness from the random module.** Cut points, contestants or the mutation are drawn with functions of the `random` module instead of the methods of `rng`. A run with the same seed then gives something different every time.

The lesson's tests catch each of these mistakes.

## Task

### Part A: crossover and selection by hand

Fill in the constants `CROSSOVER_CHILDREN`, `TOURNAMENT_WINNERS` and `ROULETTE` in `task.py` as described in "Your turn". The test accepts probabilities within 0.005.

### Part B: implementation

Implement three functions in `task.py`:

- `order_crossover(p1, p2, i, j)`: a child by OX; the parents do not change;
- `tournament(population, lengths, contestants)`: the shortest of the contestants' tours, and on a tie the tour of the one that comes first in `contestants`;
- `genetic_algorithm(problem, population_size, generations, rng, mutation_rate, tournament_size)`: the algorithm as in the pseudocode, returning the pair (best tour of the last population, history).

Make the initial population with `problem.random_tour(rng)`, and measure tours only with `problem.tour_length(tour)`. After making a new population, measure every tour in it, the elite too: one generation costs as many tour evaluations as there are individuals, as in the table of properties. Make every random choice with `rng`, for each child in this order:

1. `rng.sample(range(population_size), tournament_size)`: the contestants of the first tournament, then the same for the second;
2. `sorted(rng.sample(range(n), 2))`, where *n* = `problem.n`: the cut points, two different ones, so *i* < *j*;
3. `rng.random()`: the decision on mutation;
4. if the mutation happens, a second `sorted(rng.sample(range(n), 2))`: the segment, which the ready function `reverse_segment` reverses.

The tests do not check the order of the draws, but with this order the numbers in the notebook agree with the numbers in this lesson.

The tests check crossover and the tournament exactly. They check the whole algorithm with fixed seeds: the best length must not grow from one generation to the next, and on the 12-stop order (population 60, 150 generations, mutation 0.5) the tour must be no longer than 130, 5% above the optimum of 124, in at least 8 of 10 seeds.

`task.py` does not import `introai.optimize.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/04_nature_inspired/02_genetic_algorithms
```

Start with `order_crossover` and `tournament`. The tests of the whole algorithm make sense only once both pass.

### Acceptance criteria

- All the lesson's tests pass.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **Quality on large orders.** The tests check the 12-stop order. On 40 cells a genetic algorithm without local search does badly, even when written without a mistake.
- **Speed.** Slow code passes if it fits within the step limit.
- **The choice of parameters.** The tests give the parameters. The experiments show how to choose them.
- **Understanding.** Passing tests do not prove that you can explain why the algorithm loses to annealing.
- **Getting around the import ban.** The test detects a plain import of `introai.optimize.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. What share of one-point crossover children is not a tour?
2. How do population size and mutation rate affect the result with a fixed budget?
3. How does the diversity of the population change with rare and with frequent mutation?
4. How does the genetic algorithm compare with annealing with the same budget?
5. Your turn: what does combining a genetic algorithm with local search give?

## Review questions

1. Why does one-point crossover work for 8 queens encoded as a string of digits, but not for tours? What would happen with the queens if they were encoded as a permutation?
2. What is elitism for? What would the history of the best lengths show without it?
3. Tournament selection with a large *k* and a low mutation rate quickly give good tours, but often not the best ones. Why?
4. With the same budget of 20,000 evaluations, annealing found much shorter tours than the genetic algorithm. Explain why. Does it follow that the genetic algorithm is the worse method?
5. The memetic algorithm in the notebook found a tour of length 200 in all five seeds. Is that proof that it is better than annealing? What is missing for a fair comparison?

## If you get stuck

<details>
<summary>Hint 1: order crossover</summary>

Start with the list `[None] * n` and write the part `p1[i : j + 1]` into positions *i*…*j*. Then build the list of genes `p2[j + 1 :] + p2[: j + 1]` without those already in the child. What is left is to write them in turn into positions `(j + 1 + k) % n` for *k* = 0, 1, …

</details>

<details>
<summary>Hint 2: the history</summary>

After making the population, measure all its tours and append the smallest length to the history. Do the same after every generation. With *G* generations the history has *G* + 1 values. Choose the elite as the tour with the smallest length, on a tie the first: `lengths.index(min(lengths))`.

</details>

<details>
<summary>Hint 3: the best length grows or does not match the tour</summary>

Check that the elite goes into the new population before the other children and that nothing changes it afterwards. `reverse_segment` returns a new list: assign the result to the child rather than change a parent. If results differ between runs with the same seed, you use the `random` module somewhere instead of `rng`.

</details>

## Key takeaways

- A genetic algorithm keeps a population of solutions: selection chooses the parents, crossover combines their traits, mutation adds new ones, and elitism protects the best.
- The encoding decides the operators. For tours as permutations you need a crossover that keeps the permutation, such as OX.
- The diversity of the population is a resource. Too strong selection and too rare mutation lead to premature convergence.
- "Inspired by nature" does not mean "better". On tours a genetic algorithm alone loses to annealing with the same budget, and it works well only combined with local search.
- Random methods are compared on the same problem, with the same budget and over many seeds.

## What next

- After your own attempt, compare with the solution and answers in [solutions/04_nature_inspired/02_genetic_algorithms/](../../../solutions/04_nature_inspired/02_genetic_algorithms/).
- Lesson 4.3 also develops a population, but differently: ants build tours step by step and leave a pheromone trail. At the end you compare all the methods of the module.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, section 4.1.4 (evolutionary algorithms).
- J. H. Holland, *Adaptation in Natural and Artificial Systems*, University of Michigan Press, 1975.
- D. E. Goldberg, *Genetic Algorithms in Search, Optimization, and Machine Learning*, Addison-Wesley, 1989.
- L. Davis, *Applying adaptive algorithms to epistatic domains*, in: *Proceedings of the 9th International Joint Conference on Artificial Intelligence*, 1985, pp. 162–164.
- P. Moscato, *On evolution, search, optimization, genetic algorithms and martial arts: towards memetic algorithms*, Caltech Concurrent Computation Program, C3P Report 826, 1989.
