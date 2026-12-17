**English** | [Polski](README.pl.md)

# Lesson 8.1 — Exploration and exploitation: multi-armed bandits

**Core** · Prerequisites: 2.5 Comparing search strategies and 6.3 Decisions under uncertainty (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- describe how reinforcement learning differs from the learning with labels of module 7;
- estimate the value of an action as the mean of its rewards and update it after each new reward, also with a constant step;
- implement ε-greedy choice and UCB1, and the loop in which a robot learns which charging station is most often free;
- measure the regret of a strategy and explain why the greedy strategy gets stuck at a worse station;
- choose an estimate for a world that changes, and judge how much exploration costs.

## The problem

The warehouse has five charging stations, numbered 0 to 4. A robot goes to charge dozens of times a day and has to choose a station. When the station is free, it charges at once. When it is occupied, it waits 20 minutes. The stations are occupied with different frequencies, because they stand in different places of the hall, but nobody wrote down how often. The robot has to find out by itself, from its own arrivals.

Every arrival teaches something and every arrival costs something. If the robot always drives to the station that has done best so far, it may never discover a better one. If it often checks other stations, it loses minutes at stations it already knows to be worse. This is the **exploration–exploitation dilemma**: use what is already known, or check something that may turn out better.

## Intuition

In module 7 every example had a label: the service recorded which repair was right. Here nobody tells the robot which station was the best choice. The robot only learns how its own choice turned out: the station was free or occupied. Such feedback is called a **reward**, and learning from rewards for one's own actions is **reinforcement learning**.

The simplest case is one decision repeated many times, with no state of the world that changes. This is the **multi-armed bandit problem**. The name comes from a slot machine with a lever, a "one-armed bandit". A gambler faces several such machines and does not know which one pays most often. The charging stations are the arms, and an arrival is a pull of an arm.

In lesson 6.3 the robot chose the action with the highest expected utility, but it knew the probabilities. Here it first has to learn them, and it learns them by choosing.

## The value of an action and its estimate

The reward for an arrival at station *a* is 1 when the station is free and 0 when it is occupied. The **value** of a station *q*(*a*) is the expected reward, that is, the probability that the station is free. The robot does not know it, so it estimates it. The simplest **estimate** *Q*(*a*) is the mean of the rewards it has got at this station so far. A robot that has arrived 4 times and found the station free 3 times estimates its value at 0.75.

The robot does not have to remember all the rewards. After the *n*-th reward *r* the new mean is

$$Q_n = Q_{n-1} + \frac{1}{n}\,\bigl(r - Q_{n-1}\bigr).$$

This is the ordinary mean, only computed step by step: new estimate = old estimate + step · (reward − old estimate). The difference *r* − *Q* says how much the reward surprised the robot, and the step 1/*n* shrinks, so each new reward changes the mean less and less. This pattern returns in lesson 8.2, where the robot learns from the rewards of whole trips.

**A constant step.** Instead of 1/*n* one can take a constant step α, e.g. 0.1:

$$Q \leftarrow Q + \alpha\,(r - Q).$$

Then new rewards count more than old ones: a reward from *k* arrivals ago has the weight α(1 − α)<sup>*k*</sup>, which shrinks exponentially. Such an estimate forgets the past, which helps when the world changes. It also has a drawback: it starts from *Q* = 0, so the first estimates are too low, and the starting zero keeps weighing in them for a few arrivals.

<!-- generated:estimate-trace example=estimate_worked lang=en -->
Outcomes of successive arrivals at one station (1 = free, 0 = occupied): 0, 1, 1, 0. Constant step α = 0.5.

Mean: *Q* ← *Q* + (*r* − *Q*) / *n*. Constant step: *Q* ← *Q* + α · (*r* − *Q*). Both estimates start from *Q* = 0.

| Arrival *n* | Reward *r* | Mean | Constant step |
|---|---|---|---|
| 1 | 0 | 0 | 0 |
| 2 | 1 | 0.5 | 0.5 |
| 3 | 1 | ≈ 0.6667 | 0.75 |
| 4 | 0 | 0.5 | 0.375 |
<!-- /generated -->

## The greedy strategy and why it gets stuck

The simplest strategy: first visit each station once, then always drive to the station with the highest estimate. On a tie, choose the lower number. This is the **greedy** strategy: it always exploits and never explores.

<!-- generated:bandit-trace example=greedy_worked lang=en -->
The robot first visits each station once, then always drives to the station with the highest estimate, the highest mean of its rewards (ties: the lower number). The brackets hold the estimates of stations 0, 1 and 2; a dash marks a station not visited yet.

| Charge | Estimates before | Choice | Why | Reward | Estimate of the chosen after |
|---|---|---|---|---|---|
| 1 | (–, –, –) | 0 | not visited | 1 | 1 |
| 2 | (1, –, –) | 1 | not visited | 0 | 0 |
| 3 | (1, 0, –) | 2 | not visited | 1 | 1 |
| 4 | (1, 0, 1) | 0 | highest estimate, tie → lower number | 0 | 0.5 |
| 5 | (0.5, 0, 1) | 2 | highest estimate | 1 | 1 |
| 6 | (0.5, 0, 1) | 2 | highest estimate | 0 | ≈ 0.667 |
| 7 | (0.5, 0, 0.667) | 2 | highest estimate | 0 | 0.5 |
| 8 | (0.5, 0, 0.5) | 0 | highest estimate, tie → lower number | 1 | ≈ 0.667 |

The true chances that stations 0, 1 and 2 are free: (0.5, 0.8, 0.55). The best is station 1, but after one unlucky arrival its estimate is 0, and the greedy robot never comes back to it.
<!-- /generated -->

One unlucky arrival is enough. Station 1 has the estimate 0, and the others have positive estimates that will never drop to zero, because each of them is free sometimes. The greedy robot has no reason to go back to station 1, and it never learns that it is the best. In experiment 2 the greedy robot gets stuck like this at a worse station in more than 40% of the runs.

## ε-greedy exploration

The simplest remedy is to choose at random now and then. The **ε-greedy** strategy: with probability ε the robot draws one of all *k* stations, and otherwise it drives to the station with the highest estimate. The draw includes the best station too, so the robot chooses it with probability 1 − ε + ε/*k*, and each other station with probability ε/*k*. Unvisited stations come first, as in the greedy strategy.

<!-- generated:epsilon-table example=epsilon_worked lang=en -->
Estimates of the stations (each has been visited), ε = 0.1:

| Station | 0 | 1 | 2 |
|---|---|---|---|
| Estimate | 0.3 | 0.8 | 0.5 |

The greedy choice is station 1. With probability 1 − ε = 0.9 the robot drives there, and with probability ε = 0.1 it draws one of the 3 stations, each with chance ε / 3 ≈ 0.0333, station 1 included.

| Station | 0 | 1 | 2 |
|---|---|---|---|
| Chance of being chosen | ≈ 0.0333 | 0.9 + ε / 3 ≈ 0.9333 | ≈ 0.0333 |
<!-- /generated -->

With ε > 0 the robot checks every station now and then, so in the end it gets to know each of them well. It pays for this all the time: even when it already knows which station is the best, it draws a station at random in a share ε of arrivals, so it goes to a station other than the best in a share ε(*k* − 1)/*k*. A small ε means slow learning, and a large ε a large constant loss.

Another way to explore is **optimistic initial values**. The robot starts with estimates equal to 1, as if every station were always free, and updates them with a constant step α. Every station then looks attractive until a few arrivals have brought its estimate down. With the mean this does not work: the first reward replaces the starting 1 at once, which is no more than the unvisited-first rule already gives. We do not implement this way in this lesson, but it returns in lesson 8.2.

## UCB1: optimism in the face of uncertainty

The ε-greedy robot explores blindly: it also draws stations it already knows very well. It is better to check where the knowledge is uncertain. **UCB1** (*upper confidence bound*) adds a bonus for uncertainty to the estimate:

$$\text{UCB1}(a) = Q(a) + c \cdot \sqrt{\frac{\ln t}{N(a)}},$$

where *N*(*a*) is the number of arrivals at station *a*, and *t* is the number of all charges so far. The robot chooses the station with the largest UCB1 value (on a tie, the lower number), and it chooses an unvisited station before it uses the formula at all, because its *N*(*a*) = 0.

The bonus grows slowly with *t* and shrinks when the station is visited often. A rarely visited station has a large bonus, and the robot eventually comes back to it, even if its estimate is low. The unlucky station 1 of the greedy example will therefore not be abandoned forever. This is the principle of **optimism in the face of uncertainty**: act as if an uncertain station were as good as your knowledge of it allows.

If you did the optional lesson 3.8, you already know this formula. There *U*(*n*)/*N*(*n*) is the mean result of a move, our *Q*(*a*), and *N*(PARENT(*n*)) is the number of visits of the parent, our *t*. MCTS chooses moves in a game tree the way the robot chooses stations. The constant *c* sets the balance between the estimate and the bonus. Theory (Auer et al., 2002) suggests *c* = √2, and we use it by default.

<!-- generated:ucb-table example=ucb_worked lang=en -->
After *t* = 10 charges, ln *t* ≈ 2.3026:

| Station | Arrivals *n* | Estimate *Q* |
|---|---|---|
| 0 | 5 | 0.6 |
| 1 | 3 | ≈ 0.6667 |
| 2 | 2 | 0.5 |

| Station | Bonus, *c* = √2 | UCB1, *c* = √2 | Bonus, *c* = 0.5 | UCB1, *c* = 0.5 |
|---|---|---|---|---|
| 0 | ≈ 0.9597 | ≈ 1.5597 | ≈ 0.3393 | ≈ 0.9393 |
| 1 | ≈ 1.239 | ≈ 1.9056 | ≈ 0.438 | ≈ 1.1047 |
| 2 | ≈ 1.5174 | ≈ 2.0174 | ≈ 0.5365 | ≈ 1.0365 |

The bonus is *c* · √(ln *t* / *n*), and UCB1 is *Q* + bonus. With *c* = √2 the robot chooses station 2, and with *c* = 0.5 station 1.
<!-- /generated -->

## Regret

How do we compare strategies? Every arrival at a station worse than the best one costs, on average, the difference of their values. The **regret** after *T* arrivals is the sum of these differences:

$$\text{regret}(T) = \sum_{t=1}^{T} \bigl(q^* - q(a_t)\bigr),$$

where *q*\* is the value of the best station and *a*<sub>*t*</sub> is the station chosen at the *t*-th arrival. Regret says how many free arrivals the robot lost on average because it did not know which station is the best. Times 20 it gives the minutes lost. It is computed with the true values, so it can be measured only in a simulation where we know them.

<!-- generated:regret-table example=regret_worked lang=en -->
| Station | 0 | 1 | 2 |
|---|---|---|---|
| Chance it is free | 0.4 | 0.7 | 0.6 |

The robot's choices, in order: 0, 1, 2, 1, 1.

The best is station 1 (0.7). The regret of one charge is 0.7 minus the chance of the station chosen.

| Charge | Station | Regret | Cumulative regret |
|---|---|---|---|
| 1 | 0 | 0.7 − 0.4 = 0.3 | 0.3 |
| 2 | 1 | 0 | 0.3 |
| 3 | 2 | 0.7 − 0.6 = 0.1 | 0.4 |
| 4 | 1 | 0 | 0.4 |
| 5 | 1 | 0 | 0.4 |

After 5 charges the cumulative regret is 0.4: that many free arrivals the robot lost on average by not always choosing the best station.
<!-- /generated -->

The strategies differ in how their regret grows:

- **greedy:** in the runs where it gets stuck it loses the same at every arrival, so its mean regret grows linearly;
- **ε-greedy:** it explores to the end at the constant rate ε, so its regret is linear too, only with a smaller slope;
- **UCB1:** it comes back to worse stations less and less often, and its regret grows like ln *T*. Lai and Robbins (1985) showed that no strategy that does well for all possible chances of the stations can have regret growing more slowly than the logarithm. UCB1 is therefore optimal in this sense, up to a constant factor.

The logarithmic guarantee concerns a long horizon, however, and it speaks about the order of growth, not about the constant. In experiment 2 UCB1 with the constant √2 has a larger regret after 1000 charges than the greedy strategy, because it keeps checking stations it already knows quite well for a very long time. A smaller constant works much better here.

## Pseudocode

*k* is the number of stations, the length of the lists *Q* and *N*; the stations are numbered from 0 to *k* − 1.

```text
function UPDATE-ESTIMATE(Q, n, r, α) returns a number
    if n < 1 then error                                  ▷ n includes this reward
    step ← 1/n if α is none, else α
    return Q + step × (r − Q)

function FIRST-UNVISITED(N) returns a station or none
    return the lowest station a with N[a] = 0, or none

function EPSILON-GREEDY(Q, N, ε, rng) returns a station
    a ← FIRST-UNVISITED(N)
    if a is not none then return a
    if rng.random() < ε then
        return rng.randrange(k)                          ▷ any of the k stations, the best too
    return the station with the highest Q                ▷ a tie: the lowest number

function UCB1(Q, N, c) returns a station
    a ← FIRST-UNVISITED(N)
    if a is not none then return a
    t ← N[0] + N[1] + … + N[k − 1]                       ▷ charges so far
    return the station with the highest Q[a] + c × √(ln t / N[a])   ▷ a tie: the lowest number

function RUN-BANDIT(stations, choose, steps, rng, α) returns choices, rewards
    Q ← k zeros; N ← k zeros; choices, rewards ← empty lists
    repeat steps times
        a ← choose(Q, N, rng)
        r ← stations.charge(a, rng)                      ▷ 1 if free, 0 if occupied
        N[a] ← N[a] + 1
        Q[a] ← UPDATE-ESTIMATE(Q[a], N[a], r, α)
        append a to choices and r to rewards
    return choices, rewards
```

## A world that changes

So far the chances of the stations were fixed. Suppose that after 500 charges a queue starts forming at the best station, and it is found free much less often. The mean of all arrivals reacts slowly: after 400 successful arrivals, a dozen unsuccessful ones hardly move it. The estimate with a constant step α weighs the latest arrivals most, so it notices the change sooner. The price is more noise: even when nothing changes, the estimate jumps after every unlucky arrival. Experiment 4 measures both sides.

## Thompson sampling

There is yet another way, which uses Bayes' theorem from lesson 6.1. The robot keeps a **belief** about each station: a probability distribution of its chance of a free place. At the start every chance from 0 to 1 is equally possible. After each arrival the belief about that station is updated with Bayes' theorem. For 0/1 rewards the result is a beta distribution, which depends only on the numbers of successful and unsuccessful arrivals.

**Thompson sampling** (Thompson, 1933) draws, before each arrival, one plausible chance from the belief about each station, and drives to the station whose drawn chance is the largest. A station that is well known and bad almost never draws a large chance. A little-known station sometimes draws a large one and gets checked. Exploration thus follows directly from uncertainty, with no parameter to tune. In experiments 3 and 5, Thompson sampling from the course package (`thompson`) does almost as well as UCB1 with a well-chosen constant.

## Limitations

- **Fixed, independent stations.** The model assumes that the chance of each station is fixed and does not depend on the time of day or on other robots. The queue of experiment 4 is the simplest departure from this assumption.
- **No state.** Each decision stands alone and does not change the situation in which the next one is made. A robot in the hall that decides move by move needs more: that is the subject of lesson 8.2.
- **The real cost of exploration.** Every "check" of a worse station means real minutes of waiting. In practice strategies are first tried in a simulation, and exploration on real robots is limited or switched off over time.
- **Regret only in a simulation.** Regret is computed with the true chances, which nobody knows in reality. It is a measure for comparing strategies in experiments, not something the robot can observe.

## Trace it by hand

The worked examples are in the text above: the estimates after successive rewards (the section on the value of an action), the greedy robot (the section on the greedy strategy), ε-greedy choice, UCB1 and regret.

### Your turn

**1. Estimates.** The outcomes of arrivals at one station:

<!-- generated:estimate-trace example=estimate_exercise lang=en show=inputs -->
Outcomes of successive arrivals at one station (1 = free, 0 = occupied): 1, 0, 0, 1, 1. Constant step α = 0.5.
<!-- /generated -->

**2. ε-greedy choice.** The robot already knows every station:

<!-- generated:epsilon-table example=epsilon_exercise lang=en show=inputs -->
Estimates of the stations (each has been visited), ε = 0.2:

| Station | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Estimate | 0.5 | 0.7 | 0.7 | 0.4 | 0.65 |
<!-- /generated -->

**3. UCB1.** What the robot knows after 20 charges:

<!-- generated:ucb-table example=ucb_exercise lang=en show=inputs -->
After *t* = 20 charges, ln *t* ≈ 2.9957:

| Station | Arrivals *n* | Estimate *Q* |
|---|---|---|
| 0 | 8 | 0.625 |
| 1 | 6 | 0.5 |
| 2 | 2 | 0.5 |
| 3 | 4 | 0.75 |
<!-- /generated -->

**4. Regret.** A robot that chooses among three stations:

<!-- generated:regret-table example=regret_exercise lang=en show=inputs -->
| Station | 0 | 1 | 2 |
|---|---|---|---|
| Chance it is free | 0.5 | 0.8 | 0.6 |

The robot's choices, in order: 0, 1, 2, 2, 1, 2, 2, 2.
<!-- /generated -->

Fill in `task.py`:

- `MEAN_AFTER_5`: the mean after the five rewards of point 1;
- `CONSTANT_STEP_AFTER_5`: the estimate with the constant step α = 0.5 after the same rewards, starting from 0;
- `GREEDY_STATION`: the station the robot of point 2 chooses when it does not draw;
- `P_GREEDY`: the probability that it chooses that station;
- `P_OTHER`: the probability that it chooses one particular other station;
- `UCB_STATION_2`: the UCB1 value of station 2 in point 3 with *c* = √2;
- `CHOICE_SQRT2` and `CHOICE_HALF`: the stations UCB1 chooses with *c* = √2 and with *c* = 0.5;
- `REGRET`: the cumulative regret after the eight charges of point 4.

## Properties

| | Greedy | ε-greedy | UCB1 | Thompson sampling |
|---|---|---|---|---|
| How it explores | not at all (beyond the first visit) | at random, always in ε of arrivals | where uncertainty is large | at random, where uncertainty is large |
| Parameter | none | ε | *c* | the starting distribution |
| Random choice | no | yes | no | yes |
| Regret over a long horizon | linear | linear | logarithmic | logarithmic |
| A world that changes | with a constant step α | with a constant step α | needs a changed formula | needs changed beliefs |

## Common mistakes

1. **The mean of the last two.** Without `alpha`, `update_estimate` returns (*Q* + *r*) / 2 instead of the mean of all rewards. The last reward then always weighs a half, and the estimate never settles.
2. **A constant step that is not constant.** `update_estimate` ignores `alpha` and always takes the mean. The robot then does not notice changes in the world, though that is what the constant step was for.
3. **Ties to the last station.** With equal estimates the choice goes to the highest station number instead of the lowest.
4. **Exploration that skips the best station.** The draw in `epsilon_greedy` chooses only among the stations other than the best. The best one then has the probability 1 − ε instead of 1 − ε + ε/*k*, and the others too much.
5. **Randomness from the `random` module.** `epsilon_greedy` draws with `random.random` and `random.randrange` instead of the methods of `rng`. A run with the same seed then gives something different every time.
6. **UCB1 before every station is visited.** `ucb1` computes the formula at once, though some station has *N*(*a*) = 0. The formula divides by zero.
7. **ln of the wrong count.** `ucb1` takes the logarithm of the number of arrivals at the station itself instead of the number of all charges *t*. The bonus then stops growing for stations that wait long for a visit.
8. **Counts that stay at zero.** `run_bandit` does not increase the station's count after a charge. The strategies then keep seeing only zeros and consider every station unvisited, so the robot drives to station 0 all the time.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants of "Your turn" in `task.py`. Round numbers to three decimal places, and write station numbers as whole numbers. The tests compare station numbers exactly and the other numbers within 0.002. Work out square roots and natural logarithms with a calculator or in Python (`math.sqrt`, `math.log`).

### Part B: implementation

Implement four functions in `task.py`, following the pseudocode:

- `update_estimate(estimate, count, reward, alpha=None)`: the new estimate after `reward`, the station's `count`-th reward. Without `alpha` it is the mean, with `alpha` the step is constant. A `count` below 1 raises a `ValueError`;
- `epsilon_greedy(estimates, counts, epsilon, rng)`: the number of the chosen station;
- `ucb1(estimates, counts, c=math.sqrt(2))`: the number of the chosen station;
- `run_bandit(stations, choose, steps, rng, alpha=None)`: a pair of lists (choices, rewards) after `steps` charges. `len(stations)` is the number of stations, and `stations.charge(station, rng)` gives 1 or 0. The strategy `choose` is a function called as `choose(estimates, counts, rng)`, e.g. `lambda q, n, rng: ucb1(q, n, 0.5)`.

Stations are numbered from 0, like list indices. On a tie the lower number wins. All randomness comes from the `rng` you are given. No function changes its arguments.

The tests check:

- `update_estimate`: the mean after successive rewards, the constant step, a station's first reward, and a `ValueError` for a `count` below 1;
- `epsilon_greedy`: unvisited stations first (also with ε = 1), the highest estimate with ε = 0, ties, the shares of choices in 20,000 draws with ε = 0.3 and ε = 1, and that it uses only the `rng` it is given;
- `ucb1`: the values of the worked example with the default *c* and with *c* = 0.5, the cases *c* = 0 and a very large *c*, cases where *t* has to be the sum of the counts, unvisited stations first, and ties;
- `run_bandit`: on stations with outcomes written in advance and with a strategy that records what it gets, the choices, rewards, estimates and counts after each step, passing `rng` on, the constant step and 0 steps; and on the package's stations, that your `ucb1` (*c* = 0.5) in your `run_bandit` charges mostly at the best station at the end in at least 16 of 20 runs;
- that the functions do not change their arguments.

`task.py` does not import `introai.reinforcement.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/08_reinforcement_learning/01_bandits
```

Start with `update_estimate`, then write `epsilon_greedy` and `ucb1`, and `run_bandit` last.

### Acceptance criteria

- All the lesson's tests pass.
- You can explain why the greedy strategy gets stuck, and how each of the other strategies prevents it.
- You can explain why the logarithmic regret guarantee is not enough for UCB1 to win after 1000 charges.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **The exact order of draws.** Two correct versions of `epsilon_greedy` may draw in a different order and choose different stations with the same seed. The tests check the shares of choices, not particular sequences.
- **The quality of a strategy beyond one property.** A test checks that UCB1 in `run_bandit` finds the best station, but it does not measure the regret of your strategies. You compare regret in the experiments.
- **Ties in real numbers.** The tie tests use estimates that are exactly equal. With values that differ by a rounding error, floating-point arithmetic decides.
- **Understanding.** Passing tests do not prove that you can explain when exploration pays off.
- **Getting around the import ban.** The test detects a plain import of `introai.reinforcement.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. One robot, a thousand charges: which stations it chooses, and when.
2. The greedy robot gets stuck: your functions in 100 runs, and a comparison of strategies in a thousand runs.
3. Regret after 1000 and 5000 charges.
4. A queue at the best station: the mean against a constant step.
5. Thompson sampling with your `run_bandit`.
6. Your turn: other chances of the stations, or another strategy.

## Review questions

1. In a thousand runs the greedy robot ends up in 43% of them charging mostly at a station worse than the best one. Why, if it always chooses the station that has done best so far? How do ε-greedy choice and UCB1 prevent it?
2. After 1000 charges UCB1 with the constant √2 has a mean cumulative regret of 79.5, and the greedy strategy 68.5. After 5000 charges it is the other way round: 185.5 against 329.2. How does this fit with UCB1's regret growing logarithmically? What does the constant *c* do? If you did lesson 3.8: would its choice matter there too?
3. After 500 charges a queue forms at the best station. An ε-greedy robot with the mean as its estimate has a cumulative regret of 103.9, and with a constant step α = 0.1 only 67.5. Why? When would a constant step be a worse choice?
4. Thompson sampling has no constant to tune, yet it does almost as well as UCB1 with a well-chosen constant. Where does its exploration come from? What is a "belief" about a station, and how does it change after an arrival?
5. Every check of a worse station means 20 minutes of waiting for a real robot. Who in the warehouse should decide how much exploration is acceptable? When could the robot stop exploring, and what would be the risk?

## If you get stuck

<details>
<summary>Hint 1: update_estimate</summary>

First check `count`: if it is below 1, raise a `ValueError`. Then choose the step: `1 / count` when `alpha is None`, otherwise `alpha`. Return `estimate + step * (reward - estimate)`.

</details>

<details>
<summary>Hint 2: epsilon_greedy and ucb1</summary>

Both functions start the same way: go through `enumerate(counts)` and return the first station number with count 0. In `epsilon_greedy`, then: if `rng.random() < epsilon`, return `rng.randrange(len(estimates))`. In `ucb1`, compute `t = sum(counts)` and the list of values `estimates[a] + c * math.sqrt(math.log(t) / counts[a])`. Find the best station with a loop that changes the candidate only for a strictly larger value. On a tie the lower number then stays.

</details>

<details>
<summary>Hint 3: run_bandit</summary>

Start with `estimates = [0.0] * len(stations)` and `counts = [0] * len(stations)`. In each step: `station = choose(estimates, counts, rng)`, `reward = stations.charge(station, rng)`, then `counts[station] += 1`, and last `estimates[station] = update_estimate(estimates[station], counts[station], reward, alpha)`. The order matters: you increase the count before the update, because `count` includes the new reward.

</details>

## What to remember

- In reinforcement learning the agent gets no labels, only rewards for what it chose itself. It therefore has to balance using what it knows with checking what it does not know.
- The estimate of an action's value is updated by: new = old + step · (reward − old). The step 1/*n* gives the mean, and a constant step α forgets the past.
- The greedy strategy gets stuck after an unlucky start. ε-greedy explores blindly, UCB1 where uncertainty is large, and Thompson sampling draws from beliefs.
- Regret measures the price of not knowing. A logarithmic regret guarantee does not spare you from choosing constants.
- Exploration costs for real. How much of it to allow is a decision for people, not for the algorithm.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/08_reinforcement_learning/01_bandits/](../../../solutions/08_reinforcement_learning/01_bandits/).
- Lesson 8.2 moves from one decision to a sequence of decisions: a robot in a slippery hall learns to reach the dock from rewards alone, and the ε-greedy choice of this lesson returns there in Q-learning.

## References

- R. S. Sutton, A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed., MIT Press, 2018, chapter 2 (multi-armed bandits).
- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, section 17.3 (bandit problems).
- P. Auer, N. Cesa-Bianchi, P. Fischer, "Finite-time analysis of the multiarmed bandit problem", *Machine Learning* 47, 2002, pp. 235–256.
- T. L. Lai, H. Robbins, "Asymptotically efficient adaptive allocation rules", *Advances in Applied Mathematics* 6(1), 1985, pp. 4–22.
- W. R. Thompson, "On the likelihood that one unknown probability exceeds another in view of the evidence of two samples", *Biometrika* 25(3/4), 1933, pp. 285–294.
