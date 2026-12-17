**English** | [Polski](README.pl.md)

# Lesson 4.6 — Boids and emergence

**Optional** · Prerequisites: 4.3 Ant colony optimization (ACO) (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- describe Reynolds' three rules: separation, alignment and cohesion;
- compute by hand how one robot turns under the influence of the robots it sees;
- implement a fleet step in which all robots decide at the same time;
- measure the order of a fleet with polarization;
- explain with examples what emergence is and what decides whether order appears.

## The problem

Forty transport robots drive on the open hall of the warehouse, the same as in the optional lesson 4.4. There is no dispatcher telling each of them where to go. Each robot only has sensors that see other robots within a few metres. We still want the fleet to drive in order: without collisions, in one direction and in one group.

This lesson differs from the earlier lessons of the module. Lessons 4.1–4.5 looked for the best solution and compared costs. Here nothing is optimised. The question is: how can simple rules, which every robot applies on its own, produce a behaviour of the whole fleet that no rule describes directly?

## Intuition

A school of fish or a flock of starlings moves like a single organism, although no fish sees the whole school and nobody leads it. In 1987 Craig Reynolds showed that three rules, applied by every individual to its nearest neighbours, are enough for such motion:

- **separation:** do not get too close;
- **alignment:** move roughly like your neighbours;
- **cohesion:** stay close to your neighbours.

He called the simulated birds *boids* (from *bird-oid*). The ordered motion of the whole flock is not written in any rule. It comes out of the rules when many individuals apply them at once. Such a phenomenon is called **emergence**.

## Formal model and pseudocode

### A hall closed into a loop

The hall is 20 × 12 m. So that walls do not disturb the rules we study, we close it into a loop: a robot that leaves through the right wall comes in through the left one, and one that leaves through the top comes in through the bottom. Mathematically this is a torus. Most swarm simulations do this, including Vicsek's model of 1995. In experiment 5 you will see what changes when the walls are real.

On the loop the distance between robots is measured the short way, possibly through a wall. A robot at (19.5, 3) and a robot at (0.5, 3) are 1 m apart, not 19 m: the offset from the first to the second is (1, 0). All the geometry goes through a `Hall` object:

- `hall.offset(p, q)` is the shortest displacement from point *p* to point *q*;
- `hall.distance(p, q)` is its length;
- `hall.move(position, velocity)` moves a robot by its velocity and wraps it to the other side when it crosses a wall.

### Whom a robot sees

A robot is a pair of vectors: a position *p* and a velocity *v* (in metres per step). A robot sees the other robots that are **closer** than the vision radius *R*; a robot exactly at distance *R* is already out of sight. A robot does not see itself. Below, *N* is the set of robots that robot *M* sees, and *d*<sub>*j*</sub> is the offset from *M* to robot *j*.

### Three rules

Each rule gives a steering vector:

- **separation:** *S* = Σ −*d*<sub>*j*</sub> / |*d*<sub>*j*</sub>|<sup>2</sup> over the robots in *N* closer than the personal space *r*. The vector −*d*<sub>*j*</sub> points away from the neighbour, and dividing by |*d*<sub>*j*</sub>|<sup>2</sup> makes its length 1/|*d*<sub>*j*</sub>|: the closer the neighbour, the harder it pushes. A robot on the very same spot (|*d*<sub>*j*</sub>| = 0) gives no direction and is skipped;
- **alignment:** *A* = the mean velocity of the robots in *N* minus *M*'s velocity. It is not the mean velocity itself but a correction that brings *M*'s velocity closer to it;
- **cohesion:** *C* = the mean offset *d*<sub>*j*</sub> over the robots in *N*. It points from *M* to the centre of the robots it sees, measured on the loop.

When *M* sees nobody, all three rules give (0, 0).

### The new velocity

The new velocity is the old one plus the rules with weights *w*<sub>*S*</sub>, *w*<sub>*A*</sub>, *w*<sub>*C*</sub>:

*v* ← *v* + *w*<sub>*S*</sub> · *S* + *w*<sub>*A*</sub> · *A* + *w*<sub>*C*</sub> · *C*.

Robots have limited speed. If the new vector is longer than *v*<sub>max</sub>, we shorten it to *v*<sub>max</sub>. If it is shorter than *v*<sub>min</sub>, we lengthen it to *v*<sub>min</sub>: a robot never stops. The direction stays the same. When the rules cancel the velocity exactly to (0, 0), the vector has no direction, so the robot keeps its old velocity.

Default parameters (`Rules()`): *R* = 3 m, *r* = 1 m, *w*<sub>*S*</sub> = 0.05, *w*<sub>*A*</sub> = 0.1, *w*<sub>*C*</sub> = 0.01, speed from 0.1 to 0.4 m per step.

### A step of the fleet

All robots decide **at the same time**. First each one computes its new velocity from the same picture of the fleet before the step. Only then do they all move. If robots moved one after another, robot 7 would already see the new positions of robots 0–6 and the old ones of robots 8–39, and the result would depend on how we numbered the robots.

### Polarization

We measure the order of the fleet with **polarization**:

φ = |Σ<sub>*i*</sub> *v*<sub>*i*</sub> / |*v*<sub>*i*</sub>|| / *n*.

Each velocity is divided by its length, so only the direction counts, not the speed. We add these headings and divide the length of the sum by the number of robots *n*. When all robots head the same way, φ = 1. When half head east and half west, φ = 0. If the headings of 40 robots were completely random and independent, φ would be about 0.14 on average.

### Pseudocode

```text
function NEIGHBOURS(hall, fleet, i, R) returns a list of indices
    return [j for each robot j in fleet if j ≠ i and hall.distance(p_i, p_j) < R]

function NEW-VELOCITY(hall, fleet, i, rules) returns a vector
    M ← fleet[i];  N ← the robots with indices NEIGHBOURS(hall, fleet, i, rules.radius)
    S ← (0, 0)
    for each robot j in N do
        d ← hall.offset(M.position, j.position)
        if 0 < |d| < rules.personal_space then S ← S − d / |d|²
    A ← mean velocity of N − M.velocity              ▷ (0, 0) if N is empty
    C ← mean of hall.offset(M.position, j.position)  ▷ (0, 0) if N is empty
    v ← M.velocity + rules.separation·S + rules.alignment·A + rules.cohesion·C
    if v = (0, 0) then return M.velocity
    if |v| > rules.max_speed then v ← v · rules.max_speed / |v|
    if |v| < rules.min_speed then v ← v · rules.min_speed / |v|
    return v

function STEP(hall, fleet, rules) returns a new fleet
    velocities ← [NEW-VELOCITY(hall, fleet, i, rules) for each i]   ▷ all from the old fleet
    return [hall.move(p_i, velocities[i]) for each i]

function POLARIZATION(fleet) returns a number
    return |Σ v_i / |v_i|| / n
```

### Emergence and swarm robotics

In this model no robot knows the fleet's direction, its centre or the number of robots. Each one sees a few neighbours and applies the same three rules. Still, after a few dozen steps the whole fleet heads one way. Nobody chose the direction: it comes from the random arrangement at the start, and with another seed it is different.

Vicsek and colleagues (1995) studied an even simpler model with a single rule: every particle moves at a constant speed in the mean direction of its neighbours, plus random noise. They showed that with little noise ordered motion appears, and above a certain level of noise it disappears. You will check this yourself in experiment 6.

**Swarm robotics** uses the same idea: many simple robots, each with information only about its neighbours, and no central control. Rubenstein, Cornejo and Nagpal (2014) built a swarm of a thousand small Kilobot robots that arranged themselves into given shapes, communicating only with their nearest neighbours. The usual advantages named for such systems are that the failure of one robot does not stop the rest and that a swarm is easy to enlarge. The review by Brambilla and co-authors (2013) shows, however, that swarm engineering still lacks systematic methods for design and verification: from local rules it is hard to predict and guarantee the behaviour of the whole. That a fleet with our rules usually drives in order does not prove that it always will.

### Limitations

- **A simplified world.** The hall is a loop, with no walls, shelves or obstacles, and the sensors see the neighbours' positions and velocities exactly.
- **No goal.** The fleet drives in order but does not know where to. Real robots also need a rule that leads them to a goal.
- **No guarantee.** In one of the ten seeds of the experiments the fleet with default parameters ends with a polarization of 0.56: order did not appear in the whole fleet. The rules do not promise that it will.
- **Cost.** In every step each robot checks its distance to all the others, so a step costs *n*<sup>2</sup> distance measurements. Large swarms need the hall divided into cells.

## Trace it by hand

### Worked example

Robot M and four other robots, with the default parameters:

<!-- generated:boids-table example=boids_worked lang=en -->
A 20 × 12 m hall closed into a loop. A robot sees 3 m far, the personal space is 1 m. Weights: separation 0.05, alignment 0.1, cohesion 0.01. Speed from 0.1 to 0.4 m per step.

| Robot | Position | Velocity | Offset from M | Distance | Seen by M? | Inside the personal space? |
|---|---|---|---|---|---|---|
| M | (5, 5) | (0.3, 0) | | | | |
| A | (5.3, 5.4) | (0.2, 0.2) | (0.3, 0.4) | 0.5 | yes | yes |
| B | (7, 5.5) | (0.1, 0.2) | (2, 0.5) | 2.062 | yes | no |
| C | (5.7, 2.9) | (0.3, −0.4) | (0.7, −2.1) | 2.214 | yes | no |
| D | (9, 9) | (0, 0.3) | (4, 4) | 5.657 | no | no |

- Separation: A: −(0.3, 0.4) / 0.25 = (−1.2, −1.6). Total (−1.2, −1.6).
- Alignment: the mean velocity of the robots M sees (0.2, 0) minus M's velocity (0.3, 0) = (−0.1, 0).
- Cohesion: the mean offset to the robots M sees = (1, −0.4).
- After steering: (0.3, 0) + 0.05 · separation + 0.1 · alignment + 0.01 · cohesion = (0.24, −0.084), speed 0.254.
- The speed is within the limits, so M's new velocity is (0.24, −0.084).
<!-- /generated -->

Robot A is so close to M that it is inside M's personal space, and it gives the largest contribution: separation pushes M left and down. Alignment slows M slightly, because the robots it sees move more slowly on average. Cohesion pulls it right and down, towards the centre of the group. The weights are small, so the velocity changes only a little in one step.

### Your turn

Robot M stands at the right wall of the hall. Look closely at robot P, which stands at the left one.

<!-- generated:boids-table example=boids_exercise lang=en show=inputs -->
A 20 × 12 m hall closed into a loop. A robot sees 3 m far, the personal space is 1 m. Weights: separation 0.1, alignment 0.5, cohesion 0.2. Speed from 0.1 to 0.3 m per step.

| Robot | Position | Velocity |
|---|---|---|
| M | (19, 6) | (0.2, 0.1) |
| P | (1, 6) | (0.4, 0) |
| Q | (19, 6.5) | (0.1, 0.2) |
| R | (17, 4) | (0.4, −0.2) |
| T | (15, 6) | (−0.3, 0) |
<!-- /generated -->

Write in `task.py`:

- `NEIGHBOURS`: the numbers of the robots M sees (M is number 0, P number 1 and so on);
- `SEPARATION`, `ALIGNMENT`, `COHESION`: the three rules for M;
- `NEW_VELOCITY`: M's new velocity, after the speed limit.

The second fleet is four robots with the velocities below. Compute its polarization and write it in `POLARIZATION`.

<!-- generated:boids-table example=polarization_exercise lang=en show=inputs -->
| Robot | Velocity |
|---|---|
| 1 | (0.3, 0) |
| 2 | (0, 0.2) |
| 3 | (0.1, 0) |
| 4 | (0, −0.4) |
<!-- /generated -->

## Properties

| | Boids |
|---|---|
| Information | each robot sees only the robots within its vision radius |
| Central control | none |
| Randomness | only in the starting positions and headings; a step is deterministic |
| Cost of a step | *n*<sup>2</sup> distance measurements for *n* robots |
| Goal | none: the model describes behaviour and optimises nothing |
| Polarization | from 0 to 1; 1 when all robots head the same way |

In the reference version, 300 steps of a fleet of 40 robots take about 0.15 s.

## Common mistakes

1. **A robot among its own neighbours.** `neighbours` does not skip robot *i*: its distance to itself is 0, which is within the radius. The robot then counts its own velocity in the mean and itself in the centre of the group, so the rules get weaker.
2. **Distances straight across the hall.** The distance is computed from the difference of positions, without `hall.distance`. In the middle of the hall the result is right, but a robot at a wall does not see a neighbour standing just behind it on the other side of the loop.
3. **Separation that pulls.** A neighbour's contribution has the sign +*d* / |*d*|<sup>2</sup> instead of −*d* / |*d*|<sup>2</sup>. Instead of moving apart, the robots close in.
4. **Every robot pushes equally hard.** A neighbour's contribution is −*d* instead of −*d* / |*d*|<sup>2</sup>. A close neighbour then pushes less than a farther one, the opposite of what it should do.
5. **Alignment as the mean velocity itself.** `alignment` returns the neighbours' mean velocity without subtracting the robot's own. The rule then adds the neighbours' whole velocity to the robot's, instead of bringing the robot's velocity closer to it.
6. **The centre of raw positions.** Cohesion averages the neighbours' positions and subtracts the robot's position, without `hall.offset`. When the group stands on both sides of a wall, the centre falls at the other end of the hall and the robot drives the wrong way.
7. **Dividing by zero robots.** The mean is computed also when the robot sees nobody, and `alignment` divides by 0. A robot that sees nobody should get (0, 0).
8. **No speed limit.** The new velocity is neither shortened nor lengthened. Cohesion and separation can then speed a robot up without end or almost stop it.
9. **A velocity of length zero.** When the rules cancel the velocity exactly, lengthening it to *v*<sub>min</sub> divides by 0. The zero vector has no direction, so the robot keeps its old velocity.
10. **Robots that decide one after another.** The step moves a robot right after computing its velocity, and the next robots already see the new position. The result then depends on the numbering of the robots.
11. **Moving before turning.** The robot moves with its old velocity and gets the new one only after the move. The fleet then reacts one step late.
12. **Speed mixed into order.** Polarization adds the velocities themselves and divides by the total speed. Faster robots then count more, and two robots heading opposite ways at different speeds do not give 0.

The lesson's tests catch each of these mistakes.

## Task

### Part A: one robot and one fleet by hand

Fill in `NEIGHBOURS`, `SEPARATION`, `ALIGNMENT`, `COHESION`, `NEW_VELOCITY` and `POLARIZATION` in `task.py`, following "Your turn". The test accepts numbers within 0.005.

### Part B: implementation

Implement seven functions in `task.py`, following the pseudocode:

- `neighbours(hall, fleet, i, radius)`: the numbers of the robots robot *i* sees, in increasing order;
- `separation(hall, me, others, personal_space)`, `alignment(me, others)`, `cohesion(hall, me, others)`: the three rules as pairs (*x*, *y*);
- `new_velocity(hall, fleet, i, rules)`: robot *i*'s new velocity, with the speed limit;
- `step(hall, fleet, rules)`: a new list of robots after one step; the list you are given does not change;
- `polarization(fleet)`: the fleet's polarization.

Measure offsets and distances only with `hall.offset` and `hall.distance`, and move robots only with `hall.move`, which returns a new robot. The parameters are in `rules`: `rules.radius`, `rules.personal_space`, `rules.separation`, `rules.alignment`, `rules.cohesion`, `rules.min_speed` and `rules.max_speed`.

The tests check the rules exactly, on small fleets, also through the wall of the loop. They compare the fleet step with the course's version on robots that see each other. Finally they run the whole fleet of 40 robots for 300 steps, in 10 seeds:

- with alignment 0.3 the polarization reaches at least 0.9 in at least 8 seeds;
- without alignment it stays at most 0.5 in at least 8 seeds.

`task.py` does not import `introai.swarm.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/04_nature_inspired/06_boids
```

Start with `neighbours` and the three rules, then `new_velocity`, `step` and `polarization`.

### Acceptance criteria

- All the lesson's tests pass.
- You can answer the review questions before you look at the answers.

## What the tests do not check

- **Whether the rules give nice motion.** The tests check the formulas of the lesson and that alignment orders the fleet. They do not judge whether the fleet in the picture looks like a flock.
- **A hall with walls.** The rules are tested on the loop, and `hall.move` with walls comes from the course.
- **The speed of your code.** Slow code passes if it fits within the step limit.
- **Understanding.** Passing tests do not prove that you can explain where the fleet's direction comes from.
- **Ways around the import ban.** The test detects a plain import of `introai.swarm.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. How does the fleet's polarization change with and without alignment?
2. How large must the alignment weight be for the fleet to order itself?
3. How does the vision radius affect order and the number of groups?
4. What happens when you remove one of the three rules?
5. What do real walls change, instead of the loop?
6. Your turn: at what noise does the order disappear?

## Review questions

1. A robot does not see itself. What would happen to alignment and cohesion if it did?
2. Why does separation divide by |*d*|<sup>2</sup>? How would the fleet behave if every neighbour inside the personal space pushed equally hard?
3. In one seed the fleet with default parameters ends with a polarization of 0.56. What could have happened on the hall, and how would you check it?
4. No robot knows where the fleet is going. Where does its direction come from, then?
5. Why do robots without separation close in until several of them stand almost on the same spot? What would that mean for a real fleet?
6. If you know the PSO of lesson 4.4: boids and PSO are both "swarms". How do they differ: what is the goal, what moves a particle or a robot, and what does each of them know about the rest of the swarm?

## If you get stuck

<details>
<summary>Hint 1: the loop</summary>

Do not subtract positions yourself. `hall.offset(me.position, other.position)` gives the offset the short way, also through a wall. The mean of such offsets is cohesion; the mean difference of positions on the loop does not work.

</details>

<details>
<summary>Hint 2: the fleet step</summary>

Make two passes. In the first, compute the list of all robots' new velocities, reading only from `fleet`. In the second, build a new list: `hall.move(robot.position, velocity)` for each pair. Do not change `fleet` along the way.

</details>

<details>
<summary>Hint 3: the speed limit</summary>

Compute the vector's length with `math.hypot(vx, vy)`. If it is 0, return the old velocity. If it exceeds `rules.max_speed`, multiply both coordinates by `rules.max_speed / length`; if it is below `rules.min_speed`, by `rules.min_speed / length`.

</details>

## Key takeaways

- Simple rules applied locally by many robots can give ordered motion of the whole fleet. This is emergence: the order is in none of the rules on its own.
- Each rule has its job: separation prevents collisions, alignment orders the headings, cohesion keeps the group together. Without alignment there is no order, and without separation the robots close in to tight heaps.
- Polarization measures order with one number from 0 to 1.
- Whether order appears depends on the vision radius, the weights and the noise, and the rules do not guarantee it.
- Boids optimise no function. They are a model of behaviour, not a method for finding solutions.

## What next

- After your own attempt, compare with the solution and answers in [solutions/04_nature_inspired/06_boids/](../../../solutions/04_nature_inspired/06_boids/).
- Lesson 4.7 takes a critical look at "nature-inspired" methods and shows how to evaluate a new algorithm fairly.

## References

- C. W. Reynolds, *Flocks, herds, and schools: a distributed behavioral model*, Computer Graphics 21(4), 1987, pp. 25–34 (SIGGRAPH '87).
- T. Vicsek, A. Czirók, E. Ben-Jacob, I. Cohen, O. Shochet, *Novel type of phase transition in a system of self-driven particles*, Physical Review Letters 75(6), 1995, pp. 1226–1229.
- M. Brambilla, E. Ferrante, M. Birattari, M. Dorigo, *Swarm robotics: a review from the swarm engineering perspective*, Swarm Intelligence 7, 2013, pp. 1–41.
- M. Rubenstein, A. Cornejo, R. Nagpal, *Programmable self-assembly in a thousand-robot swarm*, Science 345(6198), 2014, pp. 795–799.
