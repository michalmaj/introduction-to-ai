**English** | [Polski](README.pl.md)

# Lesson 8.2 — MDPs and Q-learning

**Core** · Prerequisites: 8.1 Exploration and exploitation: multi-armed bandits (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- describe a Markov decision process (MDP): states, actions, a transition model, rewards and a discount factor;
- compute the return of an episode and explain what a policy, the value of a state and the value of an action are;
- implement Q-learning, in which a robot learns to reach the dock in a slippery hall from rewards alone;
- compare Q-learning with A* of module 2: when knowing the model wins, and when the model's assumptions fail;
- recognize when a state lacks the Markov property, and why learning then fails.

## The problem

After cleaning, the floor of one of the warehouse halls is slippery, and puddles stand along the wall by the dock. The robot chooses a direction, but it does not always go where it wants. Sometimes it slides sideways. Driving into a puddle risks a short circuit: the robot stops and has to be towed to the service, which costs as much as 50 moves. The shortest way to the dock runs right next to the puddles.

A* of module 2 would find that shortest way, but it assumes the robot goes exactly where it wants. The robot does not know the map of the puddles either, nor how slippery it is. It can, however, drive in a simulator of the hall, where after every move it gets a reward: −1 for a move and −50 for a short circuit. Can it learn from rewards alone to drive better than A*?

## Intuition

In lesson 8.1 the robot made one decision at a time, and the decision did not change the situation. In lesson 6.3 it also decided once. In the hall every move changes the place where the robot makes its next decision, and the value of a move depends on what can be done afterwards. A move towards the dock right by the water is good only if the next moves do not end in a short circuit.

Agent and environment look the same as in lesson 1.2: the agent chooses an action, and the environment answers with a new state. Now it answers with a reward too. The agent gets no instructions on which way to drive. It only has to add up rewards and learn to choose actions so that this sum is as large as possible.

## The Markov decision process

Formally such a world is a **Markov decision process** (MDP). It consists of:

- **states** *s*: in the hall, the state is the cell the robot stands on;
- **actions** *a*: the moves N, E, S, W;
- **a transition model** *P*(*s*′ | *s*, *a*): the probabilities that action *a* in state *s* leads to state *s*′;
- **rewards** *R*(*s*, *a*, *s*′): in the hall −1 for a move, −3 for entering a slow zone of module 2, −50 for driving into a puddle;
- **a discount factor** γ between 0 and 1: more on it below.

With slip *p* the robot moves in the chosen direction with probability 1 − 2*p*, and to each of the two perpendicular sides with probability *p*. With *p* = 0.1 this is the 0.8 / 0.1 / 0.1 distribution of the 4 × 3 world of the AIMA textbook. A move into a wall leaves the robot in place and costs 1. The dock and the puddles are **terminal states**: there an episode, one trip, ends.

## Policy, return and value

A **policy** π says which action the agent chooses in each state: π(*s*) = *a*. In the hall a policy is an arrow in every cell. That is more than a route from A*: a route says what to do on one way, a policy also in every cell the robot may slide onto.

The **return** of an episode is the sum of rewards in which the reward after *t* steps is multiplied by γ<sup>*t*</sup>:

$$G = r_0 + \gamma\, r_1 + \gamma^2 r_2 + \dots = \sum_{t} \gamma^t r_t.$$

<!-- generated:return-table example=return_worked lang=en -->
Rewards in successive steps of an episode: −1, −1, −3, −1. Discount factors: γ = 1 and γ = 0.9.

| Step *t* | Reward *r*ₜ | γᵗ, γ = 0.9 | γᵗ · *r*ₜ |
|---|---|---|---|
| 0 | −1 | 1 | −1 |
| 1 | −1 | 0.9 | −0.9 |
| 2 | −3 | 0.81 | −2.43 |
| 3 | −1 | 0.729 | −0.729 |

The return is the sum of these terms: with γ = 1, *G* = −1 − 1 − 3 − 1 = −6; with γ = 0.9, *G* = −1 − 0.9 − 2.43 − 0.729 = −5.059.
<!-- /generated -->

With γ = 1 the return is the plain sum of rewards, and in the hall it is minus the cost of the trip. With γ < 1 distant rewards count less, and the return is finite even when the agent acts forever. In the tasks of driving to the dock we take γ = 1, because every trip ends: at the dock, in a puddle or after the step limit. Lesson 8.4 comes back to γ < 1.

The **value of a state** *V*<sup>π</sup>(*s*) is the expected return when the agent starts in *s* and follows π. The **value of an action** *Q*<sup>π</sup>(*s*, *a*) is the expected return when the agent chooses *a* in *s* and then follows π. The best possible value of an action, *Q*\*(*s*, *a*), satisfies the **Bellman equation**:

$$Q^*(s, a) = \sum_{s'} P(s' \mid s, a)\,\Bigl[R(s, a, s') + \gamma \max_{a'} Q^*(s', a')\Bigr].$$

In words: the value of an action is the expected reward for this move plus the value of the best way to go on from wherever the robot lands. In a terminal state there is no going on, so that term is 0. When the agent knows *Q*\*, the best policy is simple: in each state choose the action with the largest *Q*\*(*s*, *a*). We call such a policy **greedy** with respect to *Q*.

## The Markov property

The transition model depends only on the current state and action, not on how the agent got to the state. This is the **Markov property**: the state holds everything that matters for the future. In the hall the cell is enough, because the slip and the puddles do not depend on earlier moves.

It is not always this easy. In the parcel world of lesson 1.2 the robot's cell alone does not say which parcels it has already collected. On the same cell the robot should sometimes go for a parcel and sometimes on to the next one, because that one is gone. The state must then hold the cell and the set of parcels still lying. This is again a question of representation, as in module 2. Experiment 4 shows what happens when a state lacks the Markov property.

## Q-learning

If the robot knew the transition model, it could compute *Q*\* from the Bellman equation. That is what value iteration does in the optional lesson 8.3. The robot in the hall does not know the model. **Q-learning** (Watkins, 1989) learns *Q*\* directly from experience. The robot keeps a table of values *Q*(*s*, *a*). After each step in which it did *a* in *s*, got *r* and arrived in *s*′, it corrects one cell:

$$\text{target} = r + \gamma \max_{a'} Q(s', a'), \qquad Q(s, a) \leftarrow Q(s, a) + \alpha\,\bigl(\text{target} - Q(s, a)\bigr).$$

When the episode ended in *s*′, the target is just *r*. This is the same pattern as in lesson 8.1: new = old + step · (target − old). This time, however, the target is not the reward alone. It is the reward plus what the robot currently thinks about the way ahead. Q-learning thus corrects one estimate with the help of other estimates. This method is called **temporal-difference learning**. One transition changes one cell of the table, but over time good and bad news spread from the dock and the puddles across the whole hall.

<!-- generated:q-update example=q_update_worked lang=en -->
The robot in state *s* chose action N; the table has *Q*(*s*, N) = −4. The values of the next state *s*′: N: −3, E: −2.5, S: −5, W: −4. Learning rate α = 0.5. Discount factor γ = 1.

The target is *r* + γ · max *Q*(*s*′, ·), or just *r* when the episode is over. The new value is *Q*(*s*, *a*) + α · (target − *Q*(*s*, *a*)).

| Transition | Reward *r* | Episode over? | max *Q*(*s*′, ·) | Target | Difference | New *Q*(*s*, N) |
|---|---|---|---|---|---|---|
| 1 | −1 | no | −2.5 | −1 + 1 · (−2.5) = −3.5 | −3.5 − (−4) = 0.5 | −4 + 0.5 · 0.5 = −3.75 |
| 2 | −50 | yes | does not count | −50 | −50 − (−4) = −46 | −4 + 0.5 · (−46) = −27 |
<!-- /generated -->

The robot also has to choose actions while learning. It chooses them ε-greedily, as in lesson 8.1: with probability ε it draws an action, and otherwise it takes the greedy action of the current table. Missing entries of the table count as 0. In the hall every true value is negative, so zero is an **optimistic initial value** from lesson 8.1. An unknown action looks better than every tried one, so the robot tries new moves by itself, even with ε = 0.

Watkins and Dayan (1992) proved that Q-learning converges to *Q*\* if every pair (state, action) is tried infinitely often and the step α shrinks suitably. In practice a small constant step and enough episodes usually do. Interestingly, the robot learns the value of the best behaviour, although it sometimes explores itself. That is why Q-learning is called an **off-policy** method. The related method SARSA learns the value of what the robot actually does, exploration included. In this lesson we only name it.

At the end of learning the robot's policy is the greedy action in every cell:

<!-- generated:policy-grid example=policy_worked lang=en -->
Map (`R` is the start, `D` the dock):

```text
####
#R.#
#.D#
####
```

*Q*-values after learning:

| Cell | N | E | S | W | Greedy action |
|---|---|---|---|---|---|
| (1, 1) | −2.2 | −2 | −2 | −2.3 | E |
| (1, 2) | −2.1 | −2 | −1 | −2.2 | S |
| (2, 1) | −2 | −1 | −2.1 | −2.1 | E |

In cell (1, 1) E and S tie: we take E, because it comes first in the order N, E, S, W.

The greedy policy on the map:

```text
####
#→↓#
#→D#
####
```
<!-- /generated -->

## Pseudocode

```text
function GREEDY-ACTION(Q, s, actions) returns an action
    return the action a in actions with the highest Q[s, a]   ▷ missing entries are 0;
                                                              ▷ a tie: the first in actions

function Q-UPDATE(Q, s, a, r, s′, done, α, γ, actions) returns a number
    if done then target ← r
    else target ← r + γ × max over a′ in actions of Q[s′, a′]
    return Q[s, a] + α × (target − Q[s, a])                    ▷ Q itself is not changed

function Q-LEARNING(env, episodes, α, γ, ε, rng, max-steps) returns Q, totals
    Q ← an empty table; totals ← an empty list
    repeat episodes times
        s ← env.reset(); total ← 0
        repeat at most max-steps times
            if rng.random() < ε then a ← rng.choice(env.actions)
            else a ← GREEDY-ACTION(Q, s, env.actions)
            s′, r, done ← env.step(a, rng)
            Q[s, a] ← Q-UPDATE(Q, s, a, r, s′, done, α, γ, env.actions)
            total ← total + r                                 ▷ a plain sum, no discounting
            s ← s′
            if done then stop this episode
        append total to totals
    return Q, totals
```

An episode cut off after `max-steps` steps did not end in a terminal state, so its last update still uses the value of the next state.

## Q-learning against A*

| | A* (module 2) | Q-learning |
|---|---|---|
| What it knows about the world | the map and the effects of moves | nothing: only rewards from its own trips |
| What it gives | one route from the start | a policy for every cell |
| Cost | expanded nodes, no driving | thousands of steps of experience |
| A world without slip | optimal, very fast | the same route, but much more expensive |
| A world with slip | assumes there is none | learns to drive away from the water |

A* is not "worse". It is optimal for the model it assumes. When the model is good, knowledge beats experience: on the map `depot` A* expands 124 nodes, while Q-learning needs tens of thousands of steps to arrive at the same route. When the model is wrong, A* plans a route that cannot be driven the way it assumes. Q-learning assumes nothing, which is why it copes with the slip although nobody told it about it.

Thousands of steps of experience are also the reason robots are trained in a simulator, not in a real hall. Every short circuit in a simulator costs only a number. The simulator must be faithful, though. A robot trained in a simulator without puddles will not avoid them in the real hall.

## Limitations

- **The table grows with the states.** The hall has 30 states, but the parcel world with six parcels has about 7000, and the number doubles with each parcel. This is the same explosion of the state space as in lesson 2.5.
- **Rarely visited states.** The table learns only where the robot goes. In cells it rarely reaches, the policy may be bad even when it is good on the usual way.
- **Deep reinforcement learning.** Large problems replace the table with a neural network of lesson 7.3, which approximates *Q*(*s*, *a*) for states not seen in learning (DQN, Mnih et al., 2015). AlphaGo combines such networks with the tree search of lesson 3.8. Neuroevolution of lesson 7.7 is yet another way. This course discusses them only in words.
- **A reward is a specification.** The robot optimizes exactly what it is given, not what we wanted. The optional lesson 8.4 shows what happens when the reward is badly chosen.

## Trace it by hand

The worked examples are in the text above: the return of an episode, one Q-learning update and a greedy policy from a *Q*-table.

### Your turn

**1. A return.** An episode that ends in a puddle:

<!-- generated:return-table example=return_exercise lang=en show=inputs -->
Rewards in successive steps of an episode: −1, −3, −1, −1, −50. Discount factors: γ = 1 and γ = 0.9.
<!-- /generated -->

**2. An update.** Two possible transitions from the same state and the same table: an ordinary move and a slide into a puddle. Compute each separately, from the same value *Q*(*s*, E):

<!-- generated:q-update example=q_update_exercise lang=en show=inputs -->
The robot in state *s* chose action E; the table has *Q*(*s*, E) = −6. The values of the next state *s*′: N: −4.5, E: −5, S: −7, W: −6.5. Learning rate α = 0.5. Discount factor γ = 1.

| Transition | Reward *r* | Episode over? |
|---|---|---|
| 1 | −1 | no |
| 2 | −50 | yes |
<!-- /generated -->

**3. A policy.** A small hall with a puddle and a *Q*-table after learning:

<!-- generated:policy-grid example=policy_exercise lang=en show=inputs -->
Map (`R` is the start, `D` the dock, `W` a puddle):

```text
#####
#R..#
#.WD#
#####
```

*Q*-values after learning:

| Cell | N | E | S | W |
|---|---|---|---|---|
| (1, 1) | −4 | −3.1 | −3.1 | −4.2 |
| (1, 2) | −3.1 | −2 | −27.5 | −4.1 |
| (1, 3) | −2.9 | −2 | −1 | −3 |
| (2, 1) | −4 | −26 | −5.1 | −5 |
<!-- /generated -->

Fill in `task.py`:

- `RETURN_1` and `RETURN_09`: the return of the episode of point 1 with γ = 1 and γ = 0.9;
- `TARGET` and `NEW_Q`: the target and the new value of *Q*(*s*, E) after the ordinary move of point 2;
- `TARGET_SPLASH` and `NEW_Q_SPLASH`: the target and the new value of *Q*(*s*, E) after the slide into the puddle, computed from the same table;
- `POLICY`: the greedy action in each of the four cells of the table of point 3, as a dict {(row, col): action}.

## Properties

| | Tabular Q-learning |
|---|---|
| What it needs | only transitions (*s*, *a*, *r*, *s*′) from its own trips; no model |
| What it gives | a *Q*-table and a greedy policy for every visited state |
| Guarantee | convergence to *Q*\* when every pair (state, action) is tried forever and the step shrinks |
| Cost | many steps of experience; memory: one number per pair (state, action) |
| Exploration | ε-greedy and optimistic initial values |
| Requires | a state with the Markov property |

## Common mistakes

1. **Ties to the last action.** With equal values `greedy_action` chooses the last of the tied actions instead of the first in the order of `actions`.
2. **A future after the end.** `q_update` adds γ · max *Q*(*s*′, ·) even when the episode has ended. A puddle or the dock has no future, and the values stored for that cell should change nothing.
3. **The same action in the next state.** `q_update` takes *Q*(*s*′, *a*), the value of the same action in the next state, instead of the best one. The robot then learns the value of driving in one direction all the time.
4. **The target instead of a step towards it.** `q_update` returns the target and ignores α. In the slippery hall one unlucky transition then replaces everything the robot knew about the cell.
5. **Discounted sums.** `q_learning` returns discounted sums of rewards instead of plain ones. With γ < 1 the learning curves then do not show the cost of a trip.
6. **An episode without a limit.** `q_learning` ends an episode only in a terminal state. A robot that circles or stands by a wall early in learning can drive forever.
7. **The step limit as the end of the world.** `q_learning` passes the end of an episode to `q_update` also when the episode was cut off after `max_steps` steps. Such an episode did not end at the dock or in a puddle, so the robot learns that the cell where it ran out of steps has no future.
8. **Actions written in by hand.** `q_learning` uses the hall's actions N, E, S, W instead of `env.actions`. In the parcel world the robot then never chooses `PICK`.
9. **No exploration.** `q_learning` always takes the greedy action and ignores ε.
10. **Randomness from the `random` module.** Actions are drawn with `random.random` and `random.choice` instead of the methods of `rng`. A run with the same seed then gives something different every time.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants of "Your turn" in `task.py`. Round numbers to three decimal places. Write the policy as a dict, e.g. `{(5, 2): "W", (6, 2): "N"}`. The tests compare the policy exactly and the numbers within 0.002.

### Part B: implementation

Implement three functions in `task.py`, following the pseudocode:

- `greedy_action(q, state, actions)`: the action with the largest value *Q*(*state*, ·). On a tie the first in `actions` wins;
- `q_update(q, state, action, reward, next_state, done, alpha, gamma, actions)`: the new value of *Q*(*state*, *action*) after one step. The function does not store it, it only returns it;
- `q_learning(env, episodes, alpha, gamma, epsilon, rng, max_steps)`: a pair (the *Q*-table, the list of the sums of rewards of successive episodes).

A *Q*-table is a dict {(state, action): value}, and a missing entry counts as 0.0 (`q.get((state, action), 0.0)`). An environment has a tuple of actions `env.actions` and the methods `env.reset()`, which returns the start state, and `env.step(action, rng)`, which returns (next state, reward, whether it ended). The package's hall and the parcel world have exactly this interface. All randomness comes from the `rng` you are given, and `q_learning` passes it on to `env.step` too. No function changes a table it is given.

The tests check:

- `greedy_action`: choosing the highest value (the least negative), missing entries as 0.0, and ties in two different orders of actions;
- `q_update`: the numbers of the worked example, the target after the end of an episode, γ, missing entries, α = 1, and the maximum over the given actions only;
- `q_learning` with ε = 0 on the map `small` after 1, 3 and 10 episodes, with γ = 1 and γ = 0.9: without exploration the run does not depend on the draws, so the table and the sums of rewards must be the same as in the reference version;
- `q_learning` with ε = 0 on the map `small` with a limit of 8 steps: an episode cut off after `max_steps` steps is not an end, so the table must be the same as in the reference version;
- `q_learning` in test environments: exactly `max_steps` steps in a world without an end, one `reset` per episode, the end of an episode after `done`, sums without discounting, the shares of actions with ε = 1 and ε = 0.2, environment actions with other names than N, E, S, W, and that it uses only the `rng` it is given;
- learning: after 400 episodes on the map `small` the greedy route from `R` costs 6, as much as A*'s, and after 1000 episodes in the slippery hall the expected cost of the greedy policy is at most 20, against 32.06 for the A* robot, in at least two of three runs (a correct implementation has an unlucky run about once in a few hundred);
- that the functions do not change the table they are given.

`task.py` does not import `introai.reinforcement.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/08_reinforcement_learning/02_q_learning
```

Start with `greedy_action` and `q_update`, then write `q_learning`.

### Acceptance criteria

- All the lesson's tests pass.
- You can explain why A* beats Q-learning on a map without slip, and loses in the slippery hall.
- You can explain why in the parcel world the cell alone is not enough as a state.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **The exact order of draws with ε > 0.** Two correct implementations may draw in a different order and learn slightly different tables. The tests check them exactly only with ε = 0, and with ε > 0 they check properties: the shares of actions and what the robot learned.
- **The quality of learning in every setting.** The tests check two settings of the parameters. How α, ε and the number of episodes affect learning, you study in the experiments.
- **Rarely visited cells.** The test of the slippery hall rates the expected cost of a trip from the start. Cells the robot hardly ever reaches may have a bad policy.
- **Understanding.** Passing tests do not prove that you can explain how planning with a model differs from learning without one.
- **Getting around the import ban.** The test detects a plain import of `introai.reinforcement.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. Q-learning against A* on maps without slip: the same route, but at what price.
2. The slippery hall: the A* robot, your Q-learning and the best possible policy.
3. The cost of exploration with three values of ε.
4. The parcel world: a state with the parcels against the cell alone, and six parcels on the map `depot`.
5. Your turn: the slip, α, ε and the number of episodes.

## Review questions

1. On the map `depot` A* expands 124 nodes, while Q-learning needs about 27,000 steps to arrive at the same route of cost 38. Why use Q-learning, then? In what situation could the robot not use A*?
2. In the hall with slip 0.1 a robot that plans with A* from every cell has an expected trip cost of 32.06, and the policy from Q-learning 15.32. What exactly does A* assume, and what stops being true here? Which way does the robot drive after learning, and why?
3. With ε = 0.1 the robot pays on average 20.27 per trip in the last 200 learning episodes, while its greedy policy costs 15.32. With ε = 0.2 it pays 24.75. Where does the difference come from? What would it mean if the robot learned in a real hall rather than in a simulator?
4. In the parcel world a robot whose state is the cell alone does not collect a single parcel in 200 steps. A robot whose state also holds the parcels still lying collects all three with the best possible score, 19. Why? What else, apart from the collected parcels, could break the Markov property in a real warehouse?
5. In the hall we take γ = 1 and a step limit. What would change with γ = 0.9 for a dock 38 moves away? Compare the return of reaching it (38 rewards of −1) with the return of driving forever (infinitely many rewards of −1).

## If you get stuck

<details>
<summary>Hint 1: greedy_action</summary>

Start with `best = actions[0]`. For each further action, compare `q.get((state, action), 0.0)` with `q.get((state, best), 0.0)` and change `best` only when the new value is strictly larger. On a tie the earlier action then stays.

</details>

<details>
<summary>Hint 2: q_update</summary>

`old = q.get((state, action), 0.0)`. When `done`, the target is `reward`. Otherwise the target is `reward + gamma * max(q.get((next_state, a), 0.0) for a in actions)`. Return `old + alpha * (target - old)`, and store nothing in `q`.

</details>

<details>
<summary>Hint 3: q_learning</summary>

Start with `q = {}` and `totals = []`. An episode: `state = env.reset()`, `total = 0.0`, then a loop `for _ in range(max_steps):`. In the loop choose the action (`rng.random() < epsilon`, and then `rng.choice(env.actions)`, otherwise `greedy_action`), take the step `next_state, reward, done = env.step(action, rng)`, store `q[(state, action)] = q_update(...)`, add `reward` to `total`, set `state = next_state`, and break out of the loop when `done`. After the loop, append `total` to `totals`.

</details>

## What to remember

- An MDP describes a world with states, actions, a transition model, rewards and a discount factor. A policy says what to do in each state.
- The Bellman equation ties the value of an action to the reward for the move and the value of the best way to go on. Q-learning learns this value from experience, without a model.
- The update is new = old + α · (target − old), where the target is *r* + γ · max *Q*(*s*′, ·), and just *r* at the end of an episode.
- Planning with a model (A*) is fast and optimal when the model is good. Learning without a model pays with experience, but does not depend on wrong assumptions.
- The state must have the Markov property. When it does not, learning fails however many episodes there are.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/08_reinforcement_learning/02_q_learning/](../../../solutions/08_reinforcement_learning/02_q_learning/).
- The optional lessons of module 8: [8.3](../03_value_iteration/README.md) computes the best policy by value iteration when the model of the slip is known, and [8.4](../04_reward_shaping/README.md) shows how a badly chosen reward leads the robot to behaviour nobody wanted.

## References

- R. S. Sutton, A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed., MIT Press, 2018, chapters 3 (MDPs) and 6.5 (Q-learning).
- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sections 17.1 (sequential decision problems) and 22.3 (active reinforcement learning, Q-learning included).
- C. J. C. H. Watkins, *Learning from Delayed Rewards*, PhD thesis, University of Cambridge, 1989.
- R. Bellman, *Dynamic Programming*, Princeton University Press, 1957.
- C. J. C. H. Watkins, P. Dayan, "Q-learning", *Machine Learning* 8, 1992, pp. 279–292.
- V. Mnih et al., "Human-level control through deep reinforcement learning", *Nature* 518, 2015, pp. 529–533.
