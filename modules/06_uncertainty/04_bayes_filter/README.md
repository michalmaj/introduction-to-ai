**English** | [Polski](README.pl.md)

# Lesson 6.4 — Robot localization with a Bayes filter

**Optional** · Prerequisites: 6.3 Decisions under uncertainty (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- describe a robot's position as a probability distribution over the cells of a corridor;
- compute both steps of a Bayes filter: the prediction after a move and the update after a reading;
- explain why a move blurs the belief and a reading sharpens it;
- recognize a situation in which no filter can find the position;
- check whether the probability a filter reports is calibrated;
- implement a grid Bayes filter for a robot driving around a loop.

## The problem

A transport robot drives around a closed loop of corridor. The corridor has 20 cells numbered 0 to 19, and after cell 19 comes cell 0 again. Charging stations stand by cells 3, 4 and 10. The robot has no GPS. It only knows how many cells it asked to move, and it has a sensor that notices a station when the robot stands next to it.

Both sources of knowledge are unreliable. The wheels sometimes slip: a robot that was to move one cell stays where it is or moves two. The sensor sometimes misses a station or "sees" a station that is not there. After a restart the robot does not even know where it starts. Where is it now?

The answer is not one cell but a distribution: the probability that the robot is in each cell. This lesson shows how to update that distribution after every move and every reading.

If you did lesson 1.3: a model-based agent has an internal state that summarizes what the agent cannot see. The belief of a Bayes filter is such a state, except that instead of one answer it keeps the probability of every possible answer.

## Intuition

At the start the robot can be anywhere: each of the 20 cells has probability 1/20. The sensor reports a station. Stations stand by three cells, so the robot most likely stands by one of them, although the sensor is sometimes wrong. The probability gathers on cells 3, 4 and 10.

The robot moves one cell. If it was in cell 3, it is now in cell 4. If it was in cell 10, it is in cell 11. So the whole belief moves one cell forward. The wheels may have slipped, though, so part of the probability stays where it was and part jumps two cells. The belief blurs a little.

The sensor reports a station again. Of the suspected places, only cell 4 has a station: the robot from cell 3 has reached the station at cell 4, and the robot from cell 10 has reached the empty cell 11. The probability gathers on cell 4. Two unreliable sources together gave knowledge that neither gave alone.

## The belief: a distribution over cells

The corridor has *n* cells. The **belief** is the distribution

$$bel(i) = P(\text{the robot is in cell } i \mid \text{all moves and readings so far}),\quad i = 0, \dots, n - 1.$$

The numbers are non-negative and sum to 1. In code the belief is a list `belief` of length *n*. A filter that keeps one number for every cell is called a **histogram filter** or a grid filter.

When the robot knows nothing, the belief is uniform: *bel*(*i*) = 1/*n*.

## The motion step: prediction

The **motion model** gives how many cells the robot really moves when it asked to move one, e.g. P(step = 0) = 0.05, P(step = 1) = 0.9 and P(step = 2) = 0.05. In code it is the dict `{0: 0.05, 1: 0.9, 2: 0.05}`.

A robot in cell *i* lands in cell (*i* + step) mod *n*. So it can reach cell *j* from several cells, and the probabilities of those ways add up:

$$\overline{bel}(j) = \sum_{\text{step}} P(\text{step}) \cdot bel\big((j - \text{step}) \bmod n\big).$$

This is the law of total probability: we sum over where the robot came from. The bar over *bel* marks the belief after the move, before the reading. A move adds no knowledge, so the belief blurs: the highest bar shrinks and its neighbours grow. The sum stays 1.

## The sensor step: update

The **sensor model** gives the probability of a reading in each cell: P("station" | a cell with a station) = 0.9 and P("station" | a cell without a station) = 0.05. For the reading "no station" these are 0.1 and 0.95. For a given reading this gives the **likelihood**, one number per cell. In code the package computes it: `corridor.likelihood(seen, sensor)`.

The update is Bayes' rule from lesson 6.1. The hypotheses are the cells, the prior is the belief after the move, and the observation is the reading:

$$bel(i) = \frac{P(\text{reading} \mid i) \cdot \overline{bel}(i)}{\sum_k P(\text{reading} \mid k) \cdot \overline{bel}(k)}.$$

We multiply and normalize, exactly as `posterior` in lesson 6.1 does. A reading adds knowledge, so the belief usually sharpens. When every product is 0, the reading is impossible under this belief and there is nothing to normalize.

## The filter's cycle and the Markov assumption

A **Bayes filter** repeats two steps over and over: a move and a reading.

```mermaid
flowchart LR
    B["belief bel"] -->|"move: prediction (predict)"| P["belief after the move"]
    P -->|"reading: update (update)"| B
```

After each reading the belief summarizes the whole history so far, so old readings need not be remembered. This works thanks to two assumptions, together called the **Markov assumption**:

- the position after a move depends only on the current position, not on how the robot got there;
- a reading depends only on the current cell.

When the assumptions do not hold, the filter still computes something, but its numbers are no longer exact. For example, on a wet floor the wheels slip in several steps in a row, while the motion model treats each step separately.

### Pseudocode

```
function PREDICT(bel, motion):
    new ← a list of n zeros
    for each cell i:
        for each pair (step, p) in motion:
            new[(i + step) mod n] ← new[(i + step) mod n] + bel[i] · p
    return new

function UPDATE(bel, likelihood):
    products ← [bel[i] · likelihood[i] for each cell i]
    total ← the sum of the products
    if total = 0: raise an error (impossible reading)
    return [x / total for each x in products]

bel ← [1/n, …, 1/n]
after each move and reading:
    bel ← UPDATE(PREDICT(bel, motion model), likelihood of the reading)
```

One step of the filter costs O(*n* · *k*) operations for *n* cells and *k* possible moves.

## When the filter cannot know

Take a loop of 20 cells with a station every 5 cells, by cells 0, 5, 10 and 15. Every stretch of the corridor looks the same. A robot in cell 2 and a robot in cell 7 get the same sequences of readings, so the filter can never tell them apart. The belief stays split into four equal parts, and the largest probability never exceeds 1/4 (experiment 4). This is not a fault of the filter. The filter correctly describes what cannot be known from such data. Moving one station by one cell is enough to give the stretches between stations different lengths, and the filter finds the position again.

The lesson for design: landmarks must be distinguishable. What matters is their arrangement, not just their number.

## A calibrated belief

The filter says "cell 5 with probability 0.85". Is the robot really in cell 5 in 85% of such situations? Yes, if the motion and sensor models are true. The belief is then **calibrated**. In experiment 3, cells given a probability between 0.8 and 0.9 (0.84 on average) were right in 85% of the steps. A filter that trusts its sensor too much (it assumes 0.99 and 0.01 instead of 0.9 and 0.05) declares itself sure sooner: it exceeds 0.8 after a median of 10 steps instead of 15, but it is then wrong in 25% of the runs instead of 12%. Its "0.85" means a hit in only 75% of the steps. A filter's certainty is worth as much as the models it is computed from.

## Limitations

- **Grid size.** The filter keeps a number for every cell. On a loop of 20 cells that is nothing, but a 100 m × 100 m hall divided into 10 cm × 10 cm squares has a million cells. When the robot's heading counts too, there are even more.
- **The models' numbers.** The probabilities of slipping and of sensor errors have to be measured. Numbers that are too optimistic give an overconfident belief (experiment 3).
- **A kidnapped robot.** When someone carries the robot somewhere else, the motion model does not expect it. A filter that was sure may cling to the old place for a long time. It helps to allow, in the motion model, a small chance of being moved anywhere.
- **Continuous position.** A real robot does not drive on cells. For a continuous position one uses a Kalman filter, when the belief can be described by a normal distribution, or a particle filter, which instead of a list of cells keeps a sample of possible positions, much like the sampling in lesson 6.2.

## Trace it by hand

### Worked example: six cells and one station

The loop has 6 cells and a station by cell 0. The robot sometimes stays where it is. The events are a reading "station", a move of one cell and a reading "no station":

<!-- generated:filter-trace example=corridor_worked lang=en -->
The corridor is a loop of 6 cells, 0 to 5; after cell 5 comes cell 0 again. “S” marks a charging station.

| Cell | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Station | S | | | | | |

- motion model: P(step = 0) = 0.2, P(step = 1) = 0.8;
- sensor model: P(“station” | a cell with a station) = 0.9, P(“station” | a cell without a station) = 0.1;
- events in order: reading “station”, move, reading “no station”;
- at the start the robot is equally likely to be in every cell.

**Event 1: reading “station”.**

| | 0 | 1 | 2 | 3 | 4 | 5 | Sum |
|---|---|---|---|---|---|---|---|
| Before the reading | ≈ 0.1667 | ≈ 0.1667 | ≈ 0.1667 | ≈ 0.1667 | ≈ 0.1667 | ≈ 0.1667 | 1 |
| P(“station” \| cell) | 0.9 | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 | |
| Product | 0.15 | ≈ 0.0167 | ≈ 0.0167 | ≈ 0.0167 | ≈ 0.0167 | ≈ 0.0167 | ≈ 0.2333 |
| After the reading | ≈ 0.6429 | ≈ 0.0714 | ≈ 0.0714 | ≈ 0.0714 | ≈ 0.0714 | ≈ 0.0714 | 1 |

**Event 2: move.**

| | 0 | 1 | 2 | 3 | 4 | 5 | Sum |
|---|---|---|---|---|---|---|---|
| Before the move | ≈ 0.6429 | ≈ 0.0714 | ≈ 0.0714 | ≈ 0.0714 | ≈ 0.0714 | ≈ 0.0714 | 1 |
| After the move | ≈ 0.1857 | ≈ 0.5286 | ≈ 0.0714 | ≈ 0.0714 | ≈ 0.0714 | ≈ 0.0714 | 1 |

For example, cell 1 after the move: 0.2 · 0.0714 (the robot was in cell 1 and stayed) + 0.8 · 0.6429 (it was in cell 0 and moved 1) ≈ 0.529.

**Event 3: reading “no station”.**

| | 0 | 1 | 2 | 3 | 4 | 5 | Sum |
|---|---|---|---|---|---|---|---|
| Before the reading | ≈ 0.1857 | ≈ 0.5286 | ≈ 0.0714 | ≈ 0.0714 | ≈ 0.0714 | ≈ 0.0714 | 1 |
| P(“no station” \| cell) | 0.1 | 0.9 | 0.9 | 0.9 | 0.9 | 0.9 | |
| Product | ≈ 0.0186 | ≈ 0.4757 | ≈ 0.0643 | ≈ 0.0643 | ≈ 0.0643 | ≈ 0.0643 | ≈ 0.7514 |
| After the reading | ≈ 0.0247 | ≈ 0.6331 | ≈ 0.0856 | ≈ 0.0856 | ≈ 0.0856 | ≈ 0.0856 | 1 |

After all events the most likely cell is 1, P ≈ 0.633.
<!-- /generated -->

After the first reading cell 0 has probability 0.643. The reading "station" is 9 times more likely at the station than at an empty cell, but there are 5 empty cells, so not everything gathers on cell 0. The move carries most of that probability to cell 1. The reading "no station" lowers cell 0 and raises the others, and cell 1 stays the most likely.

### Your turn

The loop has 5 cells and stations by cells 1 and 2. The robot sometimes moves two cells instead of one. The events are the same as in the example:

<!-- generated:filter-trace example=corridor_exercise lang=en show=inputs -->
The corridor is a loop of 5 cells, 0 to 4; after cell 4 comes cell 0 again. “S” marks a charging station.

| Cell | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Station | | S | S | | |

- motion model: P(step = 1) = 0.7, P(step = 2) = 0.3;
- sensor model: P(“station” | a cell with a station) = 0.8, P(“station” | a cell without a station) = 0.1;
- events in order: reading “station”, move, reading “no station”;
- at the start the robot is equally likely to be in every cell.
<!-- /generated -->

Fill in `task.py`:

- `AFTER_READING`: the belief after the first reading;
- `AFTER_MOVE`: the belief after the move;
- `AFTER_SECOND_READING`: the belief after the second reading;
- `MOST_LIKELY_CELL`: the number of the most likely cell at the end.

## Properties

| | Grid Bayes filter |
|---|---|
| Result | the distribution P(cell \| all moves and readings) |
| Cost of a step | O(*n* · *k*) operations for *n* cells and *k* possible moves |
| Memory | *n* numbers, no history of readings (the Markov assumption) |
| Prediction | keeps the sum 1, blurs the belief |
| Update | usually sharpens the belief; a reading impossible under the belief has no result |
| Symmetric corridor | the belief does not gather on one cell |
| Calibration | only when the motion and sensor models are true |

## Common mistakes

1. **No loop.** `predict` skips cells past the end of the list or runs off it. The probability of the last cells "falls off" the corridor and the sum shrinks. The cell after cell *n* − 1 is cell 0: take the cell number modulo *n*.
2. **Backwards.** `predict` sends `belief[i]` to cell *i* − step. The belief then moves the opposite way from the robot.
3. **Overwriting instead of adding.** `predict` assigns a value to the target cell instead of adding to it. When shares from two cells land in one cell, only the last one remains.
4. **Products not normalized.** `update` returns the products of belief and likelihood without dividing by their sum. The result does not sum to 1.
5. **Forgetting the belief.** `update` normalizes the likelihood alone. The filter then forgets everything it knew before the reading.
6. **Changing the belief in place.** `update` multiplies and divides the `belief` list it was given. The result is right, but the caller loses the old belief.

The lesson's tests catch each of these mistakes.

## Task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. Each belief is a list of five numbers for cells 0, 1, 2, 3 and 4, rounded to three decimal places. The tests accept an error of up to 0.002 in each cell.

### Part B: implementation

Implement two functions in `task.py`, following the pseudocode:

- `predict(belief, motion)`: the new belief after a move. `belief[i]` goes to cell `(i + step) % n` with probability `motion[step]`;
- `update(belief, likelihood)`: the new belief after a reading, that is the products `belief[i] * likelihood[i]` divided by their sum. When every product is 0, the function raises an error (a `ValueError`, or the `ZeroDivisionError` of a plain division).

The belief and the likelihood are lists of numbers, one per cell. A motion model is a dict {step: probability}. A step may be 0 or larger than *n*. Neither function changes its arguments.

The tests check:

- `predict` on examples: a certain step of one and of two cells, staying, two cells landing in one, and a blurring belief;
- `predict` at the end of the loop: from the last cell to cell 0, a step longer than the loop, and a loop of one cell;
- `update` on examples, including zeros in the belief and in the likelihood, and the same likelihood in every cell;
- that `update` raises an error for an impossible reading;
- that neither function changes its arguments;
- the whole filter on the warehouse loop: two runs of 60 steps in which your belief after every step equals the reference one.

`task.py` does not import `introai.probability.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/06_uncertainty/04_bayes_filter
```

Start with `predict`, then write `update`.

### Acceptance criteria

- All of the lesson's tests pass.
- You can explain why after the first reading "station" the belief has several peaks, and what later decides between them.
- You can explain why with stations at equal distances the filter is never sure.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **How `predict` computes.** Spreading (from each cell forward) and gathering (into each cell from the cells behind it) give the same result. The tests accept both.
- **Whether the models are true.** The numbers for slipping and for the sensor are examples. What wrong numbers do is shown in experiment 3.
- **Understanding.** Passing tests do not prove that you can explain what the filter cannot know.
- **Getting around the import ban.** The test detects a plain import of `introai.probability.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment, write down your prediction, then check it:

1. One run around the loop: the belief after every step and the robot's true position.
2. A better sensor or a steadier motion: after how many steps the filter is sure, and how often it is then wrong.
3. Does 0.8 mean 80%: the calibration of a filter that knows its sensor and of one that trusts it too much.
4. Stations at equal distances, and after moving one of them.
5. Your turn: your own corridor, motion and sensor.

## Review questions

1. Why does prediction never increase the largest probability? Can an update decrease it? Give an example.
2. The motion model assumes the wheels never slip (P(step = 1) = 1), and the sensor model assumes the sensor is never wrong (P("station" | a cell with a station) = 1 and P("station" | a cell without a station) = 0). What happens when the wheels slip once?
3. Someone carries a robot that was sure of its position to the other side of the loop. What will the filter do? How would you change the motion model so that the robot finds itself sooner, and what does that cost?
4. In experiment 2 the filter declares itself sure when the largest probability exceeds 0.8. What share of mistakes is consistent with calibration under such a rule? Do the experiment's results agree?
5. A robot works next to people and slows down near the packing station. How sure must its belief be before it speeds up? Who should set that threshold?

## If you get stuck

<details>
<summary>Hint 1: predict</summary>

Start with a list of zeros, `new = [0.0] * n`. For each cell `i` and each pair `step, p` from `motion.items()`, add `belief[i] * p` to `new[(i + step) % n]`. The `%` operator wraps the cell number back to the start of the loop.

</details>

<details>
<summary>Hint 2: update</summary>

Compute the list of products `belief[i] * likelihood[i]` and its sum. If the sum is 0, raise a `ValueError`. Otherwise return a new list in which each product is divided by the sum.

</details>

<details>
<summary>Hint 3: Part A</summary>

Work in a table with a column for each cell, as in the worked example. For the move, ask of each cell *j*: where could the robot have come from? From cell *j* − 1 with step 1, or from cell *j* − 2 with step 2, counting cell numbers modulo 5.

</details>

## Key takeaways

- A position the robot cannot see is described by a distribution over cells: the belief.
- A Bayes filter repeats two steps. A move shifts and blurs the belief (the law of total probability), and a reading sharpens it (Bayes' rule).
- Thanks to the Markov assumption the belief summarizes the whole history, and old readings need not be remembered.
- When different places look the same, no filter can tell them apart. Landmarks must be distinguishable.
- A filter's certainty is worth as much as its motion and sensor models.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/06_uncertainty/04_bayes_filter/](../../../solutions/06_uncertainty/04_bayes_filter/).
- Lesson 6.5 asks when it pays to get more information before making a decision, and in lesson 6.6 a classifier learns to recognize faults from data.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sections 14.1–14.3 (filtering, hidden Markov models, a localization example) and 26.4.1 (robot localization).
- S. Thrun, W. Burgard, D. Fox, *Probabilistic Robotics*, MIT Press, 2005, chapters 2 (the Bayes filter), 4.1 (the histogram filter) and 7–8 (mobile robot localization).
- D. Fox, W. Burgard, S. Thrun, "Markov localization for mobile robots in dynamic environments", *Journal of Artificial Intelligence Research* 11, 1999, pp. 391–427.
