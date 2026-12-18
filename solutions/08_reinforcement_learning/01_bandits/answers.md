**English** | [Polski](answers.pl.md)

# Lesson 8.1 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/08_reinforcement_learning/01_bandits/README.md).

## Part A

```python
MEAN_AFTER_5 = 0.6
CONSTANT_STEP_AFTER_5 = 0.781

GREEDY_STATION = 1
P_GREEDY = 0.84
P_OTHER = 0.04

UCB_STATION_2 = 2.231
CHOICE_SQRT2 = 2
CHOICE_HALF = 3

REGRET = 1.3
```

### 1. Estimates

<!-- generated:estimate-trace example=estimate_exercise lang=en -->
Outcomes of successive arrivals at one station (1 = free, 0 = occupied): 1, 0, 0, 1, 1. Constant step α = 0.5.

Mean: *Q* ← *Q* + (*r* − *Q*) / *n*. Constant step: *Q* ← *Q* + α · (*r* − *Q*). Both estimates start from *Q* = 0.

| Arrival *n* | Reward *r* | Mean | Constant step |
|---|---|---|---|
| 1 | 1 | 1 | 0.5 |
| 2 | 0 | 0.5 | 0.25 |
| 3 | 0 | ≈ 0.3333 | 0.125 |
| 4 | 1 | 0.5 | 0.5625 |
| 5 | 1 | 0.6 | ≈ 0.7813 |
<!-- /generated -->

The mean is simply 3 free arrivals out of 5. The constant step gives 0.781, more than the mean, because the last two arrivals were successful, and the constant step weighs the latest rewards most.

### 2. ε-greedy choice

<!-- generated:epsilon-table example=epsilon_exercise lang=en -->
Estimates of the stations (each has been visited), ε = 0.2:

| Station | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Estimate | 0.5 | 0.7 | 0.7 | 0.4 | 0.65 |

Stations 1 and 2 share the highest estimate; the greedy choice is the lower number. The greedy choice is station 1. With probability 1 − ε = 0.8 the robot drives there, and with probability ε = 0.2 it draws one of the 5 stations, each with chance ε / 5 = 0.04, station 1 included.

| Station | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Chance of being chosen | 0.04 | 0.8 + ε / 5 = 0.84 | 0.04 | 0.04 | 0.04 |
<!-- /generated -->

The trap is the tie between stations 1 and 2. Station 2 has the same estimate as station 1, but the greedy choice is the lower number, so station 2 gets only ε/5 = 0.04, like the worse stations.

### 3. UCB1

<!-- generated:ucb-table example=ucb_exercise lang=en -->
After *t* = 20 charges, ln *t* ≈ 2.9957:

| Station | Arrivals *n* | Estimate *Q* |
|---|---|---|
| 0 | 8 | 0.625 |
| 1 | 6 | 0.5 |
| 2 | 2 | 0.5 |
| 3 | 4 | 0.75 |

| Station | Bonus, *c* = √2 | UCB1, *c* = √2 | Bonus, *c* = 0.5 | UCB1, *c* = 0.5 |
|---|---|---|---|---|
| 0 | ≈ 0.8654 | ≈ 1.4904 | ≈ 0.306 | ≈ 0.931 |
| 1 | ≈ 0.9993 | ≈ 1.4993 | ≈ 0.3533 | ≈ 0.8533 |
| 2 | ≈ 1.7308 | ≈ 2.2308 | ≈ 0.6119 | ≈ 1.1119 |
| 3 | ≈ 1.2239 | ≈ 1.9739 | ≈ 0.4327 | ≈ 1.1827 |

The bonus is *c* · √(ln *t* / *n*), and UCB1 is *Q* + bonus. With *c* = √2 the robot chooses station 2, and with *c* = 0.5 station 3.
<!-- /generated -->

With *c* = √2 the bonus of station 2, visited only twice, outweighs everything else. With *c* = 0.5 the bonuses are small and station 3 wins with the highest estimate, 0.75, though station 2 still has the largest bonus.

### 4. Regret

<!-- generated:regret-table example=regret_exercise lang=en -->
| Station | 0 | 1 | 2 |
|---|---|---|---|
| Chance it is free | 0.5 | 0.8 | 0.6 |

The robot's choices, in order: 0, 1, 2, 2, 1, 2, 2, 2.

The best is station 1 (0.8). The regret of one charge is 0.8 minus the chance of the station chosen.

| Charge | Station | Regret | Cumulative regret |
|---|---|---|---|
| 1 | 0 | 0.8 − 0.5 = 0.3 | 0.3 |
| 2 | 1 | 0 | 0.3 |
| 3 | 2 | 0.8 − 0.6 = 0.2 | 0.5 |
| 4 | 2 | 0.8 − 0.6 = 0.2 | 0.7 |
| 5 | 1 | 0 | 0.7 |
| 6 | 2 | 0.8 − 0.6 = 0.2 | 0.9 |
| 7 | 2 | 0.8 − 0.6 = 0.2 | 1.1 |
| 8 | 2 | 0.8 − 0.6 = 0.2 | 1.3 |

After 8 charges the cumulative regret is 1.3: that many free arrivals the robot lost on average by not always choosing the best station.
<!-- /generated -->

## Part B

The reference solution follows the lesson's pseudocode. `epsilon_greedy` and `ucb1` use two helpers: `first_unvisited` returns the first station with count 0, and `best` finds the largest value with a loop that changes the candidate only for a strictly larger value, so on a tie the lower number stays. `run_bandit` increases the count before the update, because `count` includes the new reward.

Alternatives:

- [ucb1_with_max_key.py](alternatives/ucb1_with_max_key.py) finds the best station with `max` and a key. `max` returns the first of equal elements, so the tie rule does not change;
- [epsilon_greedy_draws_both.py](alternatives/epsilon_greedy_draws_both.py) draws both the number and a station on every call. It draws in another order than the reference, so with the same seed it chooses other stations, but each with the right probability.

## Review questions

### 1. Why the greedy robot gets stuck

The greedy robot bases every decision on estimates from a few arrivals. If the best station was occupied on the first arrival and some worse station was free, the worse one has the higher estimate and the robot drives there. Its mean will not drop to zero, because the station is free sometimes, and the mean of the best station stays at zero, because the robot never goes back and has no way to correct it. The mistake does not correct itself, because the robot collects data only about what it already chooses. ε-greedy choice sends the robot to a random station now and then, so the unlucky station gets new arrivals and its mean eventually rises. UCB1 does this on purpose: the bonus of a station that has not been visited for a long time grows with ln *t* until it outweighs the estimates of the others.

A good answer includes:

- that the low estimate of the unlucky station never improves, because the robot collects no new data about it;
- the mechanism of ε-greedy choice (random arrivals) and of UCB1 (the bonus grows for rarely visited stations).

### 2. UCB1 with the constant √2

The logarithmic guarantee says how regret grows over a very long horizon, not how large it is after 1000 charges. With *c* = √2 the bonus is large compared with the differences between the stations' chances (0.1 between the two best), so for hundreds of charges UCB1 drives to stations it already knows quite well. In more than half of the runs the greedy robot quickly finds the best station and then loses almost nothing, while in the others it loses at every arrival, so its mean regret grows linearly. After 5000 charges the linear growth overtakes the logarithmic one: 329.2 against 185.5. The constant *c* sets how much the robot trusts its estimates. A smaller constant (0.5) gives a regret of 25.3 after 1000 charges here. In lesson 3.8 its choice matters too: a too large *c* makes MCTS waste simulations on weak moves, and a too small one may make it miss a good move that was unlucky in its first simulations.

A good answer includes:

- the difference between the order of growth (the guarantee) and the constant (the result after a finite number of steps);
- the role of *c* as the balance between the estimate and the bonus, in MCTS too.

### 3. A queue at the best station

After 500 charges the mean of station 2 rests on several hundred arrivals, about 75% of them successful. Each new unsuccessful arrival changes it only by (0 − *Q*)/*n*, which with several hundred arrivals is roughly 0.002, so the robot keeps considering station 2 the best for a long time and waits in the queue. The constant step α = 0.1 changes the estimate by 10% of the difference at every arrival, so a few unsuccessful arrivals are enough to bring it below station 3. A constant step would be worse in a world that does not change: the estimate jumps after every unlucky arrival and never settles like the mean, so the robot more often abandons the best station by mistake. Experiment 4 shows this: without the queue the cumulative regret is 43.1 with the mean and 64.7 with the constant step.

A good answer includes:

- that the mean of many arrivals reacts to new rewards more and more weakly, while a constant step weighs the latest ones most;
- the cost of a constant step: more noise in a world that does not change.

### 4. Thompson sampling

A belief about a station is a probability distribution of its chance of a free place: not one number, but which chances are plausible given the arrivals so far. At the start every chance is equally possible. After an arrival, Bayes' theorem shifts the distribution towards higher chances after a free station and towards lower ones after an occupied one, and with each arrival the distribution narrows. The robot draws one chance from each belief and drives to the station with the largest. A little-known station has a wide distribution, so it sometimes draws a large chance and gets checked. A station that is well known and bad has a narrow distribution at low chances and almost never wins. The amount of exploration therefore depends on uncertainty, not on a constant.

A good answer includes:

- a belief as a distribution of the chance, updated with Bayes' theorem and narrower and narrower;
- exploration as the result of drawing from the wide distributions of uncertain stations.

### 5. Who decides about exploration

Exploration is a cost paid now in exchange for knowledge later: every check of a worse station means 20 minutes of a real robot standing still. How much of this cost is acceptable should be decided by people responsible for running the warehouse, e.g. the shift manager together with the maintenance team. They know what downtime costs and how often conditions change. The algorithm does not know this, and its parameter (ε or *c*) only records that decision. The robot could stop exploring when the differences between the stations are well known and the conditions are stable. The risk is that the world changes, e.g. a queue appears at the best station, and a robot without exploration will not notice. A sensible compromise is a small constant exploration, or periodic reviews.

A good answer includes:

- exploration as a cost today in exchange for knowledge tomorrow, decided by the people responsible for the warehouse;
- the risk of switching exploration off in a world that changes.

## Measurements from the notebook

The reference version, the same computer as for the previous lessons.

| Measurement | Result |
|---|---|
| Experiment 1, ε = 0.1, seed 1 | charges at stations 0–4: 23, 104, 802, 46, 25; occupied 289 times, 5780 minutes of waiting; until about the 150th charge the robot chooses station 1 most often |
| Experiment 2, the greedy robot, 100 runs with your functions | stuck in 41 runs (station 3: 25, station 1: 11, station 0: 4, station 4: 1); mean cumulative regret 61.2 |
| Experiment 2, 1000 runs of 1000 charges: regret per charge / best station in the last 100 / stuck runs | greedy 0.066 / 56.7% / 43.3%; ε = 0.01: 0.054 / 65.6% / 34%; ε = 0.1: 0.043 / 83.1% / 9.9%; ε = 0.2: 0.054 / 79.6% / 5.5%; UCB1 √2: 0.080 / 65.9% / 9.4%; UCB1 0.5: 0.024 / 93.5% / 2.4% |
| Experiment 3, cumulative regret after 1000 / 5000 charges (300 runs) | greedy 68.5 / 329.2; ε = 0.1: 41.2 / 125.8; UCB1 √2: 79.5 / 185.5; UCB1 0.5: 25.3 / 40.1; Thompson 30.1 / 46.5 |
| Experiment 4, a queue after 500 charges, your functions (100 runs) | mean: regret 96.8, station 3 most frequent at the end in 73 runs; α = 0.1: regret 65, in 77 runs |
| Experiment 4, 1000 runs: cumulative regret / station 3 in the last 100 | greedy 130.2 / 32.6%; ε = 0.1 with the mean 103.9 / 58.7%; ε = 0.1 with α = 0.1: 67.5 / 59.7% |
| Experiment 4, the same world without the queue, 1000 runs: cumulative regret | ε = 0.1 with the mean 43.1; ε = 0.1 with α = 0.1: 64.7 |
| Experiment 5, 100 runs with your `run_bandit`: regret / stuck | Thompson 27.1 / 0; UCB1 √2: 80.3 / 12; UCB1 0.5: 26 / 2 |
| Experiment 6, UCB1 with *c* = 1 | regret 57.1, best station in the last 100: 79%, stuck 5.3% |
| Notebook running time | about 14 s per language version |
