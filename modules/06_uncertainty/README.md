**English** | [Polski](README.pl.md)

# Module 6 — Uncertainty and probability

An agent that reasons only with logic (module 5) knows something for certain or does not know it at all. Real sensors make mistakes, though, and faults and puddles are hidden. This module gives the agent a measure of belief: probability. A fault sensor raises an alarm, and the agent computes how much its belief has changed. The service team diagnoses a robot from several symptoms at once, and a Bayesian network writes down how faults and symptoms depend on each other without a huge table. Finally the agent combines probabilities with costs and chooses the repair or the route that loses the least on average.

## Module goals

After this module you will be able to:

- apply Bayes' rule to update a belief after successive sensor readings, and explain why most alarms about a rare fault are false;
- write the dependencies between faults and symptoms as a Bayesian network and read independences off it;
- implement inference by enumeration and compare it with sampling;
- choose an action by the principle of maximum expected utility and derive a decision threshold from costs;
- point out the limits of a probabilistic model: where the numbers come from, independence assumptions, the cost of inference, and who bears the risk of a decision.

## Lessons

The module's lessons, their prerequisites and their status are listed in the [course map](../../COURSE_MAP.md).

Do the core lessons in order:

- **6.1** requires only lesson 0.1. Your Bayesian update shows what a sensor's alarm means when the fault is rare;
- **6.2** builds the robot diagnostics network with eight variables. Your enumeration makes diagnoses from symptoms and computes where water probably stands in the flooded hall;
- **6.3** turns a diagnosis into a decision: your expected utility chooses the robot's repair, and the robot in the hall takes a risk only when it pays off.

Optional lessons, after lesson 6.3, in any order:

- **6.4** tracks a robot on a loop corridor: your Bayes filter combines an unreliable motion with an unreliable station sensor, and shows when the position cannot be found;
- **6.5** asks whether a test pays off before a repair: your `best_test` chooses the test whose value exceeds its cost the most;
- **6.6** moves from a ready network to data: your naive Bayes classifier learns the diagnosis from 2000 robots and suggests a repair, and the experiments compare it with the true network.

Modules 5 and 6 can be taken in either order. The lessons of module 6 introduce the world of the tasks themselves, and refer to module 5 only in notes for those who have done it.

## Where it leads

- **[Module 7](../07_machine_learning/README.md), machine learning.** The tables of the diagnostics network had to be made up. Module 7 learns models from data and returns to the question of lesson 6.1: what accuracy means when a fault is rare.
- **[Module 8](../08_reinforcement_learning/README.md), reinforcement learning.** Lesson 6.3 chooses one action. But the robot in the hall decides move by move, and the value of a move depends on the moves that follow. Module 8 deals with such sequences of decisions.
- **[Module 9](../09_modern_ai/README.md), modern AI and responsibility.** A language model predicts the next word from conditional probabilities. The question of who sets the utilities and who bears the risk of a decision returns there in full.
