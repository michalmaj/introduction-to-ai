**English** | [Polski](README.pl.md)

# Lesson 8.3 — Value iteration

**Optional** · Prerequisites: 8.2 MDPs and Q-learning (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- write down the Bellman optimality equation and compute one update of a cell's value by hand;
- implement value iteration and the extraction of a policy from values for any MDP with a known model;
- explain why value iteration stops and what the number of sweeps depends on;
- reproduce the values and the policy of the 4 × 3 world from Russell and Norvig's textbook, and show how the policy changes with the reward per step;
- compare planning with a model to learning without one, and judge what happens when the model is wrong.

## The problem

In lesson 8.2 the robot in the slippery hall learned to drive from rewards alone. It needed thousands of episodes in the simulator before its policy stopped leading into puddles. Suppose now that the service team has measured the slip after the floor was washed: the robot moves in the chosen direction with probability 0.6 and slides to each side with probability 0.2. The map of the puddles is known too. The robot therefore has a full model of the hall. Does it still have to drive around to learn the best policy?

It does not. When the model is known, the best policy can be computed, just as A* computed a route in module 2. This time, however, the result is not a single route from the start but a move for every cell, and that move takes the slip into account.

## Intuition

Imagine a sign next to every cell of the hall with a number on it: how much the drive from that cell to the dock costs on average when the robot drives as well as it can. If the signs were true, choosing a move would be easy. The robot checks where it may end up after each move, with what probability and for what reward, and chooses the move with the best average.

Nobody knows the signs, though. Value iteration starts with zeros on all of them and improves them by the same rule: the new number on a sign is the best average of what the signs of the cells the robot may reach say. The cells next to the dock learn the truth at once, because the dock is one move away. With each sweep the truth reaches one cell further, until a sweep changes nothing.

## The Bellman optimality equation

Lesson 8.2 described the best value of an action, *Q*\*(*s*, *a*), with the Bellman equation. The best **value of a state**, *V*\*(*s*), is the value of the best action in that state:

$$V^*(s) = \max_a \sum_{s'} P(s' \mid s, a)\,\bigl[R(s, a, s') + \gamma\, V^*(s')\bigr].$$

This is the **Bellman optimality equation**. A terminal state has the value 0. When an outcome of a move ends the episode (the dock or a puddle), only the reward remains in the brackets. The sum under the maximum is the value of the action, which the function `action_value` computes in the task:

$$Q(s, a) = \sum_{s'} P(s' \mid s, a)\,\bigl[R(s, a, s') + \gamma\, V(s')\bigr].$$

Computing a new value *V*(*s*) from the current values of the neighbouring cells is a **Bellman backup**. Here is one backup in a hall with slip 0.1:

<!-- generated:bellman-update example=bellman_worked lang=en -->
Cell (2, 2) in a hall with slip *p* = 0.1: the robot moves in the chosen direction with probability 0.8 and slides to each of the two sides with probability 0.1. Every move, a bump into a wall too, earns −1. Driving into a puddle earns −50 and ends the episode. γ = 1.

Current values: N: −5, E: −3, S: a wall (the robot stays in the cell, whose current value is −6), W: −7.

*Q*(*s*, *a*) is a sum over the outcomes of the action: probability · (reward + γ · value of the next cell). When an outcome ends the episode, only probability · reward remains.

| Action | Outcomes: direction, probability · (reward + γ · value) | *Q*(*s*, *a*) |
|---|---|---|
| N | N: 0.8 · (−1 + (−5)); W: 0.1 · (−1 + (−7)); E: 0.1 · (−1 + (−3)) | −4.8 − 0.8 − 0.4 = −6 |
| E | E: 0.8 · (−1 + (−3)); N: 0.1 · (−1 + (−5)); S: 0.1 · (−1 + (−6)) | −3.2 − 0.6 − 0.7 = −4.5 |
| S | S: 0.8 · (−1 + (−6)); E: 0.1 · (−1 + (−3)); W: 0.1 · (−1 + (−7)) | −5.6 − 0.4 − 0.8 = −6.8 |
| W | W: 0.8 · (−1 + (−7)); S: 0.1 · (−1 + (−6)); N: 0.1 · (−1 + (−5)) | −6.4 − 0.7 − 0.6 = −7.7 |

Action E has the largest *Q*, so the cell's new value is *V*(*s*) = max *Q*(*s*, ·) = −4.5.
<!-- /generated -->

The move east wins: it leads to the cell with the best value. Its slide south ends with a bump into the wall, which costs only one move. In exercise 1 the robot lands in a puddle after the same slide.

## Value iteration

**Value iteration** (Bellman, 1957) repeats the Bellman backup for all states:

1. At the start every state has the value 0.
2. One **sweep** computes the new value of every non-terminal state as the largest *Q*(*s*, *a*) over all actions, using the values of the previous sweep. Terminal states stay at 0.
3. When no value changed by `tol` or more in a sweep, the iteration stops.

On a corridor without slip you can see the values spread from the dock:

<!-- generated:sweep-table example=sweeps_worked lang=en -->
Map (`R` is the start, `D` the dock, `~` a slow zone):

```text
######
#R.~D#
######
```

No slip, γ = 1. The reward of a move is minus its cost: entering the slow zone costs 3, any other move or a bump into a wall 1. All values start at 0, and the dock always has the value 0. One sweep computes every cell's new value from the values of the previous sweep.

| Sweep | (1, 1) | (1, 2) | (1, 3) | Largest change |
|---|---|---|---|---|
| 1 | −1 | −1 | −1 | 1 |
| 2 | −2 | −2 | −1 | 1 |
| 3 | −3 | −3 | −1 | 1 |
| 4 | −4 | −4 | −1 | 1 |
| 5 | −5 | −4 | −1 | 1 |
| 6 | −5 | −4 | −1 | 0 |

Sweep 6 changes no value any more, so the iteration stops after 6 sweeps.
<!-- /generated -->

After the first sweep every cell has −1. With zeros all around, every move costs 1 and the rest of the way seems free. These are the optimistic initial values of lesson 8.1 again. The cell next to the dock knows its true value after the first sweep, the cells further away after later sweeps. For a few sweeps the cell (1, 2) looks better than it really is: bumping into the wall seems cheap while the values around it are optimistic. In the end it has −4, because the only way to the dock leads through the slow zone: 3 for entering the zone and 1 for entering the dock. The value of a cell is therefore minus the time of the fastest drive, not minus the number of moves.

**Why does the iteration stop?** With γ < 1 one backup of all states multiplies the largest error of the values by at most γ. We say that the Bellman backup is a **contraction**. After *k* sweeps the error is at most γ<sup>*k*</sup> times the initial one, and it eventually drops below `tol`. With γ = 1 this argument does not work. The iteration may then never stop, for example when driving in circles earns a positive reward. In the hall it does stop, because every reward is negative and the dock can be reached from every cell. Circling forever is then worth −∞, so the best policy always ends the episode. Such tasks are called **stochastic shortest path problems**. Lesson 8.4 shows what happens when the reward breaks this condition.

The number of sweeps depends on the distance to the dock and on the slip. In the `strip` hall of lesson 8.2, with tolerance `tol` = 10<sup>−9</sup>:

| Slip | 0 | 0.05 | 0.1 | 0.2 |
|---|---|---|---|---|
| Sweeps, γ = 1 | 12 | 40 | 57 | 116 |
| Sweeps, γ = 0.9 | 12 | 36 | 48 | 79 |

Without slip the value of a cell settles in the sweep whose number equals the time of the drive from that cell to the dock. There is therefore one sweep more than the longest drive takes: in the `strip` hall, which has no slow zones, that is 11 moves and 12 sweeps. With slip the robot may circle, and the values approach the true ones more and more slowly, though they never overshoot them. With γ = 0.9 distant rewards weigh less, so in a hall with slip the iteration stops sooner.

**From the previous sweep or in place?** In the pseudocode a sweep computes all new values from the values of the previous sweep. You can also overwrite the values right away and use the ones already computed in the same sweep. This variant converges to the same values, usually in fewer sweeps: in the `strip` hall with slip 0.2 and γ = 1, in 69 instead of 116. The tests accept both.

## The policy from the values

When the values have stopped changing, the best policy chooses in every state the action with the largest value:

$$\pi^*(s) = \arg\max_a Q(s, a).$$

The values of two actions that are really equal may differ by 10<sup>−16</sup>, because the sums with slip are computed with rounding. That is why `extract_policy` counts values closer than `TIE` = 10<sup>−9</sup> as equal. A tie is decided by the order of the actions in `mdp.actions`, in the hall N, E, S, W.

The best action need not point at the neighbour with the best value. The value of an action counts the slip too. In a slippery hall next to puddles, a move straight towards the best cell may cost more than a move after which a slide does not risk a short circuit.

## The 4 × 3 world

Russell and Norvig show value iteration on a small 4 × 3 world. Its cells have coordinates (*x*, *y*) counted from the bottom left corner, and the agent starts in the cell (1, 1). The cell (2, 2) is a wall. Entering the cell (4, 3) earns +1 and entering the cell (4, 2) earns −1, and both end the episode. Every move earns −0.04. The agent moves in the chosen direction with probability 0.8 and slides to each of the perpendicular sides with probability 0.1, like the robot in the hall with slip 0.1. In the package this world is `aima_world()`, and `aima_cell(x, y)` turns the book's cell (*x*, *y*) into (row, column) counted from the top.

The values after value iteration (γ = 1, 37 sweeps) and the policy:

| | *x* = 1 | *x* = 2 | *x* = 3 | *x* = 4 |
|---|---|---|---|---|
| *y* = 3 | 0.812 → | 0.868 → | 0.918 → | +1 |
| *y* = 2 | 0.762 ↑ | wall | 0.660 ↑ | −1 |
| *y* = 1 | 0.705 ↑ | 0.655 ← | 0.611 ← | 0.388 ← |

In the 4th edition of the book (Figure 17.3) the values are 0.04 higher, e.g. 0.8516 instead of 0.812 in the cell (1, 3). The book counts −0.04 only for a move to a cell that does not end the episode, so the last move, into an exit, earns just +1 or −1. Here −0.04 is the cost of every move, the last one too. With γ = 1 every drive ends with exactly one move into an exit, so the difference is 0.04 in every cell. The values of all actions in a cell shift by the same amount, so the choice of action does not change. A second difference: in the book the terminal states have the values +1 and −1; here +1 and −1 are rewards for entering, and the terminal states have the value 0.

The cells (3, 1) and (4, 1) are interesting. The agent drives left from them, the long way round. From the cell (4, 1) the move up leads straight into the cell −1, and from the cell (3, 1) into the cell next to it, from which a slide could push the agent into −1. Caution costs a few moves at −0.04 each, and a slide into the cell −1 much more.

The policy depends on the reward per step:

- at −0.04 the agent drives carefully, the long way round;
- at −0.4 every move is expensive enough that the agent takes the shortcut past the cell −1. In the bottom row it drives ↑ → ↑ ←, and the cell (1, 1) has the value −1.6;
- at −2 every move is so expensive that the agent drives from the cell (3, 2) straight into the cell −1. A quick end at −1 is better than any longer way to +1.

The agent at −2 does nothing stupid. It maximizes exactly what it was given. Lesson 8.4 comes back to how to choose rewards.

## Planning and learning

| | Value iteration | Q-learning (8.2) | A* (module 2) |
|---|---|---|---|
| What it must know | the whole model: the outcomes of each action with their probabilities and rewards | nothing, it learns from the rewards of its own drives | the map and the costs, in a world without slip |
| What it gives | values and a policy for every state | a Q-table and a policy for the states visited | one route from one start |
| Cost | sweeps over all states, no driving | thousands of episodes | expanded nodes |
| When the model is wrong | the best policy for the wrong model | does not apply | a route for the wrong model |

A* is a special case of planning: the world is deterministic, there is one start, and a heuristic lets it skip cells that do not lie on a good route. Value iteration computes the values of all cells, because with slip the robot may end up anywhere. In a hall without slip the value of every cell is minus the time of the fastest drive to the dock, which is what uniform-cost search from lesson 2.3, started from each cell in turn, would compute.

**Policy iteration** (Howard, 1960) is the other classic planning method for MDPs. It starts from any policy and computes its values exactly. Then it chooses in every state the action that is best with respect to those values, and repeats both steps until the policy stops changing. A few such steps are usually enough. In this course we only mention it.

## Limitations

- **The model must be known and true.** Value iteration gives the best policy for the model it was given. In the `strip` hall with a true slip of 0.2 the robot plans with various assumed slips:

  | Assumed slip | The plan promises a cost of | It really costs |
  |---|---|---|
  | 0 | 9.00 | 41.85 |
  | 0.02 | 11.77 | 25.23 |
  | 0.05 | 13.03 | 22.19 |
  | 0.1 | 15.32 | 22.19 |
  | 0.2 | 22.19 | 22.19 |

  A slightly wrong model gives a good policy but a false promise. A very wrong model gives a bad policy. Experiment 4 lets you check this.
- **The number of states.** Each sweep visits every state and every action. The `strip` hall has 30 states, the parcel world of lesson 8.2 thousands, and real tasks billions. Then the values are approximated by a function, for example a neural network, and only the states the agent actually passes through are updated.
- **Where does the model come from?** When there is no model, it can be estimated from data. The robot drives in the simulator, counts how often a move from cell *s* ends in cell *s*′, and then plans with that estimate. This is model-based reinforcement learning. Every error of the estimate, however, leads to the problem in the table above.

## Pseudocode

```text
function ACTION-VALUE(mdp, V, s, a, γ) returns a number
    q ← 0
    for each outcome (p, s′, r, done) in mdp.OUTCOMES(s, a)
        if done then q ← q + p × r                         ▷ nothing follows the end
        else q ← q + p × (r + γ × V[s′])
    return q

function VALUE-ITERATION(mdp, γ, tol) returns V, sweeps
    V[s] ← 0 for every state s in mdp.states; sweeps ← 0
    repeat
        sweeps ← sweeps + 1
        for each state s in mdp.states
            if mdp.IS-TERMINAL(s) then V′[s] ← 0
            else V′[s] ← max over a in mdp.actions of ACTION-VALUE(mdp, V, s, a, γ)
        change ← max over states s of |V′[s] − V[s]|
        V ← V′                                              ▷ the next sweep starts from V′
    until change < tol
    return V, sweeps

function EXTRACT-POLICY(mdp, V, γ) returns a policy
    for each state s in mdp.states that is not terminal
        π[s] ← the action a in mdp.actions with the largest ACTION-VALUE(mdp, V, s, a, γ)
                      ▷ values closer than TIE are equal; a tie: the first in mdp.actions
    return π
```

## Trace it by hand

The worked examples are in the text above: one Bellman backup, and the sweeps on a corridor with a slow zone.

### Your turn

**1. A backup next to a puddle.** A cell in another hall, with other values of the neighbours. To the south there is a puddle instead of a wall:

<!-- generated:bellman-update example=bellman_exercise lang=en show=inputs -->
Cell (2, 2) in a hall with slip *p* = 0.1: the robot moves in the chosen direction with probability 0.8 and slides to each of the two sides with probability 0.1. Every move, a bump into a wall too, earns −1. Driving into a puddle earns −50 and ends the episode. γ = 1.

Current values: N: −4, E: −2, S: a puddle, W: −6.
<!-- /generated -->

**2. Sweeps on a corridor.**

<!-- generated:sweep-table example=sweeps_exercise lang=en show=inputs -->
Map (`R` is the start, `D` the dock, `~` a slow zone):

```text
#######
#R..~D#
#######
```

No slip, γ = 1. The reward of a move is minus its cost: entering the slow zone costs 3, any other move or a bump into a wall 1. All values start at 0, and the dock always has the value 0. One sweep computes every cell's new value from the values of the previous sweep.
<!-- /generated -->

Fill in `task.py`:

- `Q_NORTH` and `Q_EAST`: *Q*(*s*, N) and *Q*(*s*, E) in item 1;
- `BEST_ACTION`: the action with the largest *Q* in item 1;
- `AFTER_SWEEP_5`: the values of the four cells of the corridor in item 2 after the fifth sweep, from the left, as a tuple of numbers;
- `SWEEPS`: the number of sweeps after which value iteration stops on this corridor, including the sweep that changes nothing.

## Properties

| | Value iteration |
|---|---|
| What it needs | a full model: the outcomes of each action with their probabilities and rewards |
| What it gives | the values of all states and the best policy |
| Guarantee | with γ < 1 convergence to *V*\*; with γ = 1 when circling does not pay and the end can be reached from every state |
| Cost of one sweep | states × actions × outcomes of an action |
| Number of sweeps | grows with the distance to the goal, with the slip and with γ |

## Common mistakes

1. **The best outcome instead of the expectation.** `action_value` takes the best of the outcomes of an action instead of the sum weighted by the probabilities. The robot then plans as if the slip always helped it, and drives right next to the puddles.
2. **A future after the end.** `action_value` adds γ · *V*(*s*′) also for an outcome that ends the episode. A value stored for the dock or a puddle should not change anything.
3. **No discount.** `action_value` leaves out γ, and with γ < 1 computes as if γ = 1.
4. **A value for the dock.** `value_iteration` updates terminal states too. The dock then gets a negative value, although nothing happens after the robot reaches it.
5. **One sweep.** `value_iteration` stops after the first sweep, for example because of a `return` indented one level too deep. The values then look as if the rest of the way were free.
6. **Towards the best neighbour.** `extract_policy` chooses the move that points at the cell with the best value and ignores the slip. In the slippery hall the robot then drives next to the puddles like the A* robot.
7. **Ties to the last action.** `extract_policy` chooses the last of equal values instead of the first in `mdp.actions`.
8. **γ lost when choosing the action.** `extract_policy` computes the values of the actions with γ = 1 instead of the given `gamma`. With γ < 1 it may then choose an action that pays only without discounting.
9. **The sum of the changes.** `value_iteration` stops when the sum of the changes of all values drops below `tol`, rather than the largest change. The iteration then runs longer than the rule says, and the longer the more states the MDP has.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants of "Your turn" in `task.py`. Round numbers to three decimal places and write them with a decimal point. The tests compare the action and the number of sweeps exactly, and the numbers within 0.002.

### Part B: implementation

Implement three functions in `task.py`, following the pseudocode:

- `action_value(mdp, values, state, action, gamma)`: *Q*(*state*, *action*) computed from the values `values`;
- `value_iteration(mdp, gamma=1.0, tol=1e-9)`: a pair (a dict with the values of all states, the number of sweeps);
- `extract_policy(mdp, values, gamma=1.0)`: a dict {state: action} for every state that is not terminal.

An MDP has a list of states `mdp.states` (terminal states included), a tuple of actions `mdp.actions` and two methods. `mdp.outcomes(state, action)` returns a list of the outcomes of the action with the fields `probability`, `next_state`, `reward` and `done`, and `mdp.is_terminal(state)` says whether a state is terminal. The slippery hall of lesson 8.2 and the 4 × 3 world have this interface. The dict `values` has an entry for every state in `mdp.states`. The next state of an outcome with `done = True` may have none, because a puddle is not a state of the hall. No function changes the dict `values` it is given.

The tests check:

- `action_value`: the numbers of the worked example, a sure outcome, γ, an average that includes an outcome ending the episode, and values in the slippery hall with slip 0.2, as well as that an outcome ending the episode ignores the value stored for the terminal state;
- `value_iteration`: the values and the number of sweeps on a corridor with the dock on the left; the values in the `strip` hall without slip and with slip 0.2, with γ = 1 and γ = 0.9, against the package's planning; the values of the 4 × 3 world against the book's numbers; the value 0 of terminal states; the stop rule: with `tol` = 0.5 the iteration stops sooner, and one more sweep changes the values by less than `tol`, and in an MDP with two independent states the number of sweeps follows the rule of the largest change;
- `extract_policy`: in the `strip` hall with slip 0.1 and 0.2 the policy has, from every cell, the expected cost of the best policy; the policy of the 4 × 3 world with the reward per step −0.04 and −2; γ = 0.9 in the `strip` hall and in a small example where γ changes the best action; ties in two orders of the actions, also with values that differ by less than `TIE`;
- that the functions do not change the dict `values`.

`task.py` does not import `introai.reinforcement.planning` or the package's `reference` modules.

### How to check

From the repository root:

```bash
uv run pytest modules/08_reinforcement_learning/03_value_iteration
```

Start with `action_value`, then write `value_iteration` and `extract_policy`.

### Acceptance criteria

- All the lesson's tests pass.
- You can justify the choice of the action in exercise 1.
- You can explain when it is better to plan with value iteration and when to learn with Q-learning.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **The number of sweeps in a hall with slip.** The variant that overwrites the values during a sweep usually needs fewer sweeps. The tests compare the number of sweeps only where both variants give the same: on a corridor without slip, and in a small MDP whose states do not depend on each other.
- **The policy arrow by arrow in the hall.** In the hall several policies may have the same cost. The tests compare the expected cost of the policy, and the arrows only where the best action is unique: in the 4 × 3 world and in small examples.
- **Speed.** The tests do not measure time. How long a sweep takes and how many are needed is what experiment 2 is for.
- **Understanding.** Passing tests do not prove that you can explain why the values spread from the dock or what the model assumes.
- **Ways around the import ban.** The test detects a plain import of the package's planning, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. The 4 × 3 world: your values against the numbers in this lesson's table, and the policies for three rewards per step.
2. The number of sweeps and the time depending on the slip and γ in the `strip` hall.
3. The same policy as Q-learning: your value iteration in milliseconds against the package's Q-learning after 300 and after 2000 episodes, compared cell by cell.
4. Planning with a wrong model of the slip.
5. Your turn: another slip or another reward per step.

## Review questions

1. In exercise 1 the move east leads to the cell with the best value. Which action turned out best, and why? How does the result depend on the slip: with what slip would east and north be equally good?
2. On a corridor without slip the values spread from the dock by one cell per sweep. How many sweeps are needed in a hall without slip and without slow zones whose farthest cell is 60 moves from the dock? What does this mean for a very large hall?
3. Value iteration computes the best policy in milliseconds, while Q-learning needs thousands of episodes. When is Q-learning still the better choice?
4. With an assumed slip of 0.05 the plan promises a cost of 13.03 but really costs 22.19, as much as the plan with the true slip of 0.2. With an assumed slip of 0 it costs 41.85. What follows for a robot that got the model of the hall from the service team?
5. In the 4 × 3 world with the reward per step −2, the agent drives from the cell (3, 2) straight into the cell −1. Is that the agent's mistake? What does this example say about choosing rewards?

## If you get stuck

<details>
<summary>Hint 1: action_value</summary>

Start with `total = 0.0`. For each outcome `o` in `mdp.outcomes(state, action)` add `o.probability * o.reward`, and when `o.done` is false also add `o.probability * gamma * values[o.next_state]`. When `o.done` is true, do not look into `values`.

</details>

<details>
<summary>Hint 2: value_iteration</summary>

Start with `values = {s: 0.0 for s in mdp.states}` and `sweeps = 0`. In a `while True:` loop increase `sweeps` and build a new dict `new`: a terminal state gets 0.0, the others `max(action_value(mdp, values, s, a, gamma) for a in mdp.actions)`. Compute `change = max(abs(new[s] - values[s]) for s in mdp.states)`, set `values = new`, and return `values, sweeps` when `change < tol`.

</details>

<details>
<summary>Hint 3: extract_policy</summary>

For each state that is not terminal, go through `mdp.actions` in order and remember the best action and its value. Replace the best one only when the new value is larger by more than `TIE`. In a tie the earlier action then stays.

</details>

## What to remember

- When the model is known, the best policy can be computed without driving. Value iteration repeats the Bellman backup for all states until the values stop changing.
- The value of an action is the average of its outcomes weighted by their probabilities: the reward for the move plus the discounted value of the cell where the robot lands, or the reward alone when the outcome ends the episode.
- The values spread from the terminal states. The number of sweeps grows with the distance to the goal, with the slip and with γ.
- The policy from the values chooses the action with the largest value, not the move towards the best neighbour.
- Planning is only as good as the model. A slightly wrong model gives a good policy and a false promise, a very wrong one a bad policy.

## What next

- After your own attempt, compare your work with the solution and the answers in [solutions/08_reinforcement_learning/03_value_iteration/](../../../solutions/08_reinforcement_learning/03_value_iteration/).
- Lesson 8.4 shows what happens when the reward does not express what we really want, and how to shape it without changing the best policy.

## References

- R. Bellman, *Dynamic Programming*, Princeton University Press, 1957.
- R. A. Howard, *Dynamic Programming and Markov Processes*, MIT Press, 1960.
- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sections 17.1–17.2 (the 4 × 3 world, value iteration and policy iteration).
- R. S. Sutton, A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed., MIT Press, 2018, chapter 4 (dynamic programming).
- D. P. Bertsekas, J. N. Tsitsiklis, "An analysis of stochastic shortest path problems", *Mathematics of Operations Research* 16(3), 1991, pp. 580–595.
