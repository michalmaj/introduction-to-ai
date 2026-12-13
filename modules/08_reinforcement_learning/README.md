**English** | [Polski](README.pl.md)

# Module 8 — Reinforcement learning

In module 2 the robot planned a route, because it knew the map and where every move leads. In module 7 it learned from examples for which someone had recorded the right answer. This module asks what to do when there is neither a model of the world nor labels, and the robot can only act and see how it turns out. The robot chooses a charging station and learns whether it was free. It drives through a slippery hall and learns what the trip cost. From such rewards it learns what to do. The module shows what checking new possibilities costs, how the rewards of whole trips turn into a policy for every cell, and when learning from experience beats planning. At the end it asks what happens when the reward does not express what we really want.

## Module goals

After this module you will be able to:

- describe reinforcement learning: the agent, the environment, the state, the action, the reward and the policy;
- implement ε-greedy choice and UCB1, measure the regret of a strategy, and explain the exploration–exploitation dilemma;
- describe a Markov decision process and the Bellman equation, and explain the Markov property;
- implement Q-learning and compare it with A*: when knowing the model wins, and when the model's assumptions fail;
- judge the cost of exploration in a real warehouse, and explain who should decide about it.

After the optional lessons you will also be able to compute the best policy by value iteration when the model is known, design a reward for a goal described by properties, and apply potential-based reward shaping.

## Lessons

The list of the module's lessons, their prerequisites and how ready they are is in the [course map](../../COURSE_MAP.md).

Do the core lessons in order:

- **8.1** requires lessons 2.5 and 6.3. Your robot learns which of five charging stations is most often free, and the experiments show why the greedy strategy gets stuck and what exploration costs;
- **8.2** moves from one decision to a sequence of decisions: your Q-learning teaches the robot to reach the dock in a slippery hall with puddles, and the experiments compare it with A* and show what happens when a state lacks the Markov property.

Optional lessons, after lesson 8.2, in any order:

- **8.3** plans instead of learning: your value iteration computes the best policy of the slippery hall when the model of the slip is known, and reproduces the values of the 4 × 3 world from Russell and Norvig's textbook, and the experiments compare it with Q-learning and with a plan based on a wrong model;
- **8.4** asks whether the reward expresses what we want: your reward must lead the robot to the dock fastest and avoid puddles on every hall, including ones you do not see, and your potential-based shaping speeds up learning without changing the best policy.

## The world of the module

- **Charging stations** (lesson 8.1): five stations, each free with a different probability the robot does not know. The stations and their chances are in the course package (`introai.reinforcement.bandits`), and the lesson reveals them only in an experiment.
- **The slippery hall** (lesson 8.2): the map `data/puddles/strip.txt`, in which the character `W` marks a puddle. The robot sometimes slides sideways, and driving into a puddle costs 50 and ends the trip. The other characters are those of module 2.
- **The maps of module 2 and the parcel world of lesson 1.2** (experiments of lesson 8.2): the same maps of `data/maps/` on which A* planned routes, and the robot collecting parcels.
- **The 4 × 3 world** (lesson 8.3): the small world of Russell and Norvig's textbook, with two exits, +1 and −1, in the course package as `introai.reinforcement.gridworld`.
- **The hall with puddles at the wall** (lesson 8.4): the map `data/puddles/depot_puddles.txt`, which is the `depot` map of module 2 with two puddles at the left wall.

The lessons of module 8 introduce their world themselves, and refer to earlier modules only in comparisons.

## What this module does not cover

Reinforcement learning is a large field. This module shows its foundations on small, fully checkable examples: tables of values, not neural networks, and simulators, not real robots. Deep reinforcement learning (DQN, AlphaGo), policy gradient methods, learning with many agents and applications in robotics are discussed only in words. More can be found e.g. in R. S. Sutton, A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed., MIT Press, 2018, and in S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, chapters 17 and 22.

## Where this leads

- **[Module 9](../09_modern_ai/README.md), modern AI and responsibility.** The robot optimizes exactly the reward it is given. The questions of who sets the reward, who bears the cost of exploration, and who answers for behaviour nobody wanted come back there in full. Modern language models are tuned with rewards too.
