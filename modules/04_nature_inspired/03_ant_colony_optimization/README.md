**English** | [Polski](README.pl.md)

# Lesson 4.3 — Ant colony optimization (ACO)

**Core** · Prerequisites: 4.2 Genetic algorithms (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- describe how ants find short paths thanks to pheromone, and how this carries over to an algorithm;
- compute by hand the probabilities of choosing the next stop and the pheromone update;
- implement the Ant System algorithm for the picking order of a warehouse order;
- explain the roles of the parameters α, β and ρ and the phenomenon of stagnation;
- compare the four methods of this module fairly and explain why the result depends on how you count the budget.

## The problem

Lessons 4.1 and 4.2 improved complete tours: they moved parts around or crossed whole tours. There is another way: build a tour step by step, choosing the next stop each time. That is how the greedy heuristic "drive to the nearest unvisited cell" works. It is fast, but it often runs into a dead end: at the end, scattered cells are left that are far to drive to.

Ants solve a similar problem every day. A single ant knows no map, and yet a colony finds short paths between the nest and food. In an experiment with a bridge with two branches of different length, Argentine ants after a while walked mostly along the shorter one. Ant colony optimization (ACO) carries this mechanism over to problems on graphs. Marco Dorigo applied its first version, Ant System, precisely to the travelling salesman problem, that is, to our problem of tours.

## Intuition

A walking ant leaves a scent trail, **pheromone**. The following ants choose their way at random, but more readily where there is more pheromone. An ant on a shorter path comes back sooner, so in the same time more ants walk the shorter path and leave more pheromone. Pheromone evaporates over time, so paths nobody uses are forgotten. The colony has no leader and no map: the information is written into the environment. This is called **stigmergy**.

In the algorithm every artificial ant builds a whole tour: it starts at the dock and chooses the next stops at random, preferring near stops and those whose edges carry much pheromone. After every iteration short tours get more pheromone than long ones, and all pheromone evaporates a little.

## Formal model and pseudocode

### Building a tour

Pheromone lies on the edges of the graph of stops: τ(*i*, *j*) is the amount of pheromone on the edge between stops *i* and *j*, and 0 is the dock. An ant stands at *i* and still has the set of stops *U* to visit. It chooses the next stop *j* ∈ *U* with probability

*p*(*j*) = τ(*i*, *j*)<sup>α</sup> · η(*i*, *j*)<sup>β</sup> / Σ<sub>*k* ∈ *U*</sub> τ(*i*, *k*)<sup>α</sup> · η(*i*, *k*)<sup>β</sup>,

where η(*i*, *j*) = 1/*d*(*i*, *j*) is the **visibility**: the nearer, the larger. The exponent α sets how much the ant trusts the pheromone, and β how much the distances. We call the numerator the **weight** of a stop. The probability is the weight divided by the sum of the weights of all unvisited stops.

The ant starts at the dock, chooses the next stops until it has visited all of them, and returns to the dock. It never goes back to a stop it has already visited, so it always builds a valid tour.

### Pheromone: evaporation and deposit

After an iteration in which *m* ants built tours of lengths *L*<sub>1</sub>, …, *L*<sub>*m*</sub>, the pheromone changes in two steps:

1. **Evaporation:** every edge loses the share ρ of its pheromone: τ(*i*, *j*) ← (1 − ρ) · τ(*i*, *j*).
2. **Deposit:** every ant *k* adds *q*/*L*<sub>*k*</sub> to every edge of its closed tour, from the dock back to the dock. A shorter tour leaves more pheromone.

The edge from *i* to *j* is the same edge as from *j* to *i*, so we add pheromone in both directions and the table τ stays symmetric. At the start every edge has the same pheromone τ<sub>0</sub>.

### Pseudocode

```text
function ANT-COLONY(problem, ants, iterations, rng, α, β, ρ, q, τ0)
    τ ← a table with τ0 on every edge
    best ← none; history ← []
    repeat iterations times
        tours ← for each of the ants: CONSTRUCT-TOUR(problem, τ, rng, α, β)
        lengths ← the length of each tour
        UPDATE-PHEROMONE(τ, tours, lengths, ρ, q)        ▷ evaporate, then deposit
        best ← the shortest tour found so far
        append the length of best to history
    return best, history

function CONSTRUCT-TOUR(problem, τ, rng, α, β)
    current ← the dock; tour ← []
    while some stop is unvisited do
        choose the next stop j with rng, with probabilities p(j)
        append j to tour; current ← j
    return tour
```

The default parameters in this lesson are α = 1, β = 3, ρ = 0.2, *q* = 1 and τ<sub>0</sub> = 1. The value ρ = 0.2 is smaller than Ant System's usual 0.5: on our orders slower evaporation gives better results.

### The roles of α, β and ρ

- **β = 0:** the ants ignore distances, and in the first iteration the pheromone is the same everywhere, so they build completely random tours. The pheromone then reinforces the best of these random tours, but that is not enough. In experiment 1 the colony found the shortest tour in no seed.
- **α = 0:** the pheromone has no effect, and every ant builds a random tour that prefers near stops, independently of the others. It is a repeated, random version of the "nearest stop" heuristic. It sometimes hits the shortest tour, but does not learn from the results of earlier ants.
- **ρ** decides the colony's memory. A small ρ remembers old trails for long. A large one forgets them quickly, so the pheromone on a few recently used edges quickly outweighs the rest.

### Stagnation

The more pheromone on the edges of one tour, the more readily the ants repeat it and the more pheromone it gets. In the end all ants build the same tour. This is **stagnation**: the colony stops searching. In experiment 2, with ρ = 0.8 all ants built the same tour as early as iteration 16, with ρ = 0.2 in iteration 65, and with ρ = 0.05 at most half of the ants built the most common tour up to iteration 100.

Stagnation is the premature convergence of lesson 4.2 in another disguise. A popular remedy is the MAX–MIN Ant System (Stützle and Hoos): the pheromone on every edge is bounded from below and above, so no edge becomes almost impossible or almost certain, and only the best ant deposits pheromone. We mention it only in theory.

### When ACO fits

ACO fits problems in which a solution is built step by step on a graph, and each step has a natural, local score, such as the distance to the next stop. Such problems include tours, schedules and assignments. It does not fit continuous problems, or those in which there is no sensible "next step".

### A fair comparison

In lessons 4.1–4.3 you met four methods. Which is best? A fair comparison needs the same problem, the same budget and many seeds. But the budget can be counted in two ways, and the result depends on it. Experiment 3 in the notebook compares the methods on the 40-stop order (best tour known: 200), over six seeds:

| Budget | 2-opt climbing with restarts | Annealing | Genetic algorithm | ACO |
|---|---|---|---|---|
| 5000 tour evaluations | 464–612 | 200–212 | 344–430 | 202 in every seed |
| about 0.7 s per run | 200–206 | 200 in every seed | 272–296 | 202 in every seed |

- **Per tour evaluation ACO is the best.** Every ant builds a tour that is reasonable from the start, because it prefers near stops. For hill climbing 5000 evaluations are not even enough to finish one climb: one of its steps costs 780 evaluations.
- **Per second, annealing wins.** Building a tour by an ant costs dozens of times more in pure Python than one tour evaluation in annealing, which only reverses a segment. In the same time annealing makes 220,000 steps, while the colony builds 5000 tours and stagnates at 202.
- **The genetic algorithm without local search lags behind with both budgets.**

The conclusion is not "this method is the best", but: the result depends on the problem, on what we count as cost, and on tuning the parameters. That a method is "inspired by nature" says nothing yet about its quality. The optional lesson 4.7 comes back to this topic.

### Limitations

- **No guarantee.** Like the other methods of the module, ACO does not know whether it has found the optimum.
- **The cost of building a tour.** Every step of an ant computes the weights of all unvisited stops, so one tour takes O(*n*²) operations.
- **Stagnation.** Without bounds on the pheromone the colony eventually stops searching.
- **Parameters.** α, β, ρ, the number of ants and τ<sub>0</sub> affect the result, and good values depend on the problem.

## Trace it by hand

### Worked example

**One step of an ant.** The order of the worked example in lesson 4.1, with the same distance table:

<!-- generated:distance-table example=transition_worked -->
| | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **0** | 0 | 15 | 8 | 12 | 7 |
| **1** | 15 | 0 | 13 | 11 | 8 |
| **2** | 8 | 13 | 0 | 6 | 13 |
| **3** | 12 | 11 | 6 | 0 | 11 |
| **4** | 7 | 8 | 13 | 11 | 0 |
<!-- /generated -->

The ant stands at stop 2. The pheromone on the edges to the other stops differs, and the weights and probabilities are:

<!-- generated:aco-table example=transition_worked lang=en -->
The ant is at stop 2. Not visited yet: 1, 3, 4. α = 1, β = 2.

| Stop j | τ | d | η = 1/d | τ^α · η^β | p(j) |
|---|---|---|---|---|---|
| 1 | 3 | 13 | 1/13 | 0.0178 | 0.3661 |
| 3 | 1 | 6 | 1/6 | 0.0278 | 0.5729 |
| 4 | 0.5 | 13 | 1/13 | 0.0030 | 0.0610 |

Sum of the weights: 0.0485. Each probability is a weight divided by this sum.
<!-- /generated -->

Stops 1 and 4 are equally far (13), but the edge to 1 carries six times as much pheromone, so 1 is six times as likely. Stop 3 has a third of the pheromone of stop 1, but it is more than twice as near (6 rather than 13), and the visibility enters the weight squared, so it is the most likely.

**A pheromone update.** The dock, three stops and two ants:

<!-- generated:aco-table example=pheromone_worked lang=en -->
ρ = 0.25, q = 1. Ants: [1, 2, 3] with L = 16, [3, 1, 2] with L = 20.

| Edge | τ before | after evaporation | added | τ after |
|---|---|---|---|---|
| (0, 1) | 0.8 | 0.6 | 0.0625 | 0.6625 |
| (0, 2) | 1.2 | 0.9 | 0.05 | 0.95 |
| (0, 3) | 0.4 | 0.3 | 0.0625 + 0.05 | 0.4125 |
| (1, 2) | 0.6 | 0.45 | 0.0625 + 0.05 | 0.5625 |
| (1, 3) | 1 | 0.75 | 0.05 | 0.8 |
| (2, 3) | 2 | 1.5 | 0.0625 | 1.5625 |
<!-- /generated -->

The edges (0, 3) and (1, 2) lie on both ants' tours, so they get both deposits. Every edge first loses a quarter of its pheromone.

### Your turn

**One step of an ant.** The order of the exercise in lesson 4.1:

<!-- generated:distance-table example=transition_exercise -->
| | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **0** | 0 | 16 | 7 | 10 | 16 |
| **1** | 16 | 0 | 11 | 12 | 6 |
| **2** | 7 | 11 | 0 | 9 | 9 |
| **3** | 10 | 12 | 9 | 0 | 10 |
| **4** | 16 | 6 | 9 | 10 | 0 |
<!-- /generated -->

The ant starts at the dock. The pheromone on the edges from the dock:

<!-- generated:aco-table example=transition_exercise lang=en show=inputs -->
The ant is at the dock (0). Not visited yet: 1, 2, 3, 4. α = 1, β = 2.

| Stop j | τ | d |
|---|---|---|
| 1 | 2 | 16 |
| 2 | 1 | 7 |
| 3 | 1 | 10 |
| 4 | 4 | 16 |
<!-- /generated -->

Compute the probability that each of the four stops is the first. Write them in `TRANSITION_PROBABILITIES`, rounded to four decimals.

**A pheromone update.** The dock, three stops and one ant:

<!-- generated:aco-table example=pheromone_exercise lang=en show=inputs -->
ρ = 0.5, q = 1. Ants: [2, 1, 3] with L = 20.

| Edge | τ before |
|---|---|
| (0, 1) | 1 |
| (0, 2) | 0.5 |
| (0, 3) | 2 |
| (1, 2) | 1.5 |
| (1, 3) | 1 |
| (2, 3) | 0.5 |
<!-- /generated -->

Compute the pheromone on every edge after evaporation and the deposit. Write it in `PHEROMONE_AFTER`, rounded to four decimals.

## Properties

| | Ant System |
|---|---|
| An iteration | as many tours as ants; each tour takes O(*n*²) operations |
| Memory | the pheromone table, (*n* + 1) × (*n* + 1) |
| Stops | after the given number of iterations |
| Optimality | no |
| Randomness | yes; the result depends on the seed |
| Best length in the history | never grows, because the colony remembers the best tour |

In the reference version 20 ants for 50 iterations on the 12-stop order take about 0.02 s, and for 250 iterations on the 40-stop order about 0.75 s.

## Common mistakes

1. **Distance instead of visibility.** The weight contains *d*<sup>β</sup> instead of (1/*d*)<sup>β</sup>. The ants then prefer far stops and build tours twice as long as the best ones.
2. **Swapped exponents.** α goes with the visibility and β with the pheromone. The colony then trusts the pheromone more than the distances, while with the default parameters it should be the other way round.
3. **An ant that comes back.** The ant chooses among all stops except the one it stands on, including those already visited. The tour repeats stops and is not a tour.
4. **Probabilities computed but not used.** The ant chooses the next stop with equal probability, for example with `rng.choice`. Pheromone and visibility then have no effect at all.
5. **Forgetting evaporation.** Pheromone only accumulates. The first tours, often poor, leave a trail that never fades.
6. **Rewarding long tours.** The ant deposits *q*·*L* instead of *q*/*L*. A longer tour leaves more pheromone, not less.
7. **Pheromone in one direction.** The ant adds pheromone only to τ[*a*][*b*], not to τ[*b*][*a*]. The table stops being symmetric, and the same tour driven the other way does not benefit from the pheromone.
8. **Forgetting the best tour.** The colony returns the best tour of the last iteration, and the history holds each iteration's best length on its own. A good tour found earlier is lost, and the history can grow.
9. **Randomness from the random module.** The ant draws with the function `random.choices` instead of the method `rng.choices`. A run with the same seed then gives something different every time.
10. **Lengths computed on the side.** The colony adds up the distances of its tours itself instead of measuring them with `problem.tour_length`. The result may be good, but nobody sees how many tours the colony measured, so the comparison of budgets and the pheromone drawing in the notebook stop working.
11. **Rows of tau that are one list.** A table built as `[[tau0] * size] * size` holds *n* + 1 references to one and the same list. A deposit on one edge then changes a whole column, and the pheromone no longer tells which edges are good.

The lesson's tests catch each of these mistakes.

## Task

### Part A: an ant's step and the pheromone by hand

Fill in the dictionaries `TRANSITION_PROBABILITIES` and `PHEROMONE_AFTER` in `task.py` as described in "Your turn". The test accepts values within 0.005.

### Part B: implementation

Implement four functions in `task.py`:

- `transition_probabilities(problem, tau, current, unvisited, alpha, beta)`: a dictionary {stop: probability} for the unvisited stops;
- `construct_tour(problem, tau, rng, alpha, beta)`: one ant's tour from the dock; draw the next stop with the probabilities, for example `rng.choices(stops, weights=...)[0]`;
- `update_pheromone(tau, tours, lengths, rho, q)`: evaporation, then the deposits, in the same table `tau` (the function returns nothing);
- `ant_colony(problem, ants, iterations, rng, alpha, beta, rho, q, tau0)`: the colony as in the pseudocode, returning the pair (best tour, history).

`tau` is a list of *n* + 1 lists of *n* + 1 numbers, and `tau[a][b]` is the pheromone on the edge between *a* and *b*. Measure tours only with `problem.tour_length(tour)`, and take distances from `problem.distance(a, b)`.

The tests check the probabilities and the update exactly, and the ant's choices over 2000 seeds: how often each stop comes first must match its probability within 3 percentage points. They check the whole colony with fixed seeds: on the 12-stop order (20 ants, 50 iterations, the default parameters) it must find the shortest tour, of length 124, in at least 8 of 10 seeds.

`task.py` does not import `introai.optimize.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/04_nature_inspired/03_ant_colony_optimization
```

Start with `transition_probabilities` and `update_pheromone`, which can be checked without randomness. Then `construct_tour`, and `ant_colony` last.

### Acceptance criteria

- All the lesson's tests pass.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **Quality on large orders and with other parameters.** The tests check the 12-stop order and the default parameters.
- **Speed.** Slow code passes if it fits within the step limit, but experiment 3 in the notebook will take long.
- **How the draw is made.** The tests accept any way that uses `rng` and gives the right probabilities.
- **Understanding.** Passing tests do not prove that you can explain why the result of the comparison depends on the budget.
- **Getting around the import ban.** The test detects a plain import of `introai.optimize.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. How do α and β affect whether the colony finds the shortest tour?
2. How fast, for different ρ, do all ants start building the same tour?
3. Which of the four methods of the module wins with the same number of evaluations, and which with the same time?
4. What does the pheromone look like on the map after 50 iterations?

## Review questions

1. An ant stands at the dock, and two stops are equally far. The edge to the first carries twice as much pheromone. How many times more likely is the first with α = 1? And with α = 2?
2. Why must pheromone evaporate? What happens when it evaporates too fast?
3. How does a colony with α = 0 differ from the greedy heuristic "drive to the nearest unvisited cell"?
4. In experiment 3 the colony wins with 5000 evaluations but loses to annealing with the same time. Which budget is fairer? What does it depend on in a real warehouse?
5. With more time the colony does not improve on 202, while annealing reaches 200. What would you change in the colony to make it keep searching?

## If you get stuck

<details>
<summary>Hint 1: the probabilities</summary>

First compute the weight of every unvisited stop *j*: `tau[current][j] ** alpha * (1 / problem.distance(current, j)) ** beta`. Then divide every weight by the sum of all weights. The dictionary must have exactly the keys from the list `unvisited`.

</details>

<details>
<summary>Hint 2: drawing with weights</summary>

`rng.choices(stops, weights=probabilities)[0]` draws one element of the list `stops`, each with the given probability. After the choice, remove the stop from the unvisited list and move to it.

</details>

<details>
<summary>Hint 3: the pheromone update</summary>

First multiply every number in the table by `1 - rho`. Only then, for every ant, go over the edges of the list `[0, *tour, 0]` and add `q / length` to `tau[a][b]` and to `tau[b][a]`. Change the table you were given: the colony uses the same table in the following iterations.

</details>

## Key takeaways

- ACO builds solutions step by step. An ant chooses the next step at random with probability proportional to τ<sup>α</sup>η<sup>β</sup>.
- Pheromone is the colony's memory: short tours reinforce it, and evaporation lets it forget.
- Reinforcing too fast leads to stagnation, the premature convergence of a colony.
- The result of comparing methods depends on how we count the budget. Per tour evaluation ACO wins, per second annealing. A fair comparison gives both and says which one matters in a given application.
- "Inspired by nature" does not mean "better". A method is judged on the problem, not by its metaphor.

## What next

- After your own attempt, compare with the solution and answers in [solutions/04_nature_inspired/03_ant_colony_optimization/](../../../solutions/04_nature_inspired/03_ant_colony_optimization/).
- This is the last core lesson of module 4. The optional lessons show particle swarm optimization ([4.4](../04_particle_swarm/README.md)), a genetic algorithm for the delivery schedule of module 3 ([4.5](../05_ga_for_scheduling/README.md)), the behaviour of a fleet of robots ([4.6](../06_boids/README.md)) and a critical look at "nature-inspired" methods ([4.7](../07_metaphor_zoo/README.md)).

## References

- M. Dorigo, V. Maniezzo, A. Colorni, *Ant system: optimization by a colony of cooperating agents*, IEEE Transactions on Systems, Man, and Cybernetics, Part B 26(1), 1996, pp. 29–41.
- M. Dorigo, T. Stützle, *Ant Colony Optimization*, MIT Press, 2004.
- T. Stützle, H. H. Hoos, *MAX–MIN Ant System*, Future Generation Computer Systems 16(8), 2000, pp. 889–914.
- S. Goss, S. Aron, J.-L. Deneubourg, J. M. Pasteels, *Self-organized shortcuts in the Argentine ant*, Naturwissenschaften 76, 1989, pp. 579–581.
