**English** | [Polski](answers.pl.md)

# Lesson 4.7 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/04_nature_inspired/07_metaphor_zoo/README.md).

## Part A

### Exercise 1: no free lunch

Answer:

```python
BEST_LEFT = [0, 0, 0, 0, 0, 0, 1, 1]
BEST_JUMP = [0, 0, 0, 0, 0, 1, 0, 1]
MEANS_ALL = [0.25, 0.25]
MEANS_DECREASING = [0.5, 0.25]
```

<!-- generated:nfl-table example=nfl_exercise lang=en -->
Points 1, 2, 3 with values 0 or 1 (lower is better), two evaluations.

| f(1) f(2) f(3) | Non-increasing? | "1, then 2" | "1, then 3" |
|---|---|---|---|
| 0 0 0 | yes | 0 | 0 |
| 0 0 1 | no | 0 | 0 |
| 0 1 0 | no | 0 | 0 |
| 0 1 1 | no | 0 | 0 |
| 1 0 0 | yes | 0 | 0 |
| 1 0 1 | no | 0 | 1 |
| 1 1 0 | yes | 1 | 0 |
| 1 1 1 | yes | 1 | 1 |

- Mean of the best value over all 8 functions: "1, then 2" 2/8 = 0.25; "1, then 3" 2/8 = 0.25.
- Mean over the 4 non-increasing functions: "1, then 2" 2/4 = 0.5; "1, then 3" 1/4 = 0.25.
<!-- /generated -->

Both tables have two ones, but on different functions: "1, then 2" loses on 110 and 111, and "1, then 3" on 101 and 111. Every algorithm that evaluates two different points gets the result 1 on exactly those 2 functions of 8 that have ones at both of its points. Hence the same mean 1/4 for each of them, including the algorithm "3, then 2" of the worked example. On the non-increasing functions the ones stand on the left, so "1, then 2" looks where things are worst, while "1, then 3" reaches the right end.

### Exercise 2: FHO in PSO's notation

FHO and its article were made up for this lesson; there is no such method and no such publication.

```python
FHO_AS_PSO = {
    "location": "x",
    "momentum": "v",
    "favourite_spot": "p",
    "beacon": "g",
    "fatigue": "w",
    "first_mood": "r1",
    "second_mood": "r2",
}
TWO_KAPPA = 1.49618
```

After the substitution FHO's momentum rule is exactly PSO's velocity rule with the Clerc–Kennedy values: *v* ← 0.7298 · *v* + 1.49618 · *r*<sub>1</sub> · (*p* − *x*) + 1.49618 · *r*<sub>2</sub> · (*g* − *x*), because 2κ = 2 · 0.74809 = 1.49618. "A forklift stops at the wall" is clipping the position to the bounds. The only new component is recharging: every 20 iterations the worst particle starts again at a random place. That is the well-known idea of restarting part of the population, not a new method.

## Part B

This lesson has no Part B. The alternative [means_as_fractions.py](alternatives/means_as_fractions.py) writes the means as fractions, `Fraction(2, 8)` and so on; the test accepts that too.

## Review questions

### 1. No free lunch, the swarm and random search

The theorem averages over all functions, and most of them look like noise: the value at one point tells nothing about the values at neighbouring ones. On such functions no method can beat random sampling. Rastrigin's function has structure: it is a sum of independent terms for each coordinate, with a clear downward trend towards the centre. The swarm uses that structure, because it pulls particles towards the good places it has already found, while random search does not use it. The swarm's advantage on Rastrigin's function must be paid for with worse results on functions that we do not care about in practice.

A good answer includes:

- that the theorem is about the average over all functions;
- the structure of Rastrigin's function (or of other real problems);
- that an advantage on one class means a loss on another.

### 2. Smooth functions: spreading out against local search

On a smooth function a neighbour of an evaluated point has a value that differs by at most 1, so it tells little that is new. Local search evaluates exactly the neighbours, so it spends its budget on points whose value it almost knows. The spread-out order checks distant parts of the domain, where the value can be quite different, including lower. After 4 evaluations the means are 0.716 for the spread-out order, 0.770 for local search and 0.861 for left to right, which also stays in one neighbourhood. Local search pays off when a good place has to be refined, not when it has yet to be found with a very small budget.

A good answer includes:

- that a neighbour on a smooth function is predictable;
- that spread-out points carry more new information;
- the numbers of the experiment or the remark about the small budget.

### 3. Winning 7 runs out of 7

Questions worth asking:

- How many runs and seeds were there, and did both methods get the same seeds?
- Did both methods have the same budget of cost evaluations?
- What is the whole distribution of results: the median, the spread, the worst result? Is the difference larger than the differences between seeds?
- How many settings of the new method were tried before the one described was chosen, and was the old method tuned as carefully?
- On how many problems was it tested? Are they the same problems it was tuned on?
- Which component gives the advantage: what happens when it is removed?

Seven wins out of seven for two methods of equal quality happen with probability 1/128, but when someone tries several settings and reports the best one, such a result is no longer surprising.

A good answer includes at least four of these questions, including the ones about the budget and about the number of settings tried.

### 4. What recharging adds

Recharging is a restart of the worst particle: every 20 iterations one particle gets a random position and zero velocity and forgets its best position. Only a comparison of FHO with and without recharging (that is, with PSO) can settle it:

- at the same budget of evaluations;
- over dozens of seeds;
- on several problems;
- with several recharge periods, all of them reported;
- comparing distributions, not just the best results.

In the notebook, on Rastrigin's function in 10 dimensions, FHO won in 10 seeds of 20 and PSO in the other 10. FHO's median was 8.97 and PSO's 8.03; FHO's worst result 28.86 and PSO's 15.94. On the stations problem both methods gave the same layouts in all 20 seeds. After these measurements the only honest statement is that recharging improved nothing.

A good answer includes:

- what recharging does in standard terms;
- a comparison with the version without the addition at the same budget, over many seeds and problems;
- the result of the notebook or a prediction that it can check.

### 5. Ants and boids against FHO

In ACO the metaphor led to a mechanism that can be described without it: probabilities of choosing edges, learned from the quality of tours and forgotten through evaporation. That mechanism is new compared with earlier methods, and in lesson 4.3 we compared it with other methods at the same budget and over many seeds. In boids the metaphor is not a wrapper around a method but the object of study: the model describes collective motion, and we check it against the behaviour of flocks, not by an optimization result. In FHO the metaphor replaces the description: rewritten in symbols, what is left is PSO with a restart, and the evidence of its advantage is a few chosen numbers.

A good answer includes:

- that in ACO the mechanism can be described without the metaphor and is new;
- that boids are a model of a phenomenon, not an optimization method;
- that in FHO the metaphor hides a known method.

## Measurements from the notebook

FHO and the article are made up, but all the numbers were measured on the course's code. The reference version (the course's PSO), 30 particles for 200 iterations, on the same computer as the earlier lessons:

| Measurement | Result |
|---|---|
| All 16,384 functions: mean best value after 1 / 2 / 3 / 4 evaluations, each of the three algorithms | 3/2 / 7/8 / 9/16 / 49/128 |
| 1,220 smooth functions, after 3 evaluations: left to right / spread out / local | 1.000 / 0.934 / 0.941 |
| 1,220 smooth functions, after 4 evaluations: left to right / spread out / local | 0.861 / 0.716 / 0.770 |
| 5,103 functions with a single zero: after 1 / 2 / 3 / 4 evaluations, each of the three algorithms | 12/7 / 10/9 / 16/21 / 14/27 |
| FHO without recharging against the course's PSO, 5 seeds × 2 problems | identical numbers in 10 of 10 |
| Rastrigin 10D, the first 7 seeds: PSO / FHO (recharging every 20) | best 4.01, median 6.97 / best 3.98, median 6.07 |
| Rastrigin 10D, 20 seeds: PSO / FHO | 2.99–15.94, median 8.03 / 3.98–28.86, median 8.97; 10 wins each |
| Stations, 20 seeds: PSO / FHO | 2.38 in 19 and 2.453 in 1 / the same |
| Evaluations in one run: PSO / FHO every 20 / FHO every 5 | 6030 / 6040 / 6070 |
