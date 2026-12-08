**English** | [Polski](README.pl.md)

# Module 5 — Knowledge, logic and inference

In modules 2–4 the agent searched: for a path, a move in a game, a plan or a good tour. It always knew its world, though: the map, the rules of the game, the list of deliveries. This module is about an agent that knows only part of its world and has to draw conclusions from it. Knowledge is written as sentences of logic or as "if … then …" rules, and a program works out what follows from it. A robot in a hall after a leak works out which cell it can safely drive onto. An expert system asks an operator about symptoms and gives a diagnosis with an explanation. The module also shows where this approach ends.

## Module goals

After this module you will be able to:

- write an agent's knowledge as sentences of propositional logic and check what follows from it by model checking;
- tell a sentence that follows from the knowledge from one that is merely possible, and explain why "I don't know" can be a correct answer;
- implement forward and backward chaining for Horn rules and compare their cost;
- build a small expert system that asks only about the observations it needs and answers "why?" and "how?";
- point out the limits of the symbolic approach: the cost of inference, brittleness and the lack of uncertainty.

After the optional lessons you will also prove a conclusion by resolution, compare it with DPLL and WalkSAT, and write knowledge about the warehouse in first-order logic, with unification instead of thousands of rules.

## Lessons

The list of the module's lessons, their prerequisites and their status are in the [course map](../../COURSE_MAP.md).

Take the core lessons in order:

- **5.1** needs only lesson 1.3. Your model checking guides a robot through a hall with hidden puddles;
- **5.2** writes a technician's knowledge as rules; your forward chaining gives diagnoses and moves the hall robot in a fraction of a millisecond;
- **5.3** reverses the direction: your backward chaining asks only about the symptoms it needs, and the program `consult.py` lets you talk to it.

Optional lessons, after lesson 5.3, in any order:

- **5.4** proves conclusions with one rule, resolution: your resolution guides the robot through the hall, and DPLL and WalkSAT show faster ways to check satisfiability;
- **5.5** moves to first-order logic: your unification drives forward chaining on facts and rules about the warehouse.

## Where it leads

- **[Module 6](../06_uncertainty/README.md), uncertainty and probability.** The robot of lesson 5.1 gets stuck because logic cannot say which cell is "probably" dry, and the system of lesson 5.3 is just as certain of a diagnosis after a wrong sensor reading. Probability answers both problems.
- **[Module 7](../07_machine_learning/README.md), machine learning.** The diagnostic rules had to be invented and written by hand. Module 7 returns to the same robot faults and shows a model learned from data.
