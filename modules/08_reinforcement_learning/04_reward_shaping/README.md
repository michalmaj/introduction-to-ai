**English** | [Polski](README.pl.md)

# Lesson 8.4 — Reward shaping and unintended behaviour

**Optional** · Prerequisites: 8.2 MDPs and Q-learning (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- explain why a reward is a specification of the goal, and why the agent optimizes what is written rather than what we meant;
- design a reward for a goal described by properties, and check it on halls you do not know;
- recognize the usual traps: a penalty that is too cheap, a reward that does not make the robot hurry, and a bonus that makes driving in circles pay;
- implement potential-based reward shaping and explain why it does not change the best policy;
- judge who sets the reward and who answers for the effects of the agent's behaviour.

## The problem

The warehouse manager wants the robot in the hall with puddles to reach the dock as fast as possible and never to drive into a puddle. An engineer has to write this goal down as a reward. In lesson 8.2 the reward was given: −1 per move and −50 for a puddle. But how do we know that 50 is enough? In the `depot_puddles` hall it is. In a long corridor where a puddle is two moves from the start and the dock 80 moves away, a robot with a penalty of 50 drives into the puddle, because that is cheaper for it. The robot does nothing wrong. It maximizes exactly what it was given.

There is a second difficulty. When the reward only says what a move costs, the robot wanders at the start of learning before it reaches the dock for the first time. We could give it hints, for example a reward for getting closer to the dock. But how do we do that without changing what the robot is supposed to learn?

## Intuition

A reward is like a contract with a very literal contractor. The contractor does not know our intentions, only the contract, and does everything the contract rewards, including things its author never thought of. If a puddle costs 50 and the way to the dock costs 80, the contract says plainly that the puddle is better. If every move towards the dock earns a bonus and a move away costs nothing extra, the contract pays for circling.

A good reward therefore has two features. The best behaviour according to the reward is the behaviour we really want, on every hall, not only on the one where we checked it. And hints that speed up learning must not change what is best.

## A reward as a specification of the goal

An agent that learns by reinforcement gets no description of the goal, only numbers. For it, the goal is nothing but maximizing the return. When the reward leaves out something important or can be earned by a shortcut, the agent finds the shortcut. Such behaviour is called **specification gaming**. Some well-known examples:

- **The bicycle.** Randløv and Alstrøm (1998) trained an agent to ride a bicycle to a goal. It got a reward for every stretch of the ride that brought it closer to the goal, but no penalty for moving away. The agent learned to ride in circles, because on half of every circle it got closer to the goal.
- **The boat in CoastRunners.** Amodei and Clark (2016) described an agent in a boat racing game, rewarded with the game's points. Instead of finishing the race, the agent circled in one lagoon and collected bonuses that kept reappearing. It scored more points than human players, although it caught fire, crashed and went the wrong way.
- **The 4 × 3 world of the optional lesson 8.3.** With a reward of −2 per step the agent drives straight into the −1 exit. A quick end is better for it than a long way to +1.

The same trap catches people and institutions. Goodhart's law, as Marilyn Strathern put it, says: when a measure becomes a target, it ceases to be a good measure.

## The hall's goal as properties

The manager's goal can be written as three properties of the best policy, without slip and with γ = 1. From every cell the robot:

1. reaches the dock;
2. never drives into a puddle;
3. arrives in the shortest time. A move and a bump into a wall take 1, entering a slow zone takes 3, as in module 2.

The reward must give the best policy these properties on **every** hall. Time as a cost takes care of properties 1 and 3: when every move costs as much as it takes, the best policy is the fastest drive, and staying in place costs without end. The puddle is harder.

**The trap of a fixed penalty.** The penalty for a puddle must be larger than the cost of the way to the dock. On one hall it is easy to choose, but the same number on another hall may not be enough. In the `depot_puddles` hall (the `depot` map of module 2 with two puddles at the left wall), with a reward of −1 per move, −3 for entering a slow zone and a fixed penalty for a puddle, the best plan ends in the puddle from this many of the 150 cells:

| Penalty for a puddle | 10 | 20 | 30 | 50 | 60 |
|---|---|---|---|---|---|
| Cells from which the robot drives into the puddle | 58 | 35 | 10 | 0 | 0 |

A penalty of 50 looks safe, but only because in this hall no drive to the dock takes longer than 40. In a long corridor with a puddle near the start the same penalty is too cheap. The penalty must therefore depend on the hall: it must be larger than the longest possible time of a fastest drive in that hall. How to bound that from what you know about the hall is for you to decide in the task.

## Sparse and dense rewards

A **sparse** reward appears only in a few places, for example in the dock. A reward of −1 per move does not tell the robot which way to go either: every move costs the same until the robot reaches the dock and starts learning from it. In lesson 8.2 the first episode on the `depot` map took hundreds of steps. A **dense** reward gives a hint at every step, for example a bonus for getting closer to the dock. It learns faster, but it is easy to get wrong, as in the bicycle example.

## Potential-based shaping

Ng, Harada and Russell (1999) showed how to add hints without changing the best policy. We choose a **potential** Φ(*s*): a number for every state that says how good it is to be there. To the reward of every transition from *s* to *s*′ we add

$$F(s, s') = \gamma\, \Phi(s') - \Phi(s),$$

and when the transition ends the episode, Φ(*s*′) counts as 0. Such **potential-based shaping** never changes the best policy, whatever potential we choose.

Why? Add up the extra terms along a whole episode *s*<sub>0</sub>, *s*<sub>1</sub>, …, *s*<sub>*T*</sub>. With γ = 1 consecutive terms cancel: Φ(*s*<sub>1</sub>) − Φ(*s*<sub>0</sub>) + Φ(*s*<sub>2</sub>) − Φ(*s*<sub>1</sub>) + … Only Φ(*s*<sub>*T*</sub>) − Φ(*s*<sub>0</sub>) remains, that is −Φ(*s*<sub>0</sub>), because the terminal state counts as 0. With γ < 1 the terms cancel in the same way, only with powers of γ. Every way from the state *s* therefore gets the same extra −Φ(*s*). The values of all actions in *s* shift by the same amount, so the best action does not change. The new values are *V*(*s*) − Φ(*s*).

A loop shows it best: a step towards the dock and a step back.

<!-- generated:loop-return example=loop_worked lang=en -->
The robot is 6 moves from the dock (in Manhattan distance). Every move earns −1. The naive bonus adds +2 for a move that brings the robot closer to the dock. The potential is Φ(*s*) = −(the distance from *s* to the dock), and shaping adds *F* = γ · Φ(*s*′) − Φ(*s*), γ = 1. The robot takes a step towards the dock, then a step back.

| Move | Reward | Naive bonus | *F* with the potential |
|---|---|---|---|
| a step closer, distance 6 → 5 | −1 | +2 | 1 · (−5) − (−6) = 1 |
| a step back, distance 5 → 6 | −1 | 0 | 1 · (−6) − (−5) = −1 |

The return of the loop is the reward of the first step plus γ times the reward of the second. With the naive bonus: (−1 + 2) + (−1 + 0) = 0. With potential shaping: (−1 + 1) + (−1 + (−1)) = −2.
<!-- /generated -->

The naive bonus pays for a step closer but takes nothing back for the step away. When the bonus is larger than the cost of two moves, circling pays and the robot does what Randløv and Alstrøm's bicycle did. With γ = 1 potential-based shaping takes back on the way back exactly what it gave on the way closer, so a loop costs as much as without shaping.

**A potential from a heuristic.** A good potential is minus the heuristic of lesson 2.4: Φ(*s*) = −(the Manhattan distance from *s* to the dock). With γ = 1 a move towards the dock then gets +1 and a move away −1. Together with the cost of the move, −1, a step in the right direction costs 0 and a step in the wrong one 2. This is the same arithmetic as in A*, which adds the change of the heuristic to the cost of the route. The robot is pulled towards the dock from the start of learning, and the best policy stays the same.

## γ < 1 and the potential

Ng, Harada and Russell's guarantee is about the best policy, not about how fast the robot learns it. With γ < 1 a bump into a wall in the cell *s* gets the extra γ · Φ(*s*) − Φ(*s*) = (1 − γ) · *d*, where *d* is the distance from the dock. The reward of a bump is therefore −1 + (1 − γ) · *d*, which is positive when *d* > 1 / (1 − γ). With γ = 0.9 this happens in every cell whose Manhattan distance from the dock is above 10. At the start of the `depot` map (*d* = 32) a bump into the wall earns +2.2 per step.

The best policy still drives to the dock, because the shaped values are just *V* − Φ. The trouble is that with γ = 0.9 reaching a dock 38 moves away is worth −9.82, and staying forever −10. The advantage is only 0.18. A robot learning with Q-learning cannot sense such a difference in a few hundred episodes. Locally, however, it sees that staying at the wall pays +2.2 per step, and it stays. The same goes for loops: with γ < 1 a step closer and a step back together get (1 − γ²) · *d* from shaping, not 0, so far from the dock circling may look profitable too. With γ = 0.99 a bump pays only at a distance above 100, which on the `depot` map is nowhere. That is why the shaping experiments of this lesson use γ = 0.99, and experiment 4 shows what happens with γ = 0.9.

## Who sets the reward

A reward does not come from nature. People set it: the manager who says what they want, and the engineer who turns it into numbers. Every number is a decision about priorities. How many moves is the risk of a short circuit worth? Should the robot avoid people if that makes the way longer? When an agent does something unintended, there is no point in blaming the agent. Those who set the goal, tested it too little and deployed the system answer for the effects. [Lesson 9.2](../../09_modern_ai/02_limits_and_responsibility/README.md) comes back to these questions.

## Pseudocode

```text
function POTENTIAL-SHAPING(Φ, s, s′, done, γ) returns a number
    if done then after ← 0                                ▷ nothing follows the end
    else after ← Φ(s′)
    return γ × after − Φ(s)

function REWARD(hall, s, s′) returns a number                 ▷ s′ = s: a bump into a wall
    ▷ your design: on every hall without slip, with γ = 1, the best policy for it
    ▷   - reaches the dock from every cell,
    ▷   - never drives into a puddle,
    ▷   - arrives in the shortest time (a move or a bump: 1; entering a slow zone: 3)
```

## Trace it by hand

One worked example is in the text above: a loop with a naive bonus of +2 and with potential-based shaping. The second worked example is three reward designs in a short corridor:

<!-- generated:reward-designs example=designs_worked lang=en -->
Map (`R` is the start, `D` the dock, `W` a puddle):

```text
############
#W..R.....D#
############
```

The puddle is 3 moves from `R`, and the dock 6. No slip, γ = 1. Each design gives a reward for every move (a bump into a wall too) and adds a penalty for driving into a puddle and a bonus for reaching the dock. The robot follows the best policy from value iteration, and a tie is decided by the order N, E, S, W.

| Design | Move | Puddle | Dock |
|---|---|---|---|
| X | −1 | −2 | 0 |
| Y | +1 | −10 | +10 |
| Z | −1 | −20 | 0 |

Returns from `R`:

| Design | Driving to the puddle | Driving to the dock | Bumping into a wall forever | What the robot does |
|---|---|---|---|---|
| X | 3 · (−1) + (−2) = −5 | 6 · (−1) + 0 = −6 | −∞ | drives into the puddle |
| Y | 3 · 1 + (−10) = −7 | 6 · 1 + 10 = 16 | +∞ | never arrives: driving in circles earns a reward without end, so the values grow without limit |
| Z | 3 · (−1) + (−20) = −23 | 6 · (−1) + 0 = −6 | −∞ | reaches the dock |
<!-- /generated -->

### Your turn

**1. A loop with γ = 0.9.** A loop with another bonus and from another distance, this time with discounting:

<!-- generated:loop-return example=loop_exercise lang=en show=inputs -->
The robot is 9 moves from the dock (in Manhattan distance). Every move earns −1. The naive bonus adds +3 for a move that brings the robot closer to the dock. The potential is Φ(*s*) = −(the distance from *s* to the dock), and shaping adds *F* = γ · Φ(*s*′) − Φ(*s*), γ = 0.9. The robot takes a step towards the dock, then a step back.
<!-- /generated -->

**2. Four reward designs.**

<!-- generated:reward-designs example=designs_exercise lang=en show=inputs -->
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
<!-- /generated -->

Fill in `task.py`:

- `LOOP_NAIVE`: the return of the loop in item 1 with the naive bonus;
- `LOOP_POTENTIAL`: the return of that loop with potential-based shaping;
- `INTO_PUDDLE`: the letter of the design in item 2 whose robot drives from `R` into the puddle;
- `NEVER_ARRIVES`: the letters of the designs whose robot never reaches the dock, as a tuple.

## Properties

| | Potential-based shaping |
|---|---|
| What it adds | γ · Φ(*s*′) − Φ(*s*) to the reward of every transition; at the end of an episode Φ(*s*′) = 0 |
| Guarantee | the same best policy for every potential; the new values are *V* − Φ |
| What it gives | faster learning, when the potential hints where it is good to be |
| What it does not give | it does not fix a badly written goal; with γ < 1 it may slow learning down |
| A good potential | minus a heuristic from search, for example the distance to the goal |

### Limitations

- **Shaping does not fix a badly written goal.** The best policy does not change, so if the reward does not express what we want, the potential will not correct it.
- **The guarantee concerns the best policy, not the speed of learning.** A bad potential, and with γ < 1 even a good one, can slow learning down.
- **The potential has to be designed.** A good potential is usually minus a heuristic from search, and for a new problem one has to be found.
- **Checking a reward is never complete.** We check it in the situations we foresaw. The agent can find a shortcut in one that nobody checked.

## Common mistakes

1. **A fixed penalty.** `reward` gives a puddle a fixed penalty, for example 50. On one hall it is enough, but in a long corridor with a puddle near the start the robot drives into it, because that is cheaper than the way to the dock.
2. **Nothing makes the robot hurry.** `reward` gives 0 per move and a bonus only for the dock. With γ = 1 a bump into the wall is worth as much as a move towards the dock, because the dock can always be reached later. The robot may therefore put off arriving forever.
3. **Moves instead of time.** `reward` gives −1 for every move, entering a slow zone too. The robot then takes the fewest moves rather than the shortest time.
4. **Shaping without γ.** `potential_shaping` computes Φ(*s*′) − Φ(*s*) without γ. With γ < 1 the extra terms then do not cancel along a way, and the best policy may change.
5. **A potential after the end.** `potential_shaping` uses Φ(*s*′) also when the episode ends. The dock and a puddle start to differ by something that is not in the reward.
6. **A bonus without a refund.** `potential_shaping` gives a bonus for a move to a state with a higher potential but takes nothing back for the move back. Loops start to pay, as for the bicycle.
7. **A bound without slow zones.** `reward` computes the penalty for a puddle from the size of the hall, but as if every move took 1. In a hall where the way to the dock leads through many slow zones, the fastest drive takes longer than such a bound assumes, and the robot chooses the puddle.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants of "Your turn" in `task.py`. Round numbers to three decimal places and write them with a decimal point. Write a design as its letter in quotes, and several designs as a tuple of such letters. The tests compare the letters exactly, and the numbers within 0.002.

### Part B: implementation

Implement two functions in `task.py`:

- `reward(hall, state, next_state)`: the reward for the move from `state` to `next_state`, following the goal in "The hall's goal as properties". `next_state == state` means a bump into a wall;
- `potential_shaping(potential, state, next_state, done, gamma)`: the extra term *F* following the pseudocode. `potential` is a function that returns a number for a state.

The hall has the sets of cells `hall.map.puddles` (puddles) and `hall.map.slow` (slow zones), the cell `hall.dock`, and the list of the cells the robot may stand on, `hall.states`. A cell is a tuple (row, column). Beyond that, anything goes in the reward, −∞ included.

The tests check the reward by behaviour, not by its numbers. They build the hall with your reward, compute its best policy with the package's value iteration (γ = 1, no slip, ties in the order N, E, S, W) and drive that policy from every cell:

- `reward` on the `depot_puddles` map: from every cell the robot reaches the dock and does not drive into a puddle;
- `reward` on the `depot_puddles` map and on a hall where the shortest way crosses a slow zone: every drive takes as long as the fastest way;
- `reward` on three halls the lesson does not show (a long corridor, a corridor of slow zones and a hall with puddles in the middle): all three properties;
- if the values keep growing or the robot does not arrive, the test says what went wrong;
- `potential_shaping`: values computed by hand with γ = 1, 0.9 and 0.5, a bump into a wall, the end of an episode and a potential that is not a distance;
- `potential_shaping` keeps the best policy: the shaped values are *V* − Φ in the `strip` hall with slip 0.1 and γ = 0.99 (for two potentials) and on the `depot` map with γ = 1.

`task.py` does not import `introai.reinforcement.rewards`, `introai.reinforcement.planning` or the package's `reference` modules.

### How to check

From the repository root:

```bash
uv run pytest modules/08_reinforcement_learning/04_reward_shaping
```

Start with `potential_shaping`, then design `reward`.

### Acceptance criteria

- All the lesson's tests pass.
- You can justify why your penalty for a puddle works on every hall, not only on the maps of the tests.
- You can explain why potential-based shaping does not change the best policy.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **Intentions.** The tests check behaviour on five halls. A reward fitted to those halls, for example a penalty chosen to be just enough, passes the tests and fails on another hall. That is why the acceptance criteria ask for a justification.
- **Halls with slip.** The goal is defined without slip. With slip "never drives into a puddle" may be impossible: next to water every move carries a risk, so risk and time would have to be weighed, and that is a different goal.
- **Very cheap bumps.** A reward in which a bump into a wall costs hundreds of times less than a move gives a good policy, but value iteration then needs a huge number of sweeps. The tests stop it after 20,000 sweeps and say why.
- **How fast learning with shaping is.** The tests check that shaping does not change the best policy. How it speeds up learning is what the experiments are for.
- **Understanding.** Passing tests do not prove that you can explain why a fixed penalty is a trap or who answers for the goal.
- **Ways around the import ban.** The test detects a plain import from the package, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. A penalty that is too cheap on the `depot_puddles` map: the number of cells from which the robot drives into the puddle, and the arrows with a penalty of 20.
2. Your reward on the `depot_puddles` map and in the long corridor: arrows and drive times.
3. Shaping in Q-learning with γ = 0.99: no shaping, your `potential_shaping` and the naive bonus. The steps in the first episode and in the first 50 episodes, and whether the robot reaches the dock after learning.
4. γ = 0.9 with the potential: does the robot arrive, and what does a bump into a wall earn depending on the distance from the dock.
5. Your turn: your own potential.

## Review questions

1. Why is a penalty of 50 for a puddle enough on the `depot_puddles` map but not in the long corridor? How do you choose a penalty that works on every hall?
2. Why does a robot with a naive bonus for getting closer to the dock drive in circles, while a robot with potential-based shaping does not?
3. Potential-based shaping speeds up learning but does not change the best policy. Why is that both its strength and its limit?
4. With γ = 0.9 a robot with the potential Φ = −distance stays at a wall instead of driving to the dock. Why, if the best policy with shaping is the same as without it?
5. A warehouse rewards its robots for the number of parcels delivered per hour. What could go wrong? Who should set such a reward, and who answers for its effects?

## If you get stuck

<details>
<summary>Hint 1: potential_shaping</summary>

First set `after`: 0.0 when `done` is true, otherwise `potential(next_state)`. Return `gamma * after - potential(state)`.

</details>

<details>
<summary>Hint 2: reward, time</summary>

Start with time as a cost: a bump into a wall (`next_state == state`) gives −1, entering a cell of `hall.map.slow` gives −3, and any other move −1. Such a reward already has properties 1 and 3 on halls without puddles.

</details>

<details>
<summary>Hint 3: reward, the puddle</summary>

A fastest way to the dock never visits the same cell twice. How many cells can it visit at most, then, and how much can each of them cost at most? The penalty for a puddle must be larger than that bound, and everything you need for it is in `hall`.

</details>

## What to remember

- A reward is a specification of the goal. The agent optimizes what is written, not what we meant, and finds every shortcut the reward leaves open.
- It pays to write the goal as properties of behaviour and to check the reward on situations its designer did not foresee. A fixed penalty that works on one hall may be too cheap on another.
- Potential-based shaping, γ · Φ(*s*′) − Φ(*s*), speeds up learning and does not change the best policy, because the extra terms cancel along every way. A naive bonus without a refund can make driving in circles pay.
- The guarantee is about the best policy, not about the speed of learning. With γ < 1 a potential can make staying in place look locally profitable.
- People set the reward, and they answer for the behaviour it causes.

## What next

- After your own attempt, compare your work with the solution and the answers in [solutions/08_reinforcement_learning/04_reward_shaping/](../../../solutions/08_reinforcement_learning/04_reward_shaping/).
- This is the last lesson of module 8. [Module 9](../../09_modern_ai/README.md) is about modern AI and responsibility: the question of who sets a system's goal and who answers for its effects comes back there in full.

## References

- A. Y. Ng, D. Harada, S. Russell, "Policy invariance under reward transformations: theory and application to reward shaping", *Proceedings of the 16th International Conference on Machine Learning*, 1999, pp. 278–287.
- J. Randløv, P. Alstrøm, "Learning to drive a bicycle using reinforcement learning and shaping", *Proceedings of the 15th International Conference on Machine Learning*, 1998, pp. 463–471.
- D. Amodei, J. Clark, "Faulty reward functions in the wild", OpenAI blog, 2016.
- D. Amodei et al., "Concrete problems in AI safety", arXiv:1606.06565, 2016.
- M. Strathern, "'Improving ratings': audit in the British University system", *European Review* 5(3), 1997, pp. 305–321.
- R. S. Sutton, A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed., MIT Press, 2018, section 17.4 (designing reward signals).
- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, chapter 22 (reinforcement learning).
