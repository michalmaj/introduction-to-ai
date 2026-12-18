**English** | [Polski](README.pl.md)

# Lesson 4.4 — Particle swarm optimization (PSO)

**Optional** · Prerequisites: 4.3 Ant colony optimization (ACO) (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- tell continuous optimization from the combinatorial optimization of lessons 4.1–4.3;
- describe a swarm of particles: position, velocity, the particle's best position and the swarm's best position;
- compute one step of a particle by hand, including clipping to the bounds;
- implement PSO and use it to place charging stations on a hall;
- explain how inertia controls the trade-off between exploration and exploitation.

## The problem

There are 60 work stations on a warehouse hall, and robots drive to them. We want to place three charging stations so that the robot at every work station has the nearest charging station as close as possible. A charging station can stand at any point of the hall, not only on a cell of a grid.

This is where the methods of lessons 4.1–4.3 end. A tour had finitely many neighbours: there were *n*(*n* − 1)/2 2-opt moves. There are infinitely many positions for a station, and a "neighbour" of the point (5.0, 3.0) is (5.1, 3.0) as much as (5.0001, 3.0). We need a method for **continuous optimization**, where a solution is a vector of real numbers.

We simplify one thing: distances are straight lines, and the shelves are ignored. This assumption fits an open hall; in a hall with aisles we would have to measure the route, as in lesson 4.1.

## Intuition

Imagine a flock of birds looking for food. Every bird remembers where it found the most itself, and sees where the whole flock found the most. It flies on partly where it was flying, partly towards its own best place and partly towards the flock's best place. Over time the flock gathers where the food is richest.

Particle swarm optimization (PSO) writes this idea down as a formula. A particle is a point in the space of solutions that has a velocity. In every iteration the velocity changes under three forces: inertia, the particle's memory and information from the swarm.

## Formal model and pseudocode

### Position, velocity and two memories

A solution is a vector *x* = (*x*<sub>1</sub>, …, *x*<sub>*n*</sub>), and each coordinate has its bounds [*l*<sub>*d*</sub>, *u*<sub>*d*</sub>]. The cost function *f*(*x*) says how good a solution is; we look for its minimum. In the lesson's task *x* = (*x*<sub>1</sub>, *y*<sub>1</sub>, *x*<sub>2</sub>, *y*<sub>2</sub>, *x*<sub>3</sub>, *y*<sub>3</sub>) are the coordinates of three charging stations, and *f* is the mean distance from a work station to the nearest charging station.

Every particle *i* has:

- a **position** *x*<sub>*i*</sub>, the solution it is checking now;
- a **velocity** *v*<sub>*i*</sub>, the vector it moves by in one iteration;
- its **own best position** *p*<sub>*i*</sub>, the best it has ever been at.

The swarm remembers the **swarm's best position** *g*, the best any particle has ever been at.

### A particle's step

In each dimension *d* the particle draws two numbers *r*<sub>1</sub>, *r*<sub>2</sub> from [0, 1) and computes the new velocity:

*v* ← *w* · *v* + *c*<sub>1</sub> · *r*<sub>1</sub> · (*p* − *x*) + *c*<sub>2</sub> · *r*<sub>2</sub> · (*g* − *x*).

The three parts are:

- **inertia** *w* · *v*: the particle keeps flying the way it was flying;
- **memory** *c*<sub>1</sub> · *r*<sub>1</sub> · (*p* − *x*): its own best position pulls it;
- **information from the swarm** *c*<sub>2</sub> · *r*<sub>2</sub> · (*g* − *x*): the swarm's best position pulls it.

The random numbers give every particle and every dimension a different mix of the two pulls. Then the particle moves: *x* ← *x* + *v*. If it leaves the bounds, its position is clipped to the bound: a charging station cannot stand behind the hall's wall. The velocity is not changed by clipping.

### Parameters

We use the values that Clerc and Kennedy derived from an analysis of the swarm's stability: *w* = 0.7298 and *c*<sub>1</sub> = *c*<sub>2</sub> = 1.49618. With these values the particles neither fly apart forever nor stop too soon. The swarm has 30 particles, and velocities start at 0.

### Pseudocode

```text
function PSO(problem, particles, iterations, rng, w, c1, c2) returns a position
    for each particle i do
        x_i ← a position drawn with rng.uniform(l_d, u_d) in each dimension d
        v_i ← 0;  p_i ← x_i;  f_i ← COST(x_i)
    g ← the p_i with the smallest f_i;  f_g ← that cost
    history ← [f_g]
    repeat iterations times
        for each particle i do
            r1, r2 ← one rng.random() per dimension each
            v_i ← w·v_i + c1·r1·(p_i − x_i) + c2·r2·(g − x_i)      ▷ dimension by dimension
            x_i ← x_i + v_i, clipped to the bounds
            c ← COST(x_i)                                         ▷ one measurement per move
            if c < f_i then p_i ← x_i;  f_i ← c
                if c < f_g then g ← x_i;  f_g ← c
        append f_g to history
    return g, history
```

The swarm's best position changes as soon as some particle improves it, not only after all particles have moved. This is the **asynchronous** version, the most common one in textbooks. The history holds the swarm's best cost after every iteration, and `history[0]` is the best cost of the starting swarm.

### Rastrigin's function

A classic test for continuous methods is Rastrigin's function:

*f*(*x*) = 10*n* + Σ<sub>*d*</sub> (*x*<sub>*d*</sub><sup>2</sup> − 10 cos(2π*x*<sub>*d*</sub>)),  *x*<sub>*d*</sub> ∈ [−5.12, 5.12].

Its global minimum is 0 at the point (0, …, 0). The cosine term, however, makes a regular grid of local minima, roughly at every point with integer coordinates. In two dimensions there are over a hundred of them, and in ten about 11<sup>10</sup>. A method that only goes downhill gets stuck in the first one.

### Exploration and exploitation

Inertia *w* plays the role of the temperature in annealing here. A large *w* lets the particles fly for long and look at distant areas: exploration. A small *w* slows them down quickly, so the swarm concentrates around the best known positions: exploitation. With *w* ≥ 1 velocities grow without end and the swarm flies apart. In experiment 4, *w* = 0.9 does not let the particles settle for a long time, while *w* = 0.4 makes the swarm gather too fast and get stuck more often.

### Limitations

- **No guarantee.** The swarm can get stuck in a local optimum. In our task the best layout known has a mean distance of 2.38 m, but in some seeds the swarm ends at 2.453 m: two clusters of work stations share one charging station.
- **Dimension.** The more dimensions, the harder. On Rastrigin's function in 10 dimensions the swarm is many times better than random search, but it does not reach 0.
- **Parameters.** *w*, *c*<sub>1</sub>, *c*<sub>2</sub> and the number of particles affect the result. The values from the literature are a good start, not a guarantee.
- **Continuous problems only.** PSO in this form cannot search for tours or schedules, because "moving by a vector" makes no sense there.

## Trace it by hand

### Worked example

One particle in two dimensions, on the hall of 20 × 12:

<!-- generated:pso-table example=pso_worked lang=en -->
w = 0.7, c1 = 1, c2 = 2. Bounds: first coordinate from 0 to 20, second from 0 to 12.

| Dimension | x | v | p | g | r1 | r2 | w·v | c1·r1·(p − x) | c2·r2·(g − x) | new v | new x |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 0.5 | 4 | 6 | 0.5 | 0.1 | 0.35 | 0.5 | 0.6 | 1.45 | 4.45 |
| 2 | 5 | −1 | 4 | 7 | 0.25 | 0.4 | −0.7 | −0.25 | 1.6 | 0.65 | 5.65 |
<!-- /generated -->

In the first dimension all three parts are positive: the particle was already flying to the right, and both best positions lie to its right. In the second, inertia pulls down, the own best position a little down too, and the swarm's best position strongly up, and that one wins.

### Your turn

A particle close to the top wall of the hall:

<!-- generated:pso-table example=pso_exercise lang=en show=inputs -->
w = 0.5, c1 = 1.5, c2 = 1.5. Bounds: first coordinate from 0 to 20, second from 0 to 12.

| Dimension | x | v | p | g | r1 | r2 |
|---|---|---|---|---|---|---|
| 1 | 4 | 1 | 5 | 8 | 0.4 | 0.2 |
| 2 | 11 | 2 | 12 | 12 | 0.5 | 0.6 |
<!-- /generated -->

Compute the new velocity and the new position (after clipping to the bounds). Write them in `VELOCITY_AFTER` and `POSITION_AFTER`.

## Properties

| | PSO |
|---|---|
| An iteration | one cost measurement per particle |
| Memory | the position, velocity and best position of every particle |
| Stops | after the given number of iterations |
| Optimality | no |
| What it needs of the function | only values; no derivatives |
| Best cost in the history | never grows |

In the reference version 30 particles for 200 iterations on the stations task take about 0.14 s.

## Common mistakes

1. **A swarm without inertia.** The velocity is computed without the term *w* · *v*, so the particle starts from zero at every iteration. The swarm loses its momentum: the particles gather sooner and get stuck more easily.
2. **Swapped attractors.** *c*<sub>1</sub> · *r*<sub>1</sub> multiplies (*g* − *x*), and *c*<sub>2</sub> · *r*<sub>2</sub> multiplies (*p* − *x*). With the default parameters (*c*<sub>1</sub> = *c*<sub>2</sub>) the swarm behaves the same, but when the factors differ, the particle listens more to the wrong memory.
3. **Particles that leave the hall.** The new position is not clipped to the bounds. A charging station can then stand outside the hall, and the cost is computed for a point that does not exist.
4. **A swarm with a short memory.** The swarm's best position is the best of the current positions, not the best in history. When all particles fly away from a good place, the swarm forgets it, and the best cost in the history can grow.
5. **A particle without memory.** A particle's own best position is not updated and stays its starting position. The particles are then pulled forever towards random starting points.
6. **Measuring the same position twice.** A new position is measured once to see whether it is better and again to store its cost. The result is the same, but every move uses two measurements, so the budget no longer adds up, and in the notebook the measurements no longer come 30 per iteration.
7. **One random number for all dimensions.** *r*<sub>1</sub> and *r*<sub>2</sub> are drawn once per particle, not separately in every dimension. The particle then moves only along the lines towards *p* and *g*, and explores its surroundings worse.
8. **Randomness from the random module.** *r*<sub>1</sub> and *r*<sub>2</sub> are drawn with the function `random.random` instead of the method `rng.random`. A run with the same seed then gives something different every time.

The lesson's tests catch each of these mistakes.

## Task

### Part A: one step by hand

Fill in the lists `VELOCITY_AFTER` and `POSITION_AFTER` in `task.py` as described in "Your turn". The test accepts values within 0.005.

### Part B: implementation

Implement three functions in `task.py`:

- `update_velocity(v, x, p, g, r1, r2, w, c1, c2)`: the new velocity by the formula, dimension by dimension; the arguments do not change;
- `move(x, v, bounds)`: the new position *x* + *v* clipped to `bounds`, a list of pairs (*l*, *u*);
- `pso(problem, particles, iterations, rng, w, c1, c2)`: the swarm as in the pseudocode, returning the pair (the swarm's best position, history).

Measure positions only with `problem.cost(x)`, once for every move of a particle. At the start, measure all particles before the first iteration begins. The bounds are in `problem.bounds`, and the number of dimensions in `problem.dim`. Make every random choice with `rng`: `rng.uniform(l, u)` at the start, `rng.random()` for *r*<sub>1</sub> and *r*<sub>2</sub>.

The tests check a particle's step exactly. They check the whole swarm with fixed seeds:

- no measured position leaves the bounds;
- every new position is measured once, and *r*<sub>1</sub> and *r*<sub>2</sub> are drawn separately in every dimension;
- the best cost in the history does not grow;
- Rastrigin's function in 2 dimensions falls below 0.01 in at least 8 of 10 seeds;
- the stations are placed with a mean distance of at most 2.46 m in at least 8 of 10 seeds.

`task.py` does not import `introai.optimize.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/04_nature_inspired/04_particle_swarm
```

Start with `update_velocity` and `move`, then `pso`.

### Acceptance criteria

- All the lesson's tests pass.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **The order of the draws.** The tests accept any order, as long as every number comes from `rng`.
- **What happens to the velocity at a wall.** The pseudocode does not change the velocity when clipping. A version that sets it to zero then also passes the tests.
- **Speed.** Slow code passes if it fits within the step limit.
- **Understanding.** Passing tests do not prove that you can explain why the swarm got stuck in a worse layout of stations.
- **Getting around the import ban.** The test detects a plain import of `introai.optimize.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. How does the swarm gather in the minimum of Rastrigin's function in two dimensions?
2. How does the swarm compare with random search in 2 and in 10 dimensions?
3. Which layouts of stations does the swarm find over 20 seeds?
4. How does inertia *w* affect the result?

## Review questions

1. Why can the 2-opt hill climbing of lesson 4.1 not be used directly to place the stations?
2. What happens to a particle that is exactly at the swarm's best position and at its own best position? What moves it then?
3. What are the random numbers *r*<sub>1</sub> and *r*<sub>2</sub> for? What would happen if they were always 0.5?
4. The swarm ended at a layout of 2.453 m instead of 2.38 m. What does this layout mean on the hall, and what can be done so that the swarm finds the better one more often?
5. Inertia in PSO, temperature in annealing, mutation in a genetic algorithm and pheromone evaporation in ACO: what do they have in common?

## If you get stuck

<details>
<summary>Hint 1: a particle's step</summary>

The velocity and the position are lists, so you apply the formula in a loop over the dimensions `d`: `w * v[d] + c1 * r1[d] * (p[d] - x[d]) + c2 * r2[d] * (g[d] - x[d])`. Clipping is `min(u, max(l, value))`.

</details>

<details>
<summary>Hint 2: what pso has to remember</summary>

You need lists: the positions, the velocities, the particles' best positions and their costs, plus the swarm's best position and its cost. When you store a position as a best one, store a copy (`list(x)`), because the particle's position is about to change.

</details>

<details>
<summary>Hint 3: the swarm does not find the minimum</summary>

Check in turn: whether the particles' own best positions are updated; whether the swarm's best is the best in history rather than the best of the current positions; whether the velocity contains the term *w* · *v* and is remembered between iterations. If results differ between runs with the same seed, you use the `random` module somewhere instead of `rng`.

</details>

## Key takeaways

- PSO searches a continuous space: particles have positions and velocities, not a list of neighbours.
- The velocity combines inertia, the particle's memory and information from the swarm; the random *r*<sub>1</sub> and *r*<sub>2</sub> mix them differently at every step.
- The swarm remembers the best position in history, so the best cost never grows, but the swarm can get stuck in a local optimum.
- Inertia controls the trade-off between exploration and exploitation, like the temperature in annealing.
- With the number of dimensions the problem quickly gets harder, and random search stops having a chance.

## What next

- After your own attempt, compare with the solution and answers in [solutions/04_nature_inspired/04_particle_swarm/](../../../solutions/04_nature_inspired/04_particle_swarm/).
- Lesson 4.5 returns to the delivery schedule of module 3 and builds it with a genetic algorithm with a penalty for broken constraints.
- Lesson [4.7](../07_metaphor_zoo/README.md) takes apart a "new" algorithm that, rewritten, turns out to be your PSO.

## References

- J. Kennedy, R. Eberhart, *Particle swarm optimization*, in: *Proceedings of ICNN'95 — International Conference on Neural Networks*, vol. 4, IEEE, 1995, pp. 1942–1948.
- Y. Shi, R. Eberhart, *A modified particle swarm optimizer*, in: *1998 IEEE International Conference on Evolutionary Computation*, IEEE, 1998, pp. 69–73.
- M. Clerc, J. Kennedy, *The particle swarm — explosion, stability, and convergence in a multidimensional complex space*, IEEE Transactions on Evolutionary Computation 6(1), 2002, pp. 58–73.
