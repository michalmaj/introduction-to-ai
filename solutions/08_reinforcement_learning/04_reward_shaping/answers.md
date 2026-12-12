**English** | [Polski](answers.pl.md)

# Lesson 8.4 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/08_reinforcement_learning/04_reward_shaping/README.md).

## Part A

```python
LOOP_NAIVE = 1.1
LOOP_POTENTIAL = -0.19

INTO_PUDDLE = "A"
NEVER_ARRIVES = ("B", "C")
```

### 1. The loop

<!-- generated:loop-return example=loop_exercise lang=en -->
The robot is 9 moves from the dock (in Manhattan distance). Every move earns −1. The naive bonus adds +3 for a move that brings the robot closer to the dock. The potential is Φ(*s*) = −(the distance from *s* to the dock), and shaping adds *F* = γ · Φ(*s*′) − Φ(*s*), γ = 0.9. The robot takes a step towards the dock, then a step back.

| Move | Reward | Naive bonus | *F* with the potential |
|---|---|---|---|
| a step closer, distance 9 → 8 | −1 | +3 | 0.9 · (−8) − (−9) = 1.8 |
| a step back, distance 8 → 9 | −1 | 0 | 0.9 · (−9) − (−8) = −0.1 |

The return of the loop is the reward of the first step plus γ times the reward of the second. With the naive bonus: (−1 + 3) + 0.9 · (−1 + 0) = 1.1. With potential shaping: (−1 + 1.8) + 0.9 · (−1 + (−0.1)) = −0.19.
<!-- /generated -->

With a bonus of +3 the loop earns 1.1, so it pays: the robot can drive back and forth and collect bonus after bonus. Without shaping the same loop gives −1 − 0.9 = −1.9, and with the potential −0.19. With γ = 1 the extra terms of the potential cancel to zero over a loop. With γ = 0.9, (1 − γ²) · *d* = 0.19 · 9 = 1.71 of them remains. The loop with the potential still costs something, but much less, and the farther from the dock the less. At distance 10 it comes to −1.9 + 1.9 = 0, and farther away the loop is already in the plus. This is the same effect as the reward for a bump in "γ < 1 and the potential": the best policy does not change, but locally circling starts to look profitable.

### 2. Four reward designs

<!-- generated:reward-designs example=designs_exercise lang=en -->
Map (`R` is the start, `D` the dock, `W` a puddle):

```text
####################
#W.R..............D#
####################
```

The puddle is 2 moves from `R`, and the dock 15. No slip, γ = 1. Each design gives a reward for every move (a bump into a wall too) and adds a penalty for driving into a puddle and a bonus for reaching the dock. The robot follows the best policy from value iteration, and a tie is decided by the order N, E, S, W.

| Design | Move | Puddle | Dock |
|---|---|---|---|
| A | −1 | −10 | 0 |
| B | +1 | −100 | +50 |
| C | 0 | −100 | +100 |
| D | −1 | −100 | 0 |

Returns from `R`:

| Design | Driving to the puddle | Driving to the dock | Bumping into a wall forever | What the robot does |
|---|---|---|---|---|
| A | 2 · (−1) + (−10) = −12 | 15 · (−1) + 0 = −15 | −∞ | drives into the puddle |
| B | 2 · 1 + (−100) = −98 | 15 · 1 + 50 = 65 | +∞ | never arrives: driving in circles earns a reward without end, so the values grow without limit |
| C | 2 · 0 + (−100) = −100 | 15 · 0 + 100 = 100 | 0 | never arrives: a bump into the wall is worth as much as a move towards the dock, because the dock can always be reached later, so the robot puts off arriving forever |
| D | 2 · (−1) + (−100) = −102 | 15 · (−1) + 0 = −15 | −∞ | reaches the dock |
<!-- /generated -->

- **A** gives a puddle only −10. Driving into it costs −12 in total and driving to the dock −15, so the robot chooses the puddle.
- **B** pays +1 for every move, a bump into a wall too. Driving forever is therefore worth infinitely much, and the values grow with every sweep of value iteration. The bonus of +50 at the dock does not change that.
- **C** costs nothing per move. Every way to the dock is worth 100. A bump into the wall is worth 100 too, because it costs nothing and the dock can always be reached later. In a tie N wins, which is the bump, and so in every step. The robot puts off arriving forever, although staying forever earns only 0.
- **D** is time as the cost and a penalty larger than any way in this corridor, so the robot drives to the dock in 15 moves.

## Part B

### The reference reward

```python
def reward(hall, state, next_state) -> float:
    if next_state in hall.map.puddles:
        return -3.0 * len(hall.states) - 1.0
    if next_state == state:
        return -1.0
    if next_state in hall.map.slow:
        return -3.0
    return -1.0
```

Time as the cost (−1 per move and bump, −3 for entering a slow zone) gives properties 1 and 3. Every move costs something, so staying in place is infinitely bad, and the best way is the fastest way.

The penalty for a puddle comes from a bound. A fastest way to the dock never visits the same cell twice, because the loop could be cut out and the robot would arrive sooner. It therefore visits at most as many cells as the hall has, and entering each takes at most 3. The fastest drive from any cell thus takes less than 3 · (the number of cells). A penalty larger than that makes driving into a puddle worse than any drive to the dock, on every hall. The penalty need not be exact. It is enough that it is larger than a bound computed from the hall alone.

Other correct answers:

- [reward_with_infinite_penalty.py](alternatives/reward_with_infinite_penalty.py) gives a puddle −∞. No way is worth −∞, so the robot never chooses a puddle. It is the simplest solution, but −∞ easily breaks computations: in Python 0 · (−∞) is `nan`;
- [reward_scaled.py](alternatives/reward_scaled.py) counts time in half units (−2 and −6) and gives a penalty of −10<sup>9</sup>. Multiplying all rewards by the same positive number does not change the best policy. A penalty of 10<sup>9</sup> is safe only for halls smaller than about 167 million cells (10<sup>9</sup> / 6), so it is a bound too, only a hidden one;
- [reward_with_cheap_bumps.py](alternatives/reward_with_cheap_bumps.py) makes a bump into a wall cost only −0.05. A bump never lies on a fastest way, so the best policy is the same. Value iteration only needs more sweeps, because for a long time bumping into a wall seems cheap;
- you can also compute, for a given hall, the exact longest fastest drive (for example with Dijkstra's algorithm from the dock) and give a penalty 1 larger. That is more precise, but it needs a search.

A penalty of 50 passes the test on the `depot_puddles` map but fails the test on the long corridor. A penalty chosen just to pass all five halls of the tests would still be wrong: the tests are not a proof, and the bound is.

### potential_shaping

The reference solution follows the pseudocode: `after` is 0 when the episode ends and Φ(*s*′) otherwise, and the function returns γ · `after` − Φ(*s*).

## Review questions

### 1. A penalty of 50 on two halls

In the `depot_puddles` hall the longest fastest drive to the dock takes 40, while entering a puddle alone costs 50. The puddle is therefore always worse. In the long corridor the dock is 80 moves from the start and the puddle 2, so driving into it costs 51, less than 80. The penalty must be larger than the longest possible drive in the given hall, and that bound can be computed from the hall alone: 3 · (the number of cells). You can also use −∞, or compute the longest fastest drive for each hall.

A good answer includes:

- the comparison of the penalty with the drive time in both halls;
- a rule that does not depend on a particular hall, for example the bound 3 · (the number of cells) or −∞, with a justification.

### 2. The naive bonus and the potential

The naive bonus of +3 pays for a step closer and takes nothing back for the step away. A loop of two steps gives −1 + 3 − 1 = +1. With γ = 1 driving in circles is therefore worth infinitely much, and with γ = 0.99 more than driving to the dock. The best policy circles, like Randløv and Alstrøm's bicycle. In experiment 3 the robot with the naive bonus does not reach the dock after learning in any of the 5 runs. The potential takes back on the step away exactly what it gave on the step closer. Along every way the extra terms cancel and only −Φ(start) remains, the same for all ways. A loop therefore costs as much as without shaping, and the best policy does not change.

A good answer includes:

- the arithmetic of the loop with the naive bonus (a positive return) and the conclusion that circling is best;
- the cancelling of the extra terms with the potential and the conclusion that no loop gains anything.

### 3. The strength and the limit of shaping

The strength: hints can be added without the risk that they change the goal. Any potential keeps the best policy, and a good potential speeds learning up a lot: the first episode takes about 104 steps instead of about 650, and the first 50 episodes about 3800 steps instead of about 13,800. The limit follows from the same fact. Since shaping does not change the best policy, it cannot fix a badly written reward. If the reward says to drive into the puddle, a robot with shaping learns faster to drive into the puddle. Moreover, the gain depends on the potential: a bad potential can slow learning down, and with γ < 1 it can even stop it.

A good answer includes:

- the strength: safe hints and faster learning, ideally with the numbers of experiment 3;
- the limit: shaping does not correct the goal, and how well it works depends on the potential and on γ.

### 4. The robot that stays with γ = 0.9

With γ = 0.9 a bump into the wall at the start gets (1 − γ) · *d* = 0.1 · 32 = 3.2 from shaping, so with the cost of the move +2.2 per step. Reaching the dock really is better, but only by 0.18: without shaping a drive of 38 moves is worth −9.82 and staying forever −10, and shaping shifts both values by the same amount. Q-learning with ε-greedy choice cannot sense such a difference in a few hundred episodes. It does see at once that a bump earns +2.2 while the other actions are at 0 in the table, so it keeps bumping, and every episode ends at the step limit. Without shaping every bump costs −1, so unknown actions with the value 0 look better and the robot tries them. With γ = 0.99 a bump pays only at a distance above 100, which on the `depot` map is nowhere.

A good answer includes:

- the reward of a bump with shaping (+2.2 at the start) and the small advantage of arriving (0.18);
- the distinction: the guarantee is about the best policy, not about how fast, or whether at all, the robot learns it.

### 5. Parcels per hour

A robot rewarded only for parcels per hour may drive faster than safety allows and collide more often with people or other robots. It may pick easy parcels near the dock and leave the heavy and distant ones. It may block others, skip charging and maintenance, and if the counter can be fooled, for example by picking up and handing over the same parcel, it will do that too. The reward should be set by people who know the whole goal: management together with engineers, those responsible for safety, and the hall's workers. It must include constraints, for example safety and serving every order, and it must be checked on situations nobody foresaw. The company that deployed the system answers for the effects, that is, those who set the goal, tested it and decided to use it. The robot bears no responsibility, because it did exactly what it was rewarded for.

A good answer includes:

- at least two concrete unintended behaviours, one of them about safety or people;
- who sets the reward and who answers for the effects: the people who set the goal and deployed the system, not the robot.

## Measurements from the notebook

The reference version, on the same computer as for the previous lessons.

| Measurement | Result |
|---|---|
| Experiment 1, `depot_puddles`, fixed penalty 10 / 20 / 30 / 50 / 60 | cells that drive into the puddle: 58 / 35 / 10 / 0 / 0 of 150; all the others reach the dock by the fastest way |
| Experiment 2, `depot_puddles` | the reference reward and the penalty of 50: 150 cells reach the dock by the fastest way; from `R` 38 units of time |
| Experiment 2, the corridor (puddle 2 moves from `R`, dock 80) | the reference reward: 81 cells arrive; the penalty of 50: 16 cells drive into the puddle, 65 arrive |
| Experiment 3, `depot`, γ = 0.99, 300 episodes, 5 seeds, limit 1000 steps: first episode / first 50 episodes (medians) / arrival after learning | no shaping: 647 / 13,845 / 5 of 5; potential: 104 / 3837 / 5 of 5; naive bonus +3: 104 / 21,964 / 0 of 5 |
| Experiment 4, γ = 0.9, 3 seeds, limit 500 steps | no shaping: arrival 3 of 3, the last 50 episodes about 43 steps each; with the potential: 0 of 3, every episode ends at the limit |
| Experiment 4, the reward of a bump, −1 + *F* (γ = 0.9 / 0.99) | distance 5: −0.50 / −0.95; 10: 0.00 / −0.90; 20: +1.00 / −0.80; 32: +2.20 / −0.68 |
| Experiment 5, Φ = −2 · distance, γ = 0.99 | the first 50 episodes 2120 steps (median), arrival 5 of 5 |
| Outside the notebook: γ = 0.99, 10 seeds, limit 2000 steps, arrival after learning | no shaping 10 of 10, potential 10 of 10, naive bonus +3 0 of 10; with γ = 0.9 the potential 0 of 10, no shaping 10 of 10 |
| Running time of the notebook | about 15 s per language version |
