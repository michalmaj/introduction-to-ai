**English** | [Polski](answers.pl.md)

# Lesson 4.6 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/04_nature_inspired/06_boids/README.md).

## Part A

Answer:

```python
NEIGHBOURS = [1, 2, 3]
SEPARATION = [0.0, -2.0]
ALIGNMENT = [0.1, -0.1]
COHESION = [0.0, -0.5]
NEW_VELOCITY = [0.212, -0.212]
POLARIZATION = 0.5
```

<!-- generated:boids-table example=boids_exercise lang=en -->
A 20 × 12 m hall closed into a loop. A robot sees 3 m far, the personal space is 1 m. Weights: separation 0.1, alignment 0.5, cohesion 0.2. Speed from 0.1 to 0.3 m per step.

| Robot | Position | Velocity | Offset from M | Distance | Seen by M? | Inside the personal space? |
|---|---|---|---|---|---|---|
| M | (19, 6) | (0.2, 0.1) | | | | |
| P | (1, 6) | (0.4, 0) | (2, 0) | 2 | yes | no |
| Q | (19, 6.5) | (0.1, 0.2) | (0, 0.5) | 0.5 | yes | yes |
| R | (17, 4) | (0.4, −0.2) | (−2, −2) | 2.828 | yes | no |
| T | (15, 6) | (−0.3, 0) | (−4, 0) | 4 | no | no |

- Separation: Q: −(0, 0.5) / 0.25 = (0, −2). Total (0, −2).
- Alignment: the mean velocity of the robots M sees (0.3, 0) minus M's velocity (0.2, 0.1) = (0.1, −0.1).
- Cohesion: the mean offset to the robots M sees = (0, −0.5).
- After steering: (0.2, 0.1) + 0.1 · separation + 0.5 · alignment + 0.2 · cohesion = (0.25, −0.25), speed 0.354.
- The speed 0.354 is above 0.3, so the vector is shortened to that length: M's new velocity is (0.2121, −0.2121).
<!-- /generated -->

Robot P stands at the left wall, but on the loop it is only 2 m from M: the offset through the wall is (2, 0), not (−18, 0). Robot T is 4 m away, so M does not see it. Only Q is inside M's personal space, and only Q pushes. After steering the speed is 0.354 m per step, above the limit of 0.3, so we shorten the vector (0.25, −0.25) to length 0.3 without changing its direction.

<!-- generated:boids-table example=polarization_exercise lang=en -->
| Robot | Velocity | Speed | Heading |
|---|---|---|---|
| 1 | (0.3, 0) | 0.3 | (1, 0) |
| 2 | (0, 0.2) | 0.2 | (0, 1) |
| 3 | (0.1, 0) | 0.1 | (1, 0) |
| 4 | (0, −0.4) | 0.4 | (0, −1) |

The headings add up to (2, 0), of length 2, so the polarization is 2 / 4 = 0.5.
<!-- /generated -->

Two robots head east, one north and one south. The headings north and south cancel, and the two east give the sum (2, 0). Speeds do not matter: robot 3 is three times slower than robot 1 and counts the same.

## Part B

The reference solution follows the lesson's pseudocode. `step` first computes all new velocities from the unchanged fleet, then builds a new list of robots with `hall.move`.

Alternatives:

- [neighbours_by_squared_distance.py](alternatives/neighbours_by_squared_distance.py) compares the squared distance with the squared radius and takes no square root.
- [polarization_from_angles.py](alternatives/polarization_from_angles.py) turns each velocity into an angle and adds the angle's cosine and sine.
- [step_from_a_snapshot.py](alternatives/step_from_a_snapshot.py) keeps a copy of the fleet before the step and reads only from it, while it replaces the robots of a second list one by one.

## Review questions

### 1. A robot among its own neighbours

If a robot saw itself, its own velocity would enter the mean velocity of the neighbours, and the offset (0, 0) the mean of the offsets. Both means would shift towards the robot itself, so alignment and cohesion would be weaker: with *k* neighbours in sight, they would keep exactly *k* / (*k* + 1) of their strength. With one neighbour that is half the strength. Separation would not change, because a robot on the same spot is skipped.

A good answer includes:

- what enters both means;
- the weaker rules (most with few neighbours);
- the remark that separation is not affected.

### 2. Why |*d*|<sup>2</sup>

The vector −*d* / |*d*|<sup>2</sup> points away from the neighbour and has length 1 / |*d*|. The closer the neighbour, the harder it pushes, and as the distance approaches zero the force grows without bound. It works like a bumper that stiffens as you get closer. If every neighbour inside the personal space pushed equally hard (the unit vector −*d* / |*d*|), a robot at 0.9 m and a robot at 0.1 m would contribute the same. The weak separation would then lose to cohesion and robots would touch more often. The version −*d* is worse still: a close neighbour pushes less than a far one.

A good answer includes:

- the contribution's length 1 / |*d*|;
- the effect: the force grows as robots get closer;
- the comparison with equal pushing and what it means for collisions.

### 3. A polarization of 0.56

This is seed 1. After 300 steps the fleet forms two groups of 14 and 26 robots. Each of them is ordered (polarization 0.98 within the group), but they head in directions about 120° apart. Robots of different groups do not see each other, so alignment cannot bring them together. The polarization after 100 and 200 steps was 0.60 and 0.59, so the state is lasting.

How to check it:

- draw the fleet (`plot_fleet`) and see two groups of arrows;
- count the groups (`groups` with the vision radius) and compute each group's polarization on its own;
- look at the polarization over time: a steady value below 1 means a lasting split, not slow ordering.

A good answer includes:

- the hypothesis of several groups heading different ways;
- the remark that groups which do not see each other cannot align;
- at least one way to check it.

### 4. Where the fleet's direction comes from

The rules are symmetric: no direction is preferred. Chance chooses the direction. At the start the robots head in random directions, but their mean is never exactly zero. Alignment amplifies whatever advantage exists in a neighbourhood and spreads it from neighbour to neighbour until it covers the whole group. With another seed another direction wins. Physicists call this spontaneous symmetry breaking.

A good answer includes:

- the symmetry of the rules;
- the role of the random start and of amplifying a local advantage;
- the remark that another seed gives another direction.

### 5. A fleet without separation

Without separation nothing pushes the robots apart, and cohesion keeps pulling each one towards the centre of the neighbours it sees. Alignment matches their velocities, so robots that once came close drive on together and keep closing in. In experiment 4 the closest pair of robots is less than a millimetre apart after 300 steps in every one of the 10 seeds, and the 40 robots stand in one to four places (to the millimetre). Real robots would collide. Separation is a safety rule: with it the closest pair keeps about 0.84–0.92 m apart.

A good answer includes:

- that cohesion and alignment bring robots together and nothing pushes them apart;
- the numbers of the experiment or a description of the figure;
- the consequence for a real fleet.

### 6. Boids and PSO

| | PSO (4.4) | Boids (4.6) |
|---|---|---|
| Goal | the minimum of a cost function | none; the model describes motion |
| What moves it | the particle's best position and the swarm's best | the positions and velocities of the neighbours in sight |
| What a particle or robot knows | the best position of the whole swarm (global information) | only the neighbours within its vision radius |
| Result | the best position found | the fleet's behaviour over time |

Both models have a position and a velocity, and the new velocity depends on the old one. The "swarm" of PSO is, however, a metaphor for an optimization method: particles do not collide or align their headings, they search the space of solutions. Boids model real collective motion in the space of the hall.

A good answer includes:

- the goal (optimisation or none);
- global information in PSO and local information in boids;
- what the result is.

## Measurements from the notebook

The reference version, 40 robots, 300 steps, 10 seeds, default parameters unless stated otherwise, on the same computer as the earlier lessons:

| Measurement | Result |
|---|---|
| Polarization at steps 0 / 50 / 100 / 200 / 300 (seed 0): without alignment / with alignment 0.1 | 0.2 / 0.13 / 0.07 / 0.16 / 0.1 and 0.2 / 0.73 / 0.96 / 0.98 / 0.97 |
| Alignment weight 0 / 0.02 / 0.05 / 0.1 / 0.3: polarization after 300 steps | 0.04–0.19 / 0.36–0.97 / 0.97–0.98 / 0.56–0.99 / 0.98–0.99 |
| Vision radius 0.5 / 1 / 2 / 3 / 5 m: median polarization | 0.26 / 0.87 / 0.97 / 0.98 / 0.98 |
| Vision radius 0.5 / 1 / 2 / 3 / 5 m: number of groups | 38–40 / 36–40 / 1–2 / 1–2 / 1 |
| No separation: polarization / closest pair | 0.62–1.00 / below 1 mm in every seed |
| No alignment: polarization / closest pair | 0.04–0.19 / 0.28–0.68 m |
| No cohesion: polarization / closest pair | 0.65–1.00 / 0.97–1.09 m |
| All rules: polarization / closest pair | 0.56–0.99 / 0.84–0.92 m |
| Loop / walls: mean polarization over steps 200–300 | 0.57–0.98 (median 0.98) / 0.55–0.89 (median 0.80) |
| Heading noise η = 0 / 0.5 / 1 / 2 / 3 rad (5 seeds) | 0.56–0.99 / 0.91–0.93 / 0.48–0.66 / 0.09–0.19 / 0.05–0.21 |
