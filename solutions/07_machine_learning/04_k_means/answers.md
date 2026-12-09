**English** | [Polski](answers.pl.md)

# Lesson 7.4 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/07_machine_learning/04_k_means/README.md).

## Part A

```python
AT_FIRST_STATION = 3
FIRST_STATION = (1.333, 2.0)
SECOND_STATION = (4.8, 5.4)
SSE_AFTER = 30.667
ASSIGNMENT_CHANGES = False
```

<!-- generated:kmeans-step example=kmeans_exercise lang=en -->
Pick points (row, column) and the starting stations:

| Point | Row | Column |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 1 | 3 |
| 3 | 2 | 2 |
| 4 | 2 | 7 |
| 5 | 5 | 5 |
| 6 | 6 | 6 |
| 7 | 5 | 7 |
| 8 | 6 | 2 |

Station 1: (1, 2). Station 2: (6, 5).

**Update 1.** Squared distances to the stations and the nearest station:

| Point | To station 1 | To station 2 | Station |
|---|---|---|---|
| 1 | 1 | 41 | 1 |
| 2 | 1 | 29 | 1 |
| 3 | 1 | 25 | 1 |
| 4 | 26 | 20 | 2 |
| 5 | 25 | 1 | 2 |
| 6 | 41 | 1 | 2 |
| 7 | 41 | 5 | 2 |
| 8 | 25 | 9 | 2 |

The new stations are the means of their points:

- station 1, points 1, 2, 3: ((1 + 1 + 2) / 3, (1 + 3 + 2) / 3) ≈ (1.3333, 2);
- station 2, points 4, 5, 6, 7, 8: ((2 + 5 + 6 + 5 + 6) / 5, (7 + 5 + 6 + 7 + 2) / 5) = (4.8, 5.4).

SSE ≈ 30.6667.

The next assignment is the same, so the algorithm stops after 1 update.
<!-- /generated -->

Station 1 gets the three picks of the top left corner, and station 2 the other five, including pick 8 at (6, 2): its squared distance to station (1, 2) is 25, and to (6, 5) only 9. After the update station 2 moves to (4.8, 5.4), so pick 8 is at 13 from it and at more than 21 from the new station 1 at (1.333, 2). So it stays in its group, although it lies far from the group's other points, and the second assignment is the same as the first. The algorithm stops after one update, and the largest part of the SSE (13 of 30.667) comes from pick 8.

## Part B

The reference solution follows the lesson's pseudocode. `assign` starts from station 0 and changes its choice only for a strictly smaller distance. `update_centroids` builds a new list and copies a station without points unchanged. `k_means` keeps the previous assignment (`None` at first) and a counter of updates.

Alternatives:

- [update_with_running_sums.py](alternatives/update_with_running_sums.py) collects the sums of the coordinates and the sizes of the groups in one pass over the points, then divides;
- [assign_with_min_key.py](alternatives/assign_with_min_key.py) takes `min` over the indices with the key (distance, index), so on a tie the smaller index wins.

## Review questions

### 1. Why the SSE does not grow, and why the algorithm stops

Assigning each point to the nearest station cannot increase its distance, so it does not increase the SSE. The mean of a group is the point with the smallest sum of squared distances from the group's points, so moving a station to the mean does not increase the SSE either. Each step leaves the SSE unchanged or lowers it. There are finitely many assignments of *n* points to *k* stations and the SSE does not grow, so with a fixed tie rule the algorithm cannot go round in circles forever and stops after finitely many steps.

A good answer includes:

- that both steps do not increase the SSE (the nearest station; the mean minimizes the sum of squares);
- that there are finitely many assignments, so the algorithm cannot go round in circles forever.

### 2. Local minima in practice

I would run k-means many times from different starts and keep the run with the smallest SSE. One run on 600 points takes a fraction of a second, so 20–50 starts cost little. It is best to start with k-means++, which succeeds more often (13 and 18 of 50 instead of 8 and 13). It is the same problem as with hill climbing and simulated annealing in module 4: a local algorithm ends in the nearest dip, and restarts and a better start help.

A good answer includes:

- many starts and the smallest SSE (optionally k-means++);
- the link to local search and restarts in module 4.

### 3. Why not the smallest SSE

The SSE always falls when a station is added, and at *k* = *n* it drops to zero: each point has its own station. The smallest SSE would therefore always choose as many stations as picks, which makes no sense. The elbow (here *k* = 3) shows where more stations stop giving much. The decision should, however, weigh the cost of a station (space, equipment, people) against the walking time saved. For example, a fourth station shortens the mean walk only from 6.27 to 5.99 cells (experiment 6).

A good answer includes:

- that the SSE falls to zero, so alone it cannot choose *k*;
- the elbow as a hint, and the cost of stations or another criterion from outside the data.

### 4. A station on a shelf

k-means minimizes squared straight-line distances and knows nothing of shelves. The mean of a group's coordinates can land in the middle of a shelf, and the walk between two cells on opposite sides of a shelf is much longer than the straight line. One can move the station to the nearest free cell or, better, choose for each group the free cell with the smallest total walk to its points (the medoid by walking distance: 6.05 instead of 6.27). A fuller solution is the k-medoids algorithm with distances computed by breadth-first search.

A good answer includes:

- that k-means counts straight lines and means, not walks;
- a fix: a free cell, the medoid by the walk, or k-medoids.

### 5. Groups of robots against repairs

k-means splits the space to lower the SSE, and most points are healthy robots, so three of the five groups split the healthy majority. Rare faults do not form separate dense crowds, only "tails" next to the healthy robots. Clustering does not know what matters to the service. Such groups can still be useful: to look through unusual robots (e.g. a group with a high temperature and a low speed), to check whether the data contain subgroups (other robot models), or as a feature for another model. A person has to give a group its meaning.

A good answer includes:

- that the groups come from the density of the data and the SSE, not from labels, and healthy robots dominate;
- an example of use, and that the meaning comes from a person or from labels.

## Notebook measurements

Reference version, the same computer as for the earlier lessons.

| Measurement | Result |
|---|---|
| Data | 600 picks on 207 distinct cells (272 cells next to a shelf) |
| Experiment 1, *k* = 3 (the best of 10 k-means++ starts) | stations (5.58, 7.58), (10.8, 30.53), (7.84, 20.03); 5 updates; SSE 16,572; 203, 202 and 195 picks |
| Experiment 2, the smallest SSE of 10 starts, *k* = 1…8 | 72,824 / 26,315 / 16,572 / 13,829 / 11,181 / 9,411 / 8,066 / 7,012 |
| Experiment 3, *k* = 4, within 1% of the best | random starts 8 of 50, k-means++ 13 of 50 |
| Experiment 3, *k* = 5, within 1% of the best | random starts 13 of 50, k-means++ 18 of 50 |
| Experiment 4, the station on a shelf | (7.84, 20.03) |
| Experiment 4, stations moved to free cells | straight line 4.76, walk 6.27 cells |
| Experiment 4, cells chosen by the walk | straight line 4.84, walk 6.05 cells |
| Experiment 5, groups of robots (5 groups) | 495 of 512, 458 of 465 and 492 of 502 are `wait`; a group with 176 `reduce_load` and 118 `wait`; a group with 75 `replace_battery`, 19 `repair_charger` and 105 `wait` |
| Experiment 6, *k* = 4 | SSE 13,773, walk 5.99 cells |
| Notebook running time | about 16 s per language |

For *k* = 4 the best of 10 starts in experiment 2 has an SSE of 13,829, while the best of 100 starts in experiment 3 has 13,745, so 10 starts were not enough to find the best known grouping. In experiment 6 another seed gave 13,773.
