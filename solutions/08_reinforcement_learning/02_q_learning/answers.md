**English** | [Polski](answers.pl.md)

# Lesson 8.2 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/08_reinforcement_learning/02_q_learning/README.md).

## Part A

```python
RETURN_1 = -56.0
RETURN_09 = -38.044

TARGET = -5.5
NEW_Q = -5.75
TARGET_SPLASH = -50.0
NEW_Q_SPLASH = -28.0

POLICY = {(1, 1): "E", (1, 2): "E", (1, 3): "S", (2, 1): "N"}
```

### 1. A return

<!-- generated:return-table example=return_exercise lang=en -->
Rewards in successive steps of an episode: −1, −3, −1, −1, −50. Discount factors: γ = 1 and γ = 0.9.

| Step *t* | Reward *r*ₜ | γᵗ, γ = 0.9 | γᵗ · *r*ₜ |
|---|---|---|---|
| 0 | −1 | 1 | −1 |
| 1 | −3 | 0.9 | −2.7 |
| 2 | −1 | 0.81 | −0.81 |
| 3 | −1 | 0.729 | −0.729 |
| 4 | −50 | 0.6561 | −32.805 |

The return is the sum of these terms: with γ = 1, *G* = −1 − 3 − 1 − 1 − 50 = −56; with γ = 0.9, *G* = −1 − 2.7 − 0.81 − 0.729 − 32.805 = −38.044.
<!-- /generated -->

With γ = 0.9 the short circuit after four moves weighs only 0.9<sup>4</sup> ≈ 0.66 of its value. That is why an agent with a small γ is more willing to risk penalties that come later.

### 2. An update

<!-- generated:q-update example=q_update_exercise lang=en -->
The robot in state *s* chose action E; the table has *Q*(*s*, E) = −6. The values of the next state *s*′: N: −4.5, E: −5, S: −7, W: −6.5. Learning rate α = 0.5. Discount factor γ = 1.

The target is *r* + γ · max *Q*(*s*′, ·), or just *r* when the episode is over. The new value is *Q*(*s*, *a*) + α · (target − *Q*(*s*, *a*)).

| Transition | Reward *r* | Episode over? | max *Q*(*s*′, ·) | Target | Difference | New *Q*(*s*, E) |
|---|---|---|---|---|---|---|
| 1 | −1 | no | −4.5 | −1 + 1 · (−4.5) = −5.5 | −5.5 − (−6) = 0.5 | −6 + 0.5 · 0.5 = −5.75 |
| 2 | −50 | yes | does not count | −50 | −50 − (−6) = −44 | −6 + 0.5 · (−44) = −28 |
<!-- /generated -->

The best action of the next state is N (−4.5), not E, which the robot took. The target takes the maximum, not the value of the same action. One slide into a puddle changes *Q*(*s*, E) from −6 to −28. That is a large jump, because α = 0.5. With a smaller α the jump would be smaller, and over time the value would approach the mean of many trips, ordinary and unlucky.

### 3. A policy

<!-- generated:policy-grid example=policy_exercise lang=en -->
Map (`R` is the start, `D` the dock, `W` a puddle):

```text
#####
#R..#
#.WD#
#####
```

*Q*-values after learning:

| Cell | N | E | S | W | Greedy action |
|---|---|---|---|---|---|
| (1, 1) | −4 | −3.1 | −3.1 | −4.2 | E |
| (1, 2) | −3.1 | −2 | −27.5 | −4.1 | E |
| (1, 3) | −2.9 | −2 | −1 | −3 | S |
| (2, 1) | −4 | −26 | −5.1 | −5 | N |

In cell (1, 1) E and S tie: we take E, because it comes first in the order N, E, S, W.

The greedy policy on the map:

```text
#####
#→→↓#
#↑WD#
#####
```
<!-- /generated -->

There are two traps. The value −27.5 in cell (1, 2) has the largest absolute value, but it is the worst, because it leads into the puddle. We choose the largest value, that is, the least negative. The second trap is the tie in cell (1, 1), which the order N, E, S, W decides.

## Part B

The reference solution follows the lesson's pseudocode. `greedy_action` goes through the actions and changes the candidate only for a strictly larger value. `q_update` reads the table with `q.get(..., 0.0)` and writes nothing into it. `q_learning` stores the result of `q_update` in its own table after every step, and ends an episode after `done` or after `max_steps` steps.

Alternatives:

- [greedy_with_max_key.py](alternatives/greedy_with_max_key.py) finds the action with `max` and a key. `max` returns the first of equal actions, so the tie rule does not change;
- [q_learning_with_nested_tables.py](alternatives/q_learning_with_nested_tables.py) keeps a nested table state → {action: value} inside and flattens it at the end. It gives the same values, and also stores zeros for actions not tried yet.

## Review questions

### 1. Why Q-learning, if A* is faster

A* needs a model: the map and the exact effects of moves. When the model is good, A* wins by far, because it computes instead of driving. Q-learning is useful when there is no model or it cannot be trusted: the robot does not know the map, the effects of moves are random (slip), or nobody has measured them. It also gives a policy for every cell, not one route. A robot that slides off the route knows what to do next. The price is experience, which is why it is learned in a simulator.

A good answer includes:

- the condition of A*: a known and exact model;
- situations without a model or with a random one, and the difference between a route and a policy.

### 2. Why the A* robot loses in the slippery hall

A* assumes a move always leads where the robot wants. The shortest way therefore runs along the puddles, and with slip 0.1 every move east has a chance of 0.1 to slide into the water, a short circuit costing 50. The robot replans with A* from every cell. After sliding up it drives on along the row above, but when it slides down it is by the water again, and from there A* again leads it along the puddles. The start itself lies by the water: the expected cost from `R` is 32.1, and from the cell above it 20.8. After learning, the robot first moves away from the water to the middle row, drives along it to the dock, and comes down only at the end. The way is two moves longer, but it hardly risks a short circuit. The robot does not know about the slip, but the short circuits by the water lowered the *Q*-values of the moves along the puddles.

A good answer includes:

- A*'s assumption of deterministic moves, and the cost of short circuits on the way along the water;
- the policy after learning (moving away from the water), and that it comes from rewards, not from knowing about the slip.

### 3. The cost of exploration

While learning, the robot chooses an action at random in ε of the cases. Sometimes it then drives towards the water or back, and the trip gets longer. The greedy policy the robot knows at the end does not explore, so it is cheaper. A larger ε gives more random moves and a higher cost during learning (17.62 with ε = 0.05, 20.27 with 0.1 and 24.75 with 0.2), although at the end all three runs found the same policy. In a real hall every random move by the water risks a real short circuit and real downtime. That is why learning happens in a simulator, and on a real robot exploration is limited or switched off.

A good answer includes:

- the difference between the cost during learning (with exploration) and the cost of the learned policy;
- the consequence for learning on a real robot: a simulator, limited exploration.

### 4. The Markov property in the parcel world

When the state is the cell alone, the robot in the same cell must sometimes go for a parcel and sometimes on, because the parcel is gone. The table, however, has one value of each action for that cell, averaged over all these situations. The values come out almost equal (in the run with seed 0 all actions in the first cells have about −80), so the greedy robot has nothing to go by. In that run it stops on the second cell and chooses `WAIT` until the limit. The state does not hold everything that matters for the future. When the state also holds the parcels still lying, each situation has its own values, and the robot learns the best order. In a real warehouse the Markov property could be broken by e.g. the battery level, the load on the robot, other robots on the way, or the time left in the shift, if they are not in the state.

A good answer includes:

- that different situations with different best actions share the same state;
- examples of hidden variables from a real warehouse.

### 5. γ = 0.9 and a dock 38 moves away

With γ = 0.9 the return of reaching the dock is −(1 + 0.9 + … + 0.9<sup>37</sup>) = −(1 − 0.9<sup>38</sup>)/0.1 ≈ −9.82, and the return of driving forever is −1/(1 − 0.9) = −10. The difference is only 0.18, because moves after a few dozen steps hardly count. The robot therefore has a very weak incentive to arrive at all, and learning with ε-greedy choice goes wrong easily. A puddle costing −50 a few moves away, on the other hand, would weigh almost its full value. With γ = 1 and a step limit the return is simply minus the cost of the trip, and every move saved pays. γ < 1 makes sense in tasks without an end, or when the future really is less certain.

A good answer includes:

- the computed returns (about −9.82 and −10), and the conclusion that with γ = 0.9 distant arrivals hardly count;
- the reason for γ = 1 with a step limit for trips that end anyway.

## Measurements from the notebook

The reference version, the same computer as for the previous lessons.

| Measurement | Result |
|---|---|
| Experiment 1, map `small` (A*: cost 6, 10 nodes expanded), 400 episodes, α = 1, ε = 0.1, seeds 0–2 | the greedy route costs 6 in all three runs; 2876, 2860 and 2903 steps; the first episode 44, 30 and 31 steps |
| Experiment 1, map `depot` (A*: cost 38, 124 nodes expanded) | route 38 in all three runs; 26,840, 26,904 and 26,815 steps; the first episode 251, 686 and 498 steps |
| Experiment 2, slip 0.1: the A* robot / Q-learning (2000 episodes, 3 seeds) / the optimum | 32.06 / 15.32, 15.32, 15.32 / 15.32 |
| Experiment 2, slip 0.2 | 41.85 / 22.19, 22.48, 23.09 / 22.19 |
| Experiment 3, cost in the last 200 learning episodes / cost of the greedy policy | ε = 0.05: 17.62 / 15.32; ε = 0.1: 20.27 / 15.32; ε = 0.2: 24.75 / 15.32 |
| Experiment 4, `parcels.txt` (optimum 19), 200 episodes, 5 seeds | full state: (19, 3) in every run; cell alone: (−200, 0) in every run |
| Experiment 4, six parcels on `depot` (optimum −9) | 1000 episodes (401,805 steps): −490, 1 of 6 parcels, 6181 states; 3000 episodes (648,244 steps): −9, 6 of 6, 6907 states |
| The slippery hall, 20 seeds (the reference version, outside the notebook): expected cost of the greedy policy, median (min–max) | slip 0.1, 2000 episodes: 15.32 (15.32–15.99); 1000 episodes: 15.32 (15.32–17.05); slip 0.2, 2000 episodes: 22.48 (22.19–26.0) |
| Notebook running time | about 16 s per language version |
