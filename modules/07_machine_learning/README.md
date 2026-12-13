**English** | [Polski](README.pl.md)

# Module 7 — Machine learning and neural network basics

In modules 5 and 6, someone wrote the knowledge about robots by hand: the diagnostic rules and the tables of the Bayesian network. This module asks what to do when nobody can write such knowledge down, but there are data. The warehouse service has a log: for each robot it measured the battery voltage, the charging time, the speed and the motor temperature, and then recorded which repair turned out to be right. From such a log a classifier learns to recommend a repair for new robots. The module also shows how to check whether a model has really learned or only memorized, and compares a learned model with the technician's rules.

## Module goals

After this module you will be able to:

- describe supervised, unsupervised and reinforcement learning, and name examples, features and labels;
- implement a *k*-nearest-neighbours classifier and explain why features have to be standardized;
- evaluate a model on data it has not seen, recognize overfitting and choose a parameter by cross-validation;
- implement a perceptron and the forward pass of a network, and explain why XOR needs a hidden layer;
- compare a model learned from data with rules written by hand: accuracy, rare cases, explanation, maintenance and responsibility.

After the optional lessons you will also group data without labels, build a decision tree, fit a regression model by gradient descent and choose the weights of a network with a genetic algorithm.

## Lessons

The list of the module's lessons, their prerequisites and how ready they are is in the [course map](../../COURSE_MAP.md).

Do the core lessons in order:

- **7.1** requires lesson 5.3. Your kNN recommends a repair from four measurements and shows that units can change the answer;
- **7.2** asks how to evaluate a model fairly: your cross-validation chooses *k* without looking at the test set, and the experiments compare kNN with the technician's rules, written as in lesson 5.2;
- **7.3** builds a model from a few weights: your perceptron learns logic gates and recognizes an overloaded motor, and your forward pass runs a network that solves XOR.

Optional lessons, after lesson 7.3, in any order:

- **7.4** learns without labels: your k-means groups 600 picks of goods in the hall and chooses where to put the packing stations, and the experiments show local minima, the elbow and the difference between a straight line and the walk between shelves;
- **7.5** goes back to the service log: your decision tree learns rules like the ones the technician wrote, and the experiments write them in the technician's format and compare them with kNN;
- **7.6** predicts a number instead of a label: your linear model estimates the energy of a delivery route from the formula and by gradient descent, and the experiments show the learning rate, standardization and residuals that point at a missing feature;
- **7.7** also requires lesson 4.2: your genetic algorithm chooses the weights of a network without a gradient, first for XOR, then for a repair classifier trained directly on the minutes lost.

## The service log

The data are in `data/robots/`: `measurements_train.csv` (2000 robots for learning), `measurements_test.csv` (1000 others for checking) and `technician.txt` (the technician's rules). The robots were drawn once from the diagnostics network of lesson 6.2, with the same faults and repairs as in lesson 6.6, and the measurements depend on the faults with random noise. This makes results checkable, but a real log would be messier: with measurement errors, gaps and mistakes in the labels. The lessons of module 7 introduce the robots and their faults themselves, so module 6 is not required.

Lesson 7.4 uses another log: `data/picks/picks.csv` holds 600 picks of goods on the hall map `picking` from module 4. The picks were also drawn once, with a few places where goods are picked more often. Lesson 7.6 uses delivery routes: `data/routes/routes_train.csv` (300 routes for learning) and `routes_test.csv` (200 others), with the length, the load and the energy used, drawn from a formula with measurement noise. Lesson 7.7 returns to the service log.

## What this module does not cover

Machine learning is a large field. This module shows its place in AI: learning as a way to get knowledge that cannot be written in by hand, or is not worth it. We write every method from scratch in plain Python, without machine learning libraries. Deep networks, the derivation of backpropagation, work with large real data and choosing methods for specific applications are topics of separate courses and textbooks, e.g. I. Goodfellow, Y. Bengio, A. Courville, *Deep Learning*, MIT Press, 2016, and T. Hastie, R. Tibshirani, J. Friedman, *The Elements of Statistical Learning*, 2nd ed., Springer, 2009.

## Where this leads

- **[Module 8](../08_reinforcement_learning/README.md), reinforcement learning.** In this module every example has a label. A robot learning to drive around the warehouse gets only rewards and penalties for its moves. Module 8 shows how to learn from such signals, and compares it with the planning of module 2.
- **[Module 9](../09_modern_ai/README.md), modern AI and responsibility.** Large language models are models learned from enormous data. The questions of lesson 7.2 (what the model saw while learning, how to evaluate it, who is responsible for its mistakes) come back there in full.
