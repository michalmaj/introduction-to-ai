**English** | [Polski](README.pl.md)

# Lesson 7.4 — k-means clustering

**Optional** · Prerequisites: 7.3 The perceptron and a small neural network (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- explain how learning without labels differs from learning with labels, and why it needs an objective;
- implement the k-means algorithm (Lloyd's algorithm) with its rules: ties, empty groups, stopping;
- explain why k-means ends in a local minimum, and what several starts and k-means++ give;
- choose the number of groups with the "elbow", and say what this method does not settle;
- tell when a straight-line distance describes the world badly, and tell a group in the data from its meaning.

## The problem

In the warehouse hall, workers collect goods from the shelves and carry them to a packing station. The manager wants to put up a few stations so that the walk from a pick to the nearest station is short. There is a log: the last 600 picks, each a cell next to a shelf, written as (row, column) on the map of the hall. The map shows that the picks crowd in a few places, because that is where the most ordered goods are stored.

This time the log has no labels. Nobody knows which pick "belongs" to which station, because there are no stations yet. They have to be found from the data alone.

If you did module 4: it is the same `picking` map (the file `data/maps/picking.txt`) on which the robot picked orders. The cells where goods are picked are the free cells next to a shelf.

## Intuition

Put the stations anywhere. Assign each pick to the nearest station. Now each station has its group of picks: move it to the middle of that group. After the move, some picks are closer to another station, so assign them again, and so on. When the assignment stops changing, the stations stand in the middles of their groups. That is k-means.

## Learning without labels

In lessons 7.1–7.3 every example had a label, and the model learned to predict it. In **unsupervised learning** there are no labels, and the program looks for structure in the data alone. The most common task is **clustering**: splitting the examples into groups of similar ones.

Without labels there is no accuracy. To say which grouping is better, we have to choose an **objective**. In k-means it is the sum of squared distances of the points from the centres of their groups:

$$\text{SSE} = \sum_{i=1}^{n} \lVert x_i - c_{g(i)} \rVert^2,$$

where *c*<sub>*j*</sub> is the centre of group *j* (for us, a station) and *g*(*i*) is the group of point *x*<sub>*i*</sub>. SSE stands for *sum of squared errors*. A small SSE means the points lie close to their stations. The square makes a far point weigh much more than a near one.

## Lloyd's algorithm

The k-means algorithm (in this form described by Stuart Lloyd) starts from *k* stations and repeats two steps:

1. **assignment:** each point goes to the nearest station;
2. **update:** each station moves to the mean of its points (the mean row and the mean column).

Three rules are needed so that two correct implementations give the same result:

- a point equally far from two stations goes to the station with the smaller number;
- a station that got no points stays where it was (a mean of nothing does not exist);
- the algorithm stops when the new assignment is the same as the previous one.

### Pseudocode

```
function K-MEANS(points, stations, at_most):
    assignment ← none
    updates ← 0
    while updates < at_most:
        new ← for each point the number of the nearest station (tie: the smaller number)
        if new = assignment: stop
        assignment ← new
        for each station j:
            if it has points: station j ← the mean of its points
            (otherwise it stays where it is)
        updates ← updates + 1
    return stations, assignment, updates
```

The number of updates is the number of times the stations moved. The first assignment is always followed by an update, so even stations that start at the means of their points give one update (which moves nothing). The last assignment, the unchanged one, is not an update. In the code, stations have indices from 0: station 1 is index 0.

**Why does it stop?** No step increases the SSE. Assigning to the nearest station cannot increase any point's distance. The mean is the point with the smallest sum of squared distances from the points of the group, so moving to the mean cannot increase the SSE either. There are finitely many possible assignments and the SSE does not grow, so the algorithm cannot go round in circles forever, and it eventually stops.

## Local minima and several starts

k-means stops when neither step improves anything. But that is only a **local minimum**, like the peak that hill climbing reaches in lesson 4.1. From other starting stations the algorithm can end in another grouping, with a higher SSE. For *k* = 4 and 50 starts from random points, only 8 end within 1% of the best SSE found (experiment 3).

That is why k-means is run many times and the run with the smallest SSE is kept, like the restarts in module 4. A better choice of start helps too. **k-means++** chooses the first station at random, and each next one with a probability proportional to the squared distance from the nearest station already chosen, so the starting stations are spread out. In our measurement k-means++ succeeds more often (13 of 50 for *k* = 4 and 18 of 50 for *k* = 5, against 8 and 13 for random starts), but most starts still end in a worse minimum. Nor does it always help: for *k* = 4 the worst k-means++ run (SSE 14,801) is worse than the worst random start (14,389). A better start reduces the number of restarts needed, but it does not replace them.

## How many groups? The elbow

The SSE falls with every station added, down to zero with one station per point. So the smallest SSE cannot decide *k*. A popular way is the **elbow**: plot the smallest SSE against *k* and look for the place after which the curve stops falling steeply. Here the SSE falls from 72,824 (*k* = 1) to 26,315 and 16,572, and then only slowly: 13,829, 11,181, 9,411… The elbow is at *k* = 3, because the data have three busy zones (experiment 2).

The elbow is a hint, not a rule. The number of stations is decided by what they cost and how much they shorten the walk, and those numbers are known to the manager, not to the algorithm.

## A straight line against the walk between shelves

k-means measures distance in a straight line. A worker walks along the aisles. The mean of a group's coordinates can land in the middle of a shelf: with *k* = 3 one of the three stations lands on a shelf (experiment 4). After moving the stations to the nearest free cells, the mean straight-line distance is 4.76 cells, while the mean walk, computed by breadth-first search as in module 2, is as much as 6.27 cells.

This can be improved by choosing for each group the free cell with the smallest total walk to its points. Such a cell is the group's **medoid** by walking distance. The mean walk then drops to 6.05 cells. An algorithm that chooses stations among the cells from the start and counts the walk instead of the straight line is called k-medoids. It is slower, because a mean cannot simply be computed in it.

## Groups in the data and their meaning

k-means works on any numbers. On the standardized measurements of the robots of lesson 7.1, five groups do not correspond to five repairs (experiment 5). Three groups are almost only healthy robots: k-means split the healthy majority, because that is where most points are. One group gathers 176 of the 203 robots with an overload, but also 118 healthy ones, and one gathers 75 of the 87 robots with a worn battery and 19 of the 25 with a broken charger, together with 105 healthy ones. Clustering finds structure in the data. What it means has to be said by a person, or by labels.

## Limitations

- **A person chooses the number of groups.** The elbow can be blurred, and SSE knows nothing of costs.
- **Round groups of similar size.** k-means splits the space with straight boundaries halfway between stations, so it copes badly with elongated groups or groups of very different density.
- **Units.** As in kNN, features in different units have to be standardized first (lesson 7.1). The rows and columns of the map have the same unit, so we do not do it here.
- **Distance.** A straight line does not always describe the world, and a mean can land where nothing can stand.

## Trace it by hand

### Worked example: eight picks, two stations

<!-- generated:kmeans-step example=kmeans_worked lang=en -->
Pick points (row, column) and the starting stations:

| Point | Row | Column |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 2 | 1 |
| 3 | 1 | 3 |
| 4 | 5 | 5 |
| 5 | 6 | 6 |
| 6 | 6 | 4 |
| 7 | 1 | 5 |
| 8 | 2 | 5 |

Station 1: (1, 1). Station 2: (5, 5).

**Update 1.** Squared distances to the stations and the nearest station:

| Point | To station 1 | To station 2 | Station |
|---|---|---|---|
| 1 | 0 | 32 | 1 |
| 2 | 1 | 25 | 1 |
| 3 | 4 | 20 | 1 |
| 4 | 32 | 0 | 2 |
| 5 | 50 | 2 | 2 |
| 6 | 34 | 2 | 2 |
| 7 | 16 | 16 | 1 (tie) |
| 8 | 17 | 9 | 2 |

The new stations are the means of their points:

- station 1, points 1, 2, 3, 7: ((1 + 2 + 1 + 1) / 4, (1 + 1 + 3 + 5) / 4) = (1.25, 2.5);
- station 2, points 4, 5, 6, 8: ((5 + 6 + 6 + 2) / 4, (5 + 6 + 4 + 5) / 4) = (4.75, 5).

SSE = 24.5.

**Update 2.** Squared distances to the stations and the nearest station:

| Point | To station 1 | To station 2 | Station |
|---|---|---|---|
| 1 | 2.3125 | 30.0625 | 1 |
| 2 | 2.8125 | 23.5625 | 1 |
| 3 | 0.3125 | 18.0625 | 1 |
| 4 | 20.3125 | 0.0625 | 2 |
| 5 | 34.8125 | 2.5625 | 2 |
| 6 | 24.8125 | 2.5625 | 2 |
| 7 | 6.3125 | 14.0625 | 1 |
| 8 | 6.8125 | 7.5625 | 1 (change) |

The new stations are the means of their points:

- station 1, points 1, 2, 3, 7, 8: ((1 + 2 + 1 + 1 + 2) / 5, (1 + 1 + 3 + 5 + 5) / 5) = (1.4, 3);
- station 2, points 4, 5, 6: ((5 + 6 + 6) / 3, (5 + 6 + 4) / 3) ≈ (5.6667, 5).

SSE ≈ 19.8667.

The next assignment is the same, so the algorithm stops after 2 updates.
<!-- /generated -->

Point 7 is equally far from both starting stations, so it goes to station 1, which has the smaller number. After the first update station 1 moves to the right, and point 8 is now closer to it than to station 2, so in the second assignment it changes group. The third assignment is the same as the second: the algorithm stops after 2 updates.

### Your turn

Eight other picks and two starting stations:

<!-- generated:kmeans-step example=kmeans_exercise lang=en show=inputs -->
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
<!-- /generated -->

Make one assignment and one update, then check the second assignment. Fill in `task.py`:

- `AT_FIRST_STATION`: how many picks go to station 1 in the first assignment;
- `FIRST_STATION` and `SECOND_STATION`: stations 1 and 2 after the first update, as tuples (row, column);
- `SSE_AFTER`: the SSE after the first update (the new stations, the first assignment);
- `ASSIGNMENT_CHANGES`: whether the second assignment differs from the first (`True` or `False`).

## Properties

| | k-means |
|---|---|
| Data | points without labels and the number of groups *k* |
| Objective | the smallest sum of squared distances from the group centres (SSE) |
| Step | assignment to the nearest centre, then the mean of each group |
| Convergence | the SSE does not grow; the algorithm stops after finitely many steps, in a local minimum |
| Cost | *n* · *k* distances per assignment |
| Start | the result depends on the start: several starts, k-means++ |
| Ties | a point to the station with the smaller number; an empty station stays where it is |

## Common mistakes

1. **A tie to the later station.** `assign` compares with `<=`, so a point equally far from two stations goes to the station with the larger number.
2. **An empty station jumps away.** `update_centroids` moves a station without points to (0, 0). Such a station should stay where it is.
3. **The old station in the mean.** `update_centroids` averages the group's points and the old station, as if it were one more point.
4. **Distances instead of squares.** `sse` adds plain distances. The objective of k-means is the sum of squares.
5. **One update too many.** `k_means` also counts the last assignment, the unchanged one, as an update.
6. **Stations changed in place.** `update_centroids` writes the new stations into the list it was given. Code that uses that list loses the starting stations.
7. **The nearest station instead of its own.** `sse` measures each point to the nearest station, not to the one from the assignment. After an update these differ: a point can be nearer to another station, but until the next assignment it belongs to its own group.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. Write the number of picks as an integer, the stations as tuples (row, column) and the SSE as a number, with values rounded to three decimal places and written with a decimal point. The last answer is `True` or `False`. The tests accept an error of up to 0.002.

### Part B: implementation

Implement four functions in `task.py`, following the pseudocode:

- `assign(points, centroids)`: a list with the index of the nearest station for each point, on a tie the smaller index;
- `update_centroids(points, labels, centroids)`: a new list of stations: the means of each group's points, and a station without points stays where it is;
- `sse(points, centroids, labels)`: the sum of squared distances of the points from their stations;
- `k_means(points, centroids, max_iterations=100)`: the triple (stations, assignment, number of updates). After `max_iterations` updates the function stops and returns the assignment that the last update used.

A point is a tuple of numbers, e.g. (3.0, 12.0). The stations are a list of points, and an assignment is a list of station indices (0, 1, …). No function changes its arguments.

The tests check:

- `assign` on examples, including ties of two and three stations in both orders;
- `update_centroids`: the means, a group with one point, empty groups and three coordinates;
- `sse` on examples, including a point assigned to the farther station (as after an update);
- `k_means` on the worked example (2 updates), for stations already at the means (1 update), with a station far from all points (it stays in place) and on the 600 picks from k-means++ starts, against the reference, including the number of updates;
- that `k_means` honours `max_iterations` and that its result is stable (every point is assigned to the nearest of the returned stations);
- that the functions do not change their arguments.

`task.py` does not import `introai.learning.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/07_machine_learning/04_k_means
```

Start with `assign`, then write `update_centroids` and `sse`, and finally `k_means`.

### Acceptance criteria

- All of the lesson's tests pass.
- You can explain why k-means stops, and why not always in the best grouping.
- You can explain why the smallest SSE does not say how many stations to put up.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **How you compute.** A loop, `min` with a key, or sums collected in one pass give the same result. The tests accept any way that keeps the rules.
- **The square root in `assign`.** The nearest station is the same for the distance and for its square, so the tests do not check which one you compare.
- **The choice of start and the number of starts.** The course package provides k-means++ and the restarts.
- **Understanding.** Passing tests do not prove that you can explain what a group means.
- **Ways around the import ban.** The test detects a plain import of `introai.learning.reference`, not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. The picks on the map and three stations from your `k_means`.
2. The elbow: the smallest SSE for *k* from 1 to 8.
3. Local minima: how many of 50 starts, random and k-means++, end in the best grouping.
4. A straight line against the walk between shelves: stations on a shelf, moved to free cells and chosen by the walk.
5. Groups of robots of the service log against their repairs.
6. Your turn: another *k*.

## Review questions

1. Why does the SSE never grow while k-means runs? Why does the algorithm stop after finitely many steps?
2. For *k* = 4 only 8 of 50 random starts and 13 of 50 k-means++ starts end within 1% of the best SSE. What would you do in practice? What in module 4 does this connect to?
3. The SSE falls with every station, down to zero. Why don't we choose the *k* with the smallest SSE? How would you decide how many stations to put up?
4. One of the stations lands on a shelf, and the mean walk (6.27 cells) is longer than the straight-line distance (4.76 cells). Where does the difference come from? How would you improve the choice of stations so that the walk counts?
5. Five groups of robots of the service log do not correspond to five repairs. Why? What could such groups still be useful for?

## If you get stuck

<details>
<summary>Hint 1: assign and sse</summary>

For each point start with `best = 0` and go through the stations `1, 2, …`. Change `best` only when the squared distance is strictly smaller; then a tie stays with the smaller index. A small helper `squared_distance(a, b)`, which you write yourself, comes in handy. `sse` is the sum of `squared_distance(p, centroids[label])` over the pairs of `zip(points, labels)`.

</details>

<details>
<summary>Hint 2: update_centroids</summary>

For each `j` collect the points labelled `j`. If the list is not empty, compute the mean of each coordinate and store a tuple. If it is empty, append `tuple(centroids[j])`. Build a new list; do not change `centroids`.

</details>

<details>
<summary>Hint 3: k_means</summary>

Keep `labels = None` and a counter `updates = 0`. In a loop `while updates < max_iterations` compute the new assignment. If it equals `labels`, break. Otherwise remember it, update the stations and increase the counter. At the end return the triple.

</details>

## What to remember

- Learning without labels needs an objective: in k-means, the sum of squared distances from the group centres.
- k-means alternates assigning the points and moving the centres. The SSE does not grow, and the algorithm stops in a local minimum.
- The result depends on the start: several starts and k-means++ reduce the risk of a bad grouping.
- The elbow points at the number of groups, but a person decides it. A group in the data has no meaning until someone gives it one.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/07_machine_learning/04_k_means/](../../../solutions/07_machine_learning/04_k_means/).
- [Lesson 7.5](../05_decision_trees/README.md) goes back to the service log and learns a decision tree from it: rules like the ones the technician wrote.
- [Lesson 7.6](../06_linear_regression/README.md) predicts a number instead of a group or a label, and [lesson 7.7](../07_neuroevolution/README.md) chooses the weights of a network with a genetic algorithm.

## References

- S. P. Lloyd, "Least squares quantization in PCM", *IEEE Transactions on Information Theory* 28(2), 1982, pp. 129–137.
- J. MacQueen, "Some methods for classification and analysis of multivariate observations", *Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability* 1, 1967, pp. 281–297.
- D. Arthur, S. Vassilvitskii, "k-means++: the advantages of careful seeding", *Proceedings of the 18th ACM-SIAM Symposium on Discrete Algorithms*, 2007, pp. 1027–1035.
- T. Hastie, R. Tibshirani, J. Friedman, *The Elements of Statistical Learning*, 2nd ed., Springer, 2009, section 14.3.6 (k-means).
- C. M. Bishop, *Pattern Recognition and Machine Learning*, Springer, 2006, section 9.1 (k-means clustering).
