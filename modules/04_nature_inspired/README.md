**English** | [Polski](README.pl.md)

# Module 4 — Nature-inspired algorithms

In module 2 the robot collected parcels, and A\* found the shortest route exactly. With every extra parcel, however, it needed about twice as much work, and a real warehouse order has dozens of lines. This module changes the approach: instead of searching for a route step by step, we take whole routes at once and improve them, cross them or build many at a time. We lose the guarantee that the result is the best, but we get good routes in a fraction of a second. Some of the methods were borrowed from nature: the annealing of metal, evolution and ant colonies. The module also shows how to compare such methods fairly, because "inspired by nature" does not mean "better".

## Module goals

After this module you will be able to:

- describe a problem by a complete state, an objective function and a neighbourhood, not by a sequence of actions;
- implement hill climbing and simulated annealing and explain what local optima are;
- implement a genetic algorithm with a crossover that keeps tours valid, and explain the role of the population's diversity;
- implement ant colony optimization and explain the role of pheromone and its evaporation;
- compare random methods on the same problem, with the same budget and over many seeds, and explain why the result depends on how the budget is counted.

The optional lessons also show how to solve a continuous problem with a particle swarm, how to turn hard constraints into a penalty in the cost function, how order appears in a fleet of robots from local rules, and how to judge a "new" method critically.

## Lessons

The list of the module's lessons, their prerequisites and their status are in the [course map](../../COURSE_MAP.md).

All three core lessons solve the same problem: the order of visiting the cells of an order on a warehouse map with aisles. Take them in order:

- **4.1** needs only lesson 2.5. Your hill climbing and your annealing improve a tour with 2-opt moves;
- **4.2** breeds a population of tours with a genetic algorithm;
- **4.3** builds tours with colonies of ants and ends with a comparison of all four methods.

Optional lessons, after lesson 4.3:

- **4.4** takes the search into a continuous space: your particle swarm places charging stations on an open hall;
- **4.5** returns to the delivery schedule of lessons 3.4–3.5 (it also needs lesson 3.5): a ready genetic algorithm with your functions and a penalty for broken rules builds a day on which trucks arrive at different times, so that they wait as little as possible;
- **4.6** optimises nothing: forty robots on the same hall follow three local rules (separation, alignment and cohesion), and you measure how order appears in the fleet;
- **4.7** (it needs lesson 4.4) takes apart a "new" algorithm, works out the no free lunch theorem and shows how to evaluate methods fairly. It has only Part A, and the notebook compares the made-up algorithm with your swarm from lesson 4.4.

## Where it leads

- **The optional lesson [4.7](07_metaphor_zoo/README.md), a critical look at the metaphor zoo.** It returns to comparing methods fairly: the no free lunch theorem says that, averaged over all problems, no method is better than another.
- **[Module 7](../07_machine_learning/README.md), machine learning.** The optional lesson [7.7](../07_machine_learning/07_neuroevolution/README.md) chooses the weights of a neural network with a genetic algorithm instead of gradient descent.
- **[Module 8](../08_reinforcement_learning/README.md), reinforcement learning.** The trade-off between exploration and exploitation, which in this module the temperature, mutation and pheromone evaporation control, returns there as the central problem of a learning agent.
