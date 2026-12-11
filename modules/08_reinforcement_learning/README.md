**English** | [Polski](README.pl.md)

# Module 8 — Reinforcement learning

In module 2 the robot planned a route, because it knew the map and where every move leads. In module 7 it learned from examples for which someone had recorded the right answer. This module asks what to do when there is neither a model of the world nor labels, and the robot can only act and see how it turns out. The robot chooses a charging station and learns whether it was free. It drives through a slippery hall and learns what the trip cost. From such rewards it learns what to do. The module shows what checking new possibilities costs, how the rewards of whole trips turn into a policy for every cell, and when learning from experience beats planning.

## Module goals

After this module you will be able to:

- describe reinforcement learning: the agent, the environment, the state, the action, the reward and the policy;
- implement ε-greedy choice and UCB1, measure the regret of a strategy, and explain the exploration–exploitation dilemma;
- describe a Markov decision process and the Bellman equation, and explain the Markov property;
- implement Q-learning and compare it with A*: when knowing the model wins, and when the model's assumptions fail;
- judge the cost of exploration in a real warehouse, and explain who should decide about it.

## Lessons

The list of the module's lessons, their prerequisites and how ready they are is in the [course map](../../COURSE_MAP.md).

Do the core lessons in order:

- **8.1** requires lessons 2.5 and 6.3. Your robot learns which of five charging stations is most often free, and the experiments show why the greedy strategy gets stuck and what exploration costs;
- **8.2** moves from one decision to a sequence of decisions: your Q-learning teaches the robot to reach the dock in a slippery hall with puddles, and the experiments compare it with A* and show what happens when a state lacks the Markov property.

Optional lessons, after lesson 8.2, in preparation:

- **8.3** computes the best policy by value iteration when the model of the slip is known;
- **8.4** shows how a badly chosen reward leads the robot to behaviour nobody wanted, and how to design one.

## The world of the module

- **Charging stations** (lesson 8.1): five stations, each free with a different probability the robot does not know. The stations and their chances are in the course package (`introai.reinforcement.bandits`), and the lesson reveals them only in an experiment.
- **The slippery hall** (lesson 8.2): the map `data/puddles/strip.txt`, in which the character `W` marks a puddle. The robot sometimes slides sideways, and driving into a puddle costs 50 and ends the trip. The other characters are those of module 2.
- **The maps of module 2 and the parcel world of lesson 1.2** (experiments of lesson 8.2): the same maps of `data/maps/` on which A* planned routes, and the robot collecting parcels.

The lessons of module 8 introduce their world themselves, and refer to earlier modules only in comparisons.

## What this module does not cover

Reinforcement learning is a large field. This module shows its foundations on small, fully checkable examples: tables of values, not neural networks, and simulators, not real robots. Deep reinforcement learning (DQN, AlphaGo), policy gradient methods, learning with many agents and applications in robotics are discussed only in words. More can be found e.g. in R. S. Sutton, A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed., MIT Press, 2018, and in S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, chapters 17 and 22.

## Where this leads

- **Module 9, modern AI and responsibility.** The robot optimizes exactly the reward it is given. The questions of who sets the reward, who bears the cost of exploration, and who answers for behaviour nobody wanted come back there in full. Modern language models are tuned with rewards too.
