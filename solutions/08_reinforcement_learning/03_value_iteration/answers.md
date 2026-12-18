**English** | [Polski](answers.pl.md)

# Lesson 8.3 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/08_reinforcement_learning/03_value_iteration/README.md).

## Part A

```python
Q_NORTH = -5.0
Q_EAST = -7.9
BEST_ACTION = "N"

AFTER_SWEEP_5 = (-5.0, -5.0, -4.0, -1.0)
SWEEPS = 7
```

### 1. A backup next to a puddle

<!-- generated:bellman-update example=bellman_exercise lang=en -->
Cell (2, 2) in a hall with slip *p* = 0.1: the robot moves in the chosen direction with probability 0.8 and slides to each of the two sides with probability 0.1. Every move, a bump into a wall too, earns −1. Driving into a puddle earns −50 and ends the episode. γ = 1.

Current values: N: −4, E: −2, S: a puddle, W: −6.

*Q*(*s*, *a*) is a sum over the outcomes of the action: probability · (reward + γ · value of the next cell). When an outcome ends the episode, only probability · reward remains.

| Action | Outcomes: direction, probability · (reward + γ · value) | *Q*(*s*, *a*) |
|---|---|---|
| N | N: 0.8 · (−1 + (−4)); W: 0.1 · (−1 + (−6)); E: 0.1 · (−1 + (−2)) | −4 − 0.7 − 0.3 = −5 |
| E | E: 0.8 · (−1 + (−2)); N: 0.1 · (−1 + (−4)); S: 0.1 · (−50) | −2.4 − 0.5 − 5 = −7.9 |
| S | S: 0.8 · (−50); E: 0.1 · (−1 + (−2)); W: 0.1 · (−1 + (−6)) | −40 − 0.3 − 0.7 = −41 |
| W | W: 0.8 · (−1 + (−6)); S: 0.1 · (−50); N: 0.1 · (−1 + (−4)) | −5.6 − 5 − 0.5 = −11.1 |

Action N has the largest *Q*, so the cell's new value is *V*(*s*) = max *Q*(*s*, ·) = −5.
<!-- /generated -->

East leads to the cell with the best value (−2), but one of its slides ends in the puddle. That slide happens only with probability 0.1, but it costs 50, so it adds as much as −5 to *Q*(*s*, E). The slides of north lead east and west, and the average of their results (−3 and −7) equals the result of the move north (−5). That is why *Q*(*s*, N) = −5 for any slip.

### 2. Sweeps on a corridor

<!-- generated:sweep-table example=sweeps_exercise lang=en -->
Map (`R` is the start, `D` the dock, `~` a slow zone):

```text
#######
#R..~D#
#######
```

No slip, γ = 1. The reward of a move is minus its cost: entering the slow zone costs 3, any other move or a bump into a wall 1. All values start at 0, and the dock always has the value 0. One sweep computes every cell's new value from the values of the previous sweep.

| Sweep | (1, 1) | (1, 2) | (1, 3) | (1, 4) | Largest change |
|---|---|---|---|---|---|
| 1 | −1 | −1 | −1 | −1 | 1 |
| 2 | −2 | −2 | −2 | −1 | 1 |
| 3 | −3 | −3 | −3 | −1 | 1 |
| 4 | −4 | −4 | −4 | −1 | 1 |
| 5 | −5 | −5 | −4 | −1 | 1 |
| 6 | −6 | −5 | −4 | −1 | 1 |
| 7 | −6 | −5 | −4 | −1 | 0 |

Sweep 7 changes no value any more, so the iteration stops after 7 sweeps.
<!-- /generated -->

Without slip the value of a cell after *k* sweeps is −min(*k*, *T*), where *T* is the time of the drive from that cell to the dock. The cell in the slow zone has *T* = 1, because one ordinary entry leads to the dock. The cell before the zone has *T* = 4: 3 for entering the zone and 1 for entering the dock. Next comes 5, and the start has 6. After the fifth sweep the values are therefore (−5, −5, −4, −1). The value of the start settles in the sixth sweep, and the seventh changes nothing. It counts too, because only that sweep shows that the values have stopped changing.

## Part B

The reference solution follows the lesson's pseudocode. `action_value` sums over the outcomes of the action and looks into `values` only when the outcome does not end the episode. `value_iteration` builds a new dict in every sweep from the values of the previous sweep and gives terminal states 0.0. `extract_policy` goes through the actions in order and replaces the candidate only when the new value is larger by more than `TIE`.

Alternatives:

- [value_iteration_in_place.py](alternatives/value_iteration_in_place.py) overwrites the values during a sweep and uses the new ones right away. It converges to the same values, usually in fewer sweeps: in the `strip` hall with slip 0.2, in 69 instead of 116. On halls without slip the number of sweeps is the same;
- [extract_policy_with_max_key.py](alternatives/extract_policy_with_max_key.py) first finds the largest value with `max`, then takes the first action whose value is at most `TIE` below it.

## Review questions

### 1. Which action wins in exercise 1

The value of an action is the average of all its outcomes, not the value of the cell the action points at. East ends in the puddle with probability 0.1, at −50, which adds −5 to the average. With slip *p* the value of east is −3 − 49*p*: −3 for the move east and its value, and with each slide a penalty comes in. The value of north is −5 for every *p*, because its slides east (−3) and west (−7) give on average as much as the move north. East wins when −3 − 49*p* > −5, that is, with a slip below 2/49 ≈ 0.041.

A good answer includes:

- the explanation that the value of an action is the average of its outcomes weighted by their probabilities, and that a slide into a puddle costs a lot even with a small probability;
- the threshold of the slip (about 0.041), or at least a correct way to find it.

### 2. The number of sweeps in a large hall

Without slip and without slow zones the value of a cell settles in the sweep whose number equals the number of moves from that cell to the dock. A cell 60 moves away knows its value after 60 sweeps, and the 61st sweep shows that nothing changes any more. Each sweep visits every state and every action, so the time grows as the number of states times the distance. In a very large hall that is a lot of work, and slip makes it even longer. When the world is deterministic and there is one start, A* is cheaper, because it expands only the cells on a good route. In large worlds with slip the values are approximated by a function, and only the states the robot really passes through are updated.

A good answer includes:

- 61 sweeps and why: one cell per sweep plus the sweep without changes;
- the conclusion that the cost grows with the number of states and with the distance, and at least one way to limit it.

### 3. When Q-learning after all

Value iteration needs a full model: all the outcomes of each action with their probabilities and rewards. Q-learning is the right choice when there is no such model or it cannot be trusted, for example when nobody measured the slip, when it depends on things the model does not know, or when the world changes. Also when there is only a simulator that can be run but whose probabilities cannot be read. When there are very many states, a sweep over all of them is too expensive, while learning from experience visits only the states that really occur.

A good answer includes:

- the condition of value iteration: a known and trustworthy model that can be looked into;
- at least two situations in which that condition fails or a sweep over all states is too expensive.

### 4. A wrong model

The plan with slip 0.05 has in this hall the same policy as the plan with the true slip of 0.2, because already at 0.05 it pays to move away from the water. The policy is good, but the promise is false: the robot expects a cost of 13.03 and pays 22.19. When it plans delivery times or battery charging, it is off by 70%. The plan without slip drives along the puddles and costs 41.85, almost twice the best. A robot that got its model from the service team should check it: compare the predicted results of moves and the costs with what really happens, and correct the model when they differ.

A good answer includes:

- the distinction: a slight error gives a good policy and a bad promise, a large error a bad policy;
- the conclusion that the model must be checked against data from driving, and the effect of a false promise on planning.

### 5. The agent that drives into −1

It is not the agent's mistake. With a reward of −2 per step one move costs as much as the difference between the exits (+1 and −1). Without slip both ways from the cell (3, 2) give −3: driving into −1 is −2 − 1, and two moves to +1 are −4 + 1. The slip tips the balance, because the longer way exposes the agent to it for longer. Driving into −1 gives −3.57 on average, and the move up, towards +1, gives −3.84. The agent maximizes exactly the reward it was given. The reward tells it that ending quickly matters more than which exit it takes. If we wanted it to always drive to +1, the reward expresses something else. Rewards must therefore be chosen so that the intended behaviour is the best one, and what the agent does with them must be checked. Lesson 8.4 comes back to this.

A good answer includes:

- the comparison: at −2 per step an extra move costs as much as the better exit gains, and the slip tips the balance towards a quick end;
- the conclusion that the agent optimizes the reward as written, not our intentions, so a reward is a specification of behaviour.

## Measurements from the notebook

The reference version, on the same computer as for the previous lessons.

| Measurement | Result |
|---|---|
| Experiment 1, the 4 × 3 world, reward per step −0.04 / −0.4 / −2 | 37 / 30 / 32 sweeps, under 1 ms; values of (1, 1), (3, 3), (1, 3), (4, 1) at −0.04: 0.705, 0.918, 0.812, 0.388, as in the lesson's table (0.04 more in the 4th edition of the book) |
| Experiment 2, the `strip` hall, sweeps with γ = 1 (slip 0 / 0.05 / 0.1 / 0.2) | 12 / 40 / 57 / 116, from 0.7 to 6.6 ms |
| Experiment 2, sweeps with γ = 0.9 | 12 / 36 / 48 / 79, from 0.8 to 4.7 ms |
| Experiment 3, slip 0.1: value iteration | 57 sweeps, about 3 ms, cost 15.32 |
| Experiment 3, the package's Q-learning, 300 episodes (α = 0.1, ε = 0.1, seed 0) | 9864 steps, 29 ms, cost 17.54; the same action in 25 of 29 cells; where the actions differ, driving by Q-learning costs more, e.g. from the cell (3, 3) 24.30 instead of 12.75 |
| Experiment 3, Q-learning, 2000 episodes | 38,303 steps, 110 ms, cost 15.32; the same action in all 29 cells |
| Experiment 4, true slip 0.2: assumed slip / promised cost / real cost | 0: 9.00 / 41.85; 0.02: 11.77 / 25.23; 0.05: 13.03 / 22.19; 0.1: 15.32 / 22.19; 0.2: 22.19 / 22.19 |
| Running time of the notebook | 10–13 s per language version |
