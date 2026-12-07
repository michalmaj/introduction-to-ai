**English** | [Polski](answers.pl.md)

# Lesson 6.4 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/06_uncertainty/04_bayes_filter/README.md).

## Part A

```python
AFTER_READING = [0.053, 0.421, 0.421, 0.053, 0.053]
AFTER_MOVE = [0.053, 0.053, 0.311, 0.421, 0.163]
AFTER_SECOND_READING = [0.073, 0.016, 0.096, 0.587, 0.227]
MOST_LIKELY_CELL = 3
```

<!-- generated:filter-trace example=corridor_exercise lang=en -->
The corridor is a loop of 5 cells, 0 to 4; after cell 4 comes cell 0 again. “S” marks a charging station.

| Cell | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Station | | S | S | | |

- motion model: P(step = 1) = 0.7, P(step = 2) = 0.3;
- sensor model: P(“station” | a cell with a station) = 0.8, P(“station” | a cell without a station) = 0.1;
- events in order: reading “station”, move, reading “no station”;
- at the start the robot is equally likely to be in every cell.

**Event 1: reading “station”.**

| | 0 | 1 | 2 | 3 | 4 | Sum |
|---|---|---|---|---|---|---|
| Before the reading | 0.2 | 0.2 | 0.2 | 0.2 | 0.2 | 1 |
| P(“station” \| cell) | 0.1 | 0.8 | 0.8 | 0.1 | 0.1 | |
| Product | 0.02 | 0.16 | 0.16 | 0.02 | 0.02 | 0.38 |
| After the reading | ≈ 0.0526 | ≈ 0.4211 | ≈ 0.4211 | ≈ 0.0526 | ≈ 0.0526 | 1 |

**Event 2: move.**

| | 0 | 1 | 2 | 3 | 4 | Sum |
|---|---|---|---|---|---|---|
| Before the move | ≈ 0.0526 | ≈ 0.4211 | ≈ 0.4211 | ≈ 0.0526 | ≈ 0.0526 | 1 |
| After the move | ≈ 0.0526 | ≈ 0.0526 | ≈ 0.3105 | ≈ 0.4211 | ≈ 0.1632 | 1 |

For example, cell 3 after the move: 0.7 · 0.4211 (the robot was in cell 2 and moved 1) + 0.3 · 0.4211 (it was in cell 1 and moved 2) ≈ 0.421.

**Event 3: reading “no station”.**

| | 0 | 1 | 2 | 3 | 4 | Sum |
|---|---|---|---|---|---|---|
| Before the reading | ≈ 0.0526 | ≈ 0.0526 | ≈ 0.3105 | ≈ 0.4211 | ≈ 0.1632 | 1 |
| P(“no station” \| cell) | 0.9 | 0.2 | 0.2 | 0.9 | 0.9 | |
| Product | ≈ 0.0474 | ≈ 0.0105 | ≈ 0.0621 | ≈ 0.3789 | ≈ 0.1468 | ≈ 0.6458 |
| After the reading | ≈ 0.0733 | ≈ 0.0163 | ≈ 0.0962 | ≈ 0.5868 | ≈ 0.2274 | 1 |

After all events the most likely cell is 3, P ≈ 0.587.
<!-- /generated -->

After the first reading the cells with a station (1 and 2) have the product 0.2 · 0.8 = 0.16, and the others 0.2 · 0.1 = 0.02. The sum is 0.38, so the stations get 0.16 / 0.38 ≈ 0.421 each, and the other cells 0.02 / 0.38 ≈ 0.053 each. In the move, cell *j* receives 0.7 of the probability of cell *j* − 1 and 0.3 of cell *j* − 2. For example, cell 3 gets 0.7 · 0.421 from cell 2 and 0.3 · 0.421 from cell 1, together 0.421. Cell 0 gets shares from cells 4 and 3, because the corridor is a loop. The reading "no station" multiplies the station cells by 0.2 and the others by 0.9. Most is left on cell 3: the robot has most likely passed both stations.

## Part B

The reference solution follows the lesson's pseudocode. `predict` spreads the probability of each cell forward, and `update` multiplies, sums and divides by the sum, raising a `ValueError` when the sum is 0.

Alternatives:

- [predict_by_gathering.py](alternatives/predict_by_gathering.py) gathers the probability of each cell *j* from the cells behind it: Σ P(step) · bel((*j* − step) mod *n*). It is the lesson's formula, computed from the side of the target cell;
- [update_with_normalize_helper.py](alternatives/update_with_normalize_helper.py) multiplies, then calls a small normalizing function, like `normalize` in lesson 6.1.

## Review questions

### 1. Prediction and the largest probability

After a move each cell gets a weighted average of several cells: Σ P(step) · bel(*j* − step), and the weights P(step) sum to 1. A weighted average cannot exceed the largest of the averaged numbers, so the largest probability after a move is at most what it was before. An update can decrease it when the reading contradicts the peak. The belief [0.8, 0.2] and the likelihood [0.2, 0.8] give the products 0.16 and 0.16, that is the belief [0.5, 0.5]. On the warehouse loop a false "station" reading does this when the filter is sure of a cell without a station: it lowers that peak and raises the cells by stations. The drops of the largest probability between stations in experiment 4, on the other hand, come mainly from prediction, which blurs the belief.

A good answer includes:

- that prediction is a weighted average, so it does not exceed the maximum;
- an example of an update that decreases the largest probability.

### 2. A model without slips and a sensor without errors

Such a filter zeroes every cell that does not fit a reading, and moves the belief without blurring it. After a few readings it is sure of one cell. When the wheels slip, the robot stands one cell behind the cell the filter points to, and that true cell already has probability 0. At the first reading that differs between the true cell and the cell the filter points to, every product is 0: the reading is "impossible", and `update` raises an error. Until such a reading comes, the filter is sure and wrong. A model that rules out events that can really happen cannot correct itself.

A good answer includes:

- that the true cell has probability 0;
- that the first contradicting reading gives all zeros and an error in `update`;
- the lesson: models should not give zero probability to things that can happen.

### 3. A kidnapped robot

After the move the true cell has a very small probability, because the earlier readings spoke for the old place. One reading can raise one cell against another at most 18 times (0.9 / 0.05), so the filter needs many readings before the belief moves to the new place. Until then it is sure and wrong. It helps to add to the motion model a small chance ε of being moved anywhere: after each move the new belief is (1 − ε) · prediction + ε / *n*. No cell then drops almost to zero, so the filter finds itself sooner. The cost is that after each move the largest probability does not exceed 1 − ε + ε / *n*. A reading can raise it afterwards, but the next move lowers it again, so the filter is always a little less sure, and a single wrong reading moves the belief to a wrong place more easily.

A good answer includes:

- that the filter clings to the old place, because the new one has almost zero probability;
- a mixture with the uniform distribution (or another way to keep every cell's probability above zero);
- the cost: less certainty, or more sensitivity to wrong readings.

### 4. The 0.8 rule and calibration

At the moment the filter declares itself sure, the largest probability is at least 0.8. If the belief is calibrated, the filter is then wrong in at most about 20% of cases, and usually less, because the probability is often higher than 0.8. In experiment 2 the share of mistakes was between 12% and 18%, so the results agree with calibration. Experiment 3 checks this directly: with the true sensor model, cells given a probability between 0.8 and 0.9 were right in 85% of the steps.

A good answer includes:

- the upper bound: about 20% of mistakes;
- the comparison with the results of experiment 2 (12–18%).

### 5. A threshold near people

The threshold follows from the costs of a mistake, as in lesson 6.3: driving fast past people with a wrong position may injure someone, while slowing down needlessly only costs time. So the threshold should be very high, and the belief itself must be calibrated, or else "0.999" means nothing (experiment 3). The number should not be set by the programmer alone. The decision belongs to the people responsible for safety in the warehouse, and it should rest on measurements on the real robot. An independent safeguard is often added too, e.g. a proximity sensor that stops the robot whatever the filter believes.

A good answer includes:

- that the threshold follows from unequal costs of mistakes;
- that a high threshold makes sense only with a calibrated belief;
- who is responsible for the threshold and what it rests on (measurements, safety rules), or an independent safeguard.

## Notebook measurements

Reference version, the same computer as for the earlier lessons.

| Measurement | Result |
|---|---|
| Experiment 1, the run with seed 3 | after 3 steps two peaks (cells 3 and 10, about 0.34 each); the largest probability exceeds 0.8 after step 17, on the true cell 5 |
| Experiment 2, slips 10%, sensor 0.9 / 0.05 | 500/500 runs above 0.8; median 15 steps; 12% wrong |
| Experiment 2, slips 10%, sensor 0.8 / 0.1 | 500/500; median 32 steps; 17% wrong |
| Experiment 2, slips 20%, sensor 0.9 / 0.05 | 500/500; median 19 steps; 18% wrong |
| Experiment 2, slips 20%, sensor 0.8 / 0.1 | 445/500; median 74 steps; 16% wrong |
| Experiment 3, the filter knows the sensor: mean P in a range → hits | 0.33 → 30%; 0.50 → 51%; 0.71 → 71%; 0.84 → 85%; 0.93 → 94% |
| Experiment 3, the filter assumes a sensor 0.99 / 0.01 | 0.34 → 25%; 0.50 → 46%; 0.71 → 62%; 0.85 → 75%; 0.95 → 88% |
| Experiment 3, above 0.8 after (median) / wrong then | the filter that knows the sensor: 15 steps / 12%; the overconfident filter: 10 steps / 25% |
| Experiment 4, a station every 5 cells | 0/200 runs above 0.8; the largest probability never exceeds 0.25 |
| Experiment 4, one station moved by one cell | 200/200; median 28 steps; 10% wrong |
| Experiment 5, the default corridor `..S.......S.S.......` | 200/200; median 17 steps; 10% wrong |
| Notebook running time | about 15 s per language |

In experiment 2 a weaker sensor slows localization down more than more frequent slips, and both together hurt the most: at every step the move blurs the belief more than a weak reading sharpens it. The last row of experiment 2 shows that in 55 of 500 runs the filter did not get above 0.8 even after 200 steps. In experiment 4, on the loop with the moved station, the largest probability rises at the stations and drops between them, because between stations the readings say little while the slips add up.
