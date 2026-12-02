**English** | [Polski](answers.pl.md)

# Lesson 4.4 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/04_nature_inspired/04_particle_swarm/README.md).

## Part A

The answer:

```python
VELOCITY_AFTER = [2.3, 2.65]
POSITION_AFTER = [6.3, 12.0]
```

<!-- generated:pso-table example=pso_exercise lang=en -->
w = 0.5, c1 = 1.5, c2 = 1.5. Bounds: first coordinate from 0 to 20, second from 0 to 12.

| Dimension | x | v | p | g | r1 | r2 | w·v | c1·r1·(p − x) | c2·r2·(g − x) | new v | new x |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 1 | 5 | 8 | 0.4 | 0.2 | 0.5 | 0.6 | 1.2 | 2.3 | 6.3 |
| 2 | 11 | 2 | 12 | 12 | 0.5 | 0.6 | 1 | 0.75 | 0.9 | 2.65 | 13.65 → 12 |
<!-- /generated -->

In the second dimension the particle would like to reach 13.65, but the hall ends at 12, so its position is clipped to 12. The velocity stays 2.65: clipping changes only the position. In the next step inertia pushes the particle into the wall again, until the pull of the best positions turns it back.

## Part B

The reference solution follows the lesson's pseudocode. `update_velocity` and `move` return new lists, and `pso` stores the best positions as copies (`list(x)`).

Alternatives:

- [velocity_zeroed_at_the_wall.py](alternatives/velocity_zeroed_at_the_wall.py) sets the velocity to zero in a dimension where the particle touched a wall. On the stations task such a swarm ends in the worse layout (2.453) more often, but it still meets the test's threshold.
- [synchronous_update.py](alternatives/synchronous_update.py) updates the swarm's best position only after all particles have moved, so within an iteration they all follow the same *g*.
- [random_initial_velocities.py](alternatives/random_initial_velocities.py) starts from small random velocities instead of zero.

## Review questions

### 1. Why not 2-opt hill climbing

A 2-opt move reverses a part of a permutation, and here there is no permutation, only six real numbers. There are infinitely many positions, so we cannot list all neighbours and choose the best. We could turn the hall into a grid, say every 10 cm, and move a station by one cell, but then the result depends on the density of the grid, and the neighbourhood has to be designed anew anyway. PSO works directly on real numbers and needs only the values of the cost function.

A good answer includes:

- the difference between a permutation and a vector of real numbers;
- infinitely many neighbours in a continuous space;
- a remark on discretization and its cost.

### 2. A particle at the best place

When *x* = *p* = *g*, the memory and swarm terms are zero, because (*p* − *x*) = (*g* − *x*) = 0. Only inertia *w* · *v* moves the particle. If its velocity is also close to zero, the particle almost stands still and checks only its immediate surroundings. That is why the swarm's best particle explores little, and new areas are seen mostly by the other particles, which are still flying towards *g*.

A good answer includes:

- the two terms becoming zero;
- inertia as the only remaining force;
- the conclusion that mostly the other particles explore.

### 3. What *r*<sub>1</sub> and *r*<sub>2</sub> are for

The random numbers give every particle and every dimension a different mix of the pulls of *p* and *g* at every step. The particles circle around the best positions instead of flying straight at them, and the swarm explores the surroundings. If *r*<sub>1</sub> = *r*<sub>2</sub> = 0.5 always, the motion would be deterministic and the same in all dimensions: the particle would fly straight to a fixed point between *p* and *g*. The swarm would collapse into one place sooner and find better valleys less often.

A good answer includes:

- the role of randomness in exploration;
- the effect of fixed values: motion along a straight line and a quick collapse of the swarm;
- different mixes in different dimensions.

### 4. The layout 2.453 instead of 2.38

In the worse layout the two clusters on the left of the hall share one charging station placed between them, and each of the other two has its own. In the best layout each of the clusters on the left and the cluster on the right have their own stations, and the middle cluster at the top is split: some of its work stations go to the station on the left, some to the one on the right. Both layouts are local optima: a small move of a station does not help, a whole station has to be carried to another cluster. Once all particles gather around the worse layout, none of them has a reason to fly far.

What can be done:

- run the swarm several times with different seeds and keep the best result (like the random restarts of 4.1);
- use more particles, or start with a larger inertia and lower it during the run;
- instead of one best position of the swarm, give every particle the best position of a few of its neighbours, so that information spreads more slowly.

A good answer includes:

- a description of both layouts on the hall;
- an explanation of why this is a local optimum;
- at least two of these options.

### 5. What inertia, temperature, mutation and evaporation have in common

Each of these parameters sets the trade-off between exploration and exploitation. Large inertia, a high temperature, frequent mutation and fast evaporation make the method try new places. Small values make it hold on to what it already knows. Too little exploration ends in getting stuck: a swarm gathered in a worse layout, hill climbing in a local optimum, premature convergence of a population, stagnation of a colony. Too much makes the method wander and never refine good solutions.

A good answer includes:

- the name of the trade-off;
- what happens with too small and too large a value;
- an example from at least two lessons.

## Measurements from the notebook

The reference version, 30 particles for 200 iterations (6030 measurements), the same computer as for the earlier lessons:

| Measurement | Result |
|---|---|
| Rastrigin 2D, best cost after iterations 0 / 10 / 20 / 30 / 40 / 50 (seed 0) | 3.617 / 1.163 / 0.386 / 0.048 / 0.001 / 0.000 |
| Rastrigin 2D, 10 seeds: PSO / random search | 0 in every seed / 0.09–1.14 |
| Rastrigin 10D, 10 seeds: PSO / random search | 4.0–15.9 / 64.8–89.7 |
| Three stations, 20 seeds | 2.38 in 19, 2.453 in 1 |
| *w* = 0.4: Rastrigin 10D / stations | 8.0–24.9 / 2.38 in 7 seeds of 10 |
| *w* = 0.7298: Rastrigin 10D / stations | 4.0–15.9 / 2.38 in 9 seeds of 10 |
| *w* = 0.9: Rastrigin 10D / stations | 37.8–63.0 / 2.382–2.457 |
