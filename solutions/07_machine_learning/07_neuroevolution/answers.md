**English** | [Polski](answers.pl.md)

# Lesson 7.7 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/07_machine_learning/07_neuroevolution/README.md).

## Part A

```python
OUTPUTS = (0, 0, 1, 1)
WRONG = 2
GENES_4_3_5 = 35
MINUTES_LOST = 118.0
```

<!-- generated:genome-table example=genome_exercise lang=en -->
The network (2, 2, 1) has 9 genes:

| Gene | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Value | 2 | 1 | −1 | 1 | 1 | −2 | 1 | −1 | 0 |

After decoding, each neuron takes its weights and then its bias:

| Neuron | Genes | Weights | Bias |
|---|---|---|---|
| hidden 1 | 1–3 | (2, 1) | −1 |
| hidden 2 | 4–6 | (1, 1) | −2 |
| output | 7–9 | (1, −1) | 0 |

The network on the XOR inputs, with the step function (1 when *z* > 0, else 0):

| *x*₁ | *x*₂ | *z* of hidden 1 | *h*₁ | *z* of hidden 2 | *h*₂ | *z* of the output | Output | XOR | Right? |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | −1 | 0 | −2 | 0 | 0 | 0 | 0 | yes |
| 0 | 1 | 0 | 0 | −1 | 0 | 0 | 0 | 1 | no |
| 1 | 0 | 1 | 1 | −1 | 0 | 1 | 1 | 1 | yes |
| 1 | 1 | 2 | 1 | 0 | 0 | 1 | 1 | 0 | no |

Wrong outputs: 2 of 4.
<!-- /generated -->

Hidden neuron 1 computes step(2*x*<sub>1</sub> + *x*<sub>2</sub> − 1), hidden neuron 2 step(*x*<sub>1</sub> + *x*<sub>2</sub> − 2), and the output step(*h*<sub>1</sub> − *h*<sub>2</sub>). The trap is the sums equal to zero. The step function gives 1 only for *z* > 0, so for (0, 1) hidden neuron 1 gives 0, and for (1, 1) hidden neuron 2 gives 0 as well. The network is wrong on (0, 1) and on (1, 1).

The network (4, 3, 5) has three hidden neurons with 4 weights and a bias each, that is 3 · 5 = 15 genes, and five output neurons with 3 weights and a bias each, that is 5 · 4 = 20 genes. 35 in all.

<!-- generated:minutes-table example=minutes_exercise lang=en -->
| Robot | Repair | Right repair (label) | Repair cost | Fault left? | Minutes lost |
|---|---|---|---|---|---|
| 1 | `reduce_load` | `wait` | 5 | no | 5 |
| 2 | `wait` | `replace_battery` | 0 | yes, + 200 | 200 |
| 3 | `full_service` | `reduce_load` | 150 | no | 150 |
| 4 | `replace_battery` | `full_service` | 30 | yes, + 200 | 230 |
| 5 | `reduce_load` | `reduce_load` | 5 | no | 5 |

On average (5 + 200 + 150 + 230 + 5) / 5 = 118 min per robot.
<!-- /generated -->

An unneeded load reduction for a healthy robot costs only 5 minutes. A full service for an overloaded robot is 150 minutes, though 5 would have done. The robots that keep a fault cost the most: the missed battery (200) and a battery replacement alone for a robot with two faults (30 + 200).

## Part B

The reference solution follows the lesson's pseudocode. `decode` checks the genome's length first, then walks an index through the genes. `minutes_lost` uses a helper `fixed` that says whether a repair removes the robot's faults. `mutate` builds a new list. `evolve` keeps a list of losses parallel to the population, copies the elite with `list(...)`, and the tournament picks the smallest loss with a helper `smallest`, the first contestant on a tie.

Alternatives:

- [decode_with_an_iterator.py](alternatives/decode_with_an_iterator.py) reads the genes with an iterator (`next`), so it never counts positions;
- [evolve_with_min_key.py](alternatives/evolve_with_min_key.py) finds the elite and the tournament winners with `min` and a key, which returns the first element on a tie, as the rule says.

## Review questions

### 1. Why the minutes lost have no gradient

The classifier's scores depend linearly on the weights, but the repair is chosen by the largest score. A small change of one weight changes the scores a little, and which one is largest usually stays the same. No robot gets another repair, and the minutes lost do not change: the derivative is zero. When the change happens to make another repair win for some robot, the loss jumps by tens or hundreds of minutes divided by the number of robots. The function is a staircase: flat almost everywhere, with steps. The gradient says nothing about which way to go. Softmax regression avoids the problem because it learns on the smooth cross-entropy, but that is another goal: hitting the labels, not saving minutes.

A good answer includes:

- that choosing the largest score makes small weight changes usually leave every decision as it is (derivative zero) and sometimes change one abruptly;
- that the smooth softmax loss is another goal than the minutes lost.

### 2. Evolution that got stuck

The network of seed 4 gives on the inputs (0, 0), (0, 1), (1, 0), (1, 1) the outputs 0, 0.5, 1, 0.5. For (0, 1) and (1, 1) both hidden neurons give 0, so the output neuron gets the same input for both and must give the same output. The targets differ (1 and 0), so the best it can do is 0.5, and each of these inputs costs 0.25. A small change of the weights does not bring the hidden neurons off zero, so the loss does not improve: it is a plateau, a local minimum in the sense of lesson 4.1. What helps is what helped there: several independent runs and taking the best, a larger mutation (`scale` or `rate`), a larger population or more generations (seed 1 left such a plateau after about 30 generations). One can also give the network a third hidden neuron, which opens more paths to a solution, as in lesson 7.3.

A good answer includes:

- an interpretation of the loss 0.5: the network cannot tell apart two inputs with different targets, so it gives 0.5 for both;
- remedies from local search: restarts, more diversity, a larger population or network.

### 3. Evaluations against epochs with a thousand weights

With 9 weights evolution needs about 13 evaluations per epoch of gradient descent. The gradient from one backward pass gives the direction for all weights at once, and its cost grows roughly like the cost of the forward pass. Evolution has to find that direction by random changes, and in a thousand dimensions a random change is rarely a good one, so it needs many more evaluations. The difference grows with the number of weights. I would choose evolution anyway when the goal cannot be differentiated (minutes lost, the outcome of a game, a score from a simulation), when I am also searching for the network's shape, not only its weights, or when I have many machines and the evaluations can run in parallel (Salimans et al., 2017).

A good answer includes:

- that the gradient gives the direction for all weights at once, while evolution needs more and more evaluations as the number of weights grows;
- situations where evolution makes sense: a goal without a gradient, a simulation, parallelism.

### 4. Which classifier to deploy

Minutes are what counts: the evolved classifier saves about 4.9 minutes per robot, about 80 hours of work per 1000 robots. On the other hand it sends 179 healthy robots to have their load reduced. In the model that is only 5 minutes each, but the technician will rightly ask whether that is really all: a robot with a smaller load makes more trips, and warehouse workers will stop trusting advice that is so often "just in case". It makes sense to check first whether the model's costs cover everything, and perhaps to add the cost of an unneeded load reduction. Then the technician should be shown why the classifier behaves this way: a missed overload costs 200 minutes. A classifier whose decisions nobody understands is hard to keep, even if it wins on the numbers.

A good answer includes:

- a comparison in minutes (the goal decides), noticing costs the model does not know;
- that deployment needs the technician's understanding and trust, and the goal may need fixing.

### 5. Other costs

With a downtime of 50 minutes a missed fault costs not much more than some repairs. Insuring with unneeded repairs no longer pays, so evolution sends fewer healthy robots for repair, and the accuracy rises to 89.1%. The evolved classifier still loses fewer minutes than softmax regression (4.1 against 5.7), because it learns on the costs that actually apply. The costs should be set by the service, by people who know the price of downtime and are responsible for the decisions, not by a programmer or an algorithm. When the costs change, the classifier has to be evolved again and checked. The question of who sets the goals of learning systems and who answers for their effects returns in module 9.

A good answer includes:

- an explanation of the change: a cheaper downtime makes unneeded repairs pay less;
- that people responsible for the service set the goal, and that it has to be kept up to date.

## Measurements from the notebook

The reference version, the same computer as for the previous lessons.

| Measurement | Result |
|---|---|
| Experiment 1, XOR, 20 runs (50 individuals, 200 generations, `rate` 0.2, `scale` 0.5) | solved in 13 of 20; evaluations until solved: median 3186, from 2527 to 5304 |
| Experiment 1, seeds 1–4 | 1: solved after 5304 evaluations (plateau 0.5 from generation 46 to 75); 2: after 3479; 3: after 3291; 4: stuck at loss 0.5, outputs 0, 0.5, 1, 0.5 |
| Experiment 2, gradient descent (rate 2, up to 5000 epochs) | solved in 17 of 20, median 238 epochs; about 13.4 evaluations per epoch |
| Experiment 3, training log, 18,050 evaluations | seed 0: 8.33 min per robot, seed 1: 8.41 |
| Experiment 3, test robots: accuracy / broken recognized / minutes | always `wait` 83.8% / 0% / 32.4; softmax regression 92.5% / 63.0% / 14.4; evolution 77.6% / 81.5% / 9.5 |
| Experiment 4, evolution | 179 healthy robots to `reduce_load`; 99 of 102 overloads recognized (softmax: 68); never a full service |
| Experiment 5, downtime 50 min | evolution: accuracy 89.1%, 4.1 min per robot; softmax regression: 92.5%, 5.7 min |
| Computing time | 25 genes, 18,050 evaluations: about 0.8 s; 20 XOR runs: about 2.5 s |
| Notebook running time | about 16 s per language version |
