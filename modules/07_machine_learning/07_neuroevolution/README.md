**English** | [Polski](README.pl.md)

# Lesson 7.7 — Neuroevolution

**Optional** · Prerequisites: 7.3 The perceptron and a small neural network, and 4.2 Genetic algorithms (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- encode the weights of a network from lesson 7.3 as a genome and decode them back;
- evaluate a network by what it does, without a gradient: by its loss on XOR and by the minutes the service loses;
- implement the genetic algorithm of lesson 4.2 for genes that are real numbers;
- compare the cost of evolution (the number of evaluations) with the cost of gradient descent (the number of epochs);
- explain when evolving weights makes sense and when gradient descent wins.

## The problem

In lessons 7.1–7.3 and 7.5 the classifiers learned to hit the labels. The service, however, pays not for accuracy but for time. Replacing a battery costs 30 minutes of work, and a robot that still has a fault after its repair loses a whole shift, 200 minutes. Mistakes are therefore not equally expensive: an unneeded load reduction costs 5 minutes, a missed overload 200.

We want a classifier that loses as few minutes as possible. Gradient descent will not help here. The classifier picks the repair with the largest score, so a small change of the weights usually changes no decision at all, and sometimes changes one abruptly. The minutes lost, as a function of the weights, are a staircase, and its derivative is zero almost everywhere. We need a method for which it is enough to be able to evaluate a solution.

## Intuition

The genetic algorithm of lesson 4.2 needed no gradient. It judged tours by their length, and better tours became parents more often. The same can be done with the weights of a network. The list of weights is a genome, the network built from them is an individual, and its fitness measures what the network does: how many minutes the service loses when it follows the network's advice. Training a network by evolution in this way is called **neuroevolution**.

## Weights as a genome

The network of lesson 7.3 is a list of layers, a layer a list of neurons, and a neuron a pair (weights, bias). The genome is the same numbers in one list: layer by layer, neuron by neuron, first the neuron's weights, then its bias. A neuron in a layer with *n* inputs uses *n* + 1 genes.

For the network (2, 2, 1), that is two inputs, two hidden neurons and one output, the genome has 9 numbers: genes 1–3 are hidden neuron 1, genes 4–6 hidden neuron 2, and genes 7–9 the output neuron. **Decoding** turns the genome back into a network. A genome of the wrong length is an error, because it cannot be read unambiguously.

The repair classifier of this lesson is the network (4, 5) without a hidden layer: four standardized measurements and five neurons, one for each repair. A robot gets the repair whose neuron gives the largest score. This network has 5 · (4 + 1) = 25 genes.

## Evaluation by behaviour

The fitness function takes a genome and returns a **loss**: a number the algorithm minimizes.

- **XOR.** The (2, 2, 1) network with the sigmoid gets the four XOR inputs. The loss is the sum of squared differences between output and target. The network solves XOR when every output is less than 0.1 from its target.
- **Minutes lost.** The classifier chooses a repair for every robot of the training log, and the loss is the mean number of minutes lost per robot.

The minutes lost for one robot depend on the repair chosen and on the right repair from the label:

| Repair | Cost of the repair | Removes the faults of a robot labelled |
|---|---|---|
| `wait` | 0 min | none |
| `replace_battery` | 30 min | `replace_battery` |
| `repair_charger` | 60 min | `repair_charger` |
| `reduce_load` | 5 min | `reduce_load` |
| `full_service` | 150 min | all |

The label `wait` means a healthy robot, `full_service` a robot with at least two faults, and every other label one fault. A robot loses the cost of its repair, and if a fault remains after the repair, also the downtime: 200 minutes. The costs are the same as in lesson 6.3.

## A genetic algorithm on real numbers

The algorithm of lesson 4.2 worked on permutations of cities. Weight genes are real numbers, so crossover and mutation change:

- **the first population:** every gene drawn from the normal distribution `rng.gauss(0, 1)`;
- **the tournament** as in 4.2: among `tournament_size` different individuals drawn with `rng.sample`, the one with the smallest loss wins, and on a tie the first one drawn;
- **uniform crossover:** each gene of the child comes from one of the parents, each with probability 1/2;
- **Gaussian mutation:** each gene, with probability `rate`, gets `rng.gauss(0, scale)` added;
- **elitism:** the first child of every generation is a copy of the best individual (the first one on a tie). Thanks to it the smallest loss in the population never rises.

Every individual of every population is evaluated exactly once, so *G* generations of a population of *P* cost *P* · (*G* + 1) evaluations.

### Pseudocode

```
function EVOLVE(loss, size, rng, P, G, rate, scale, k):
    population ← P genomes of `size` genes gauss(0, 1)
    losses ← [loss(g) for g in population]
    history ← [min(losses)]
    repeat G times:
        children ← [a copy of the best genome]             (the elite; the first on a tie)
        while there are fewer than P children:
            a ← TOURNAMENT(k);  b ← TOURNAMENT(k)          (the smallest loss among k different)
            child ← each gene from a or from b, 1/2 each
            append MUTATE(child, rate, scale) to children
        population ← children;  losses ← [loss(g) for g in population]
        append min(losses) to history
    return the best genome of the last population, history
```

## The cost: evaluations against epochs

On XOR from 20 seeds (experiments 1 and 2):

| | Solves XOR | Needs (median) |
|---|---|---|
| evolution, 50 individuals, 200 generations | in 13 of 20 runs | 3186 evaluations |
| gradient descent of lesson 7.3 | in 17 of 20 runs | 238 epochs |

An epoch is a pass forward and backward through the four inputs, and an evaluation is the forward pass alone. Evolution needs about 13 evaluations for each epoch of gradient descent. With 9 weights that is not much yet. The gradient, however, gives the direction for all weights at once, while evolution gropes for it. The more weights, the bigger the gradient's advantage.

Evolution gets stuck too. In the run with seed 4 the smallest loss stops at 0.5 and never falls: the network gives 0.5 on two inputs, and no small change of the weights improves that. In the run with seed 1 the loss stays at the same level for about 30 generations, and then a mutation leads the population off the plateau. It is the same problem of local minima as in the hill climbing of lesson 4.1 and the gradient descent of lesson 7.3.

## When evolution makes sense

Evolving weights makes sense when:

- **the goal has no gradient:** like minutes lost, the number of games won, or the outcome of a yes-or-no decision;
- **the evaluation comes from a simulation:** a robot drives through the warehouse, and the score is the result of the whole trip. [Module 8](../../08_reinforcement_learning/README.md) deals with this kind of learning from rewards;
- **the network is small,** so the number of evaluations is acceptable.

Gradient descent wins when the loss is smooth (say the sum of squares or the cross-entropy) and there are many weights. That is why large networks are trained by gradient.

## The repair classifier on minutes lost

On the test robots (experiment 3):

| Classifier | Accuracy | Broken robots recognized | Minutes lost per robot |
|---|---|---|---|
| always `wait` | 83.8% | 0% | 32.4 |
| softmax regression (gradient descent on the labels) | 92.5% | 63.0% | 14.4 |
| evolution on minutes lost, about 18,000 evaluations | 77.6% | 81.5% | 9.5 |

The evolved classifier is wrong more often, and yet it costs a third less. The confusion matrix (experiment 4) shows why. Evolution sends 179 healthy robots to have their load reduced: only 5 minutes each, and in exchange it recognizes 99 of the 102 overloaded robots, each of which would cost 200 minutes if missed. Softmax regression recognizes only 68 of them. Evolution never chooses a full service: robots with two faults are 6 in 1000, and each full service costs 150 minutes.

It is the same idea as in lesson 6.3: a decision should depend on the costs of mistakes, not only on what is most likely. In lesson 7.2 accuracy turned out to be a poor measure when faults are rare. Here we see that when mistakes have different costs, one can learn directly on the costs.

## Limitations

- **The number of evaluations grows with the number of weights.** 25 weights and 18,000 evaluations take a second. Thousands of weights would need millions of evaluations.
- **No guarantee.** A run can get stuck (seed 4 on XOR), and the result depends on the seed. Several runs and taking the best help, like the restarts of lesson 4.1.
- **Overfitting.** On the training log the evolved classifier loses 8.33 minutes per robot, on the test robots 9.5. The loss on the training log, which evolution saw, is therefore a little too optimistic.
- **People set the goal.** The costs of repairs and of downtime are the service's decision. Another downtime gives another classifier (experiment 5), and when the costs change, it has to be evolved again.

## Trace it by hand

### Worked example: a genome and minutes lost

The genome of a (2, 2, 1) network whose hidden neurons copy *x*<sub>1</sub> and *x*<sub>2</sub> and whose output computes OR. The network runs with the step function of lesson 7.3:

<!-- generated:genome-table example=genome_worked lang=en -->
The network (2, 2, 1) has 9 genes:

| Gene | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Value | 1 | 0 | −0.5 | 0 | 1 | −0.5 | 1 | 1 | −0.5 |

After decoding, each neuron takes its weights and then its bias:

| Neuron | Genes | Weights | Bias |
|---|---|---|---|
| hidden 1 | 1–3 | (1, 0) | −0.5 |
| hidden 2 | 4–6 | (0, 1) | −0.5 |
| output | 7–9 | (1, 1) | −0.5 |

The network on the XOR inputs, with the step function (1 when *z* > 0, else 0):

| *x*₁ | *x*₂ | *z* of hidden 1 | *h*₁ | *z* of hidden 2 | *h*₂ | *z* of the output | Output | XOR | Right? |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | −0.5 | 0 | −0.5 | 0 | −0.5 | 0 | 0 | yes |
| 0 | 1 | −0.5 | 0 | 0.5 | 1 | 0.5 | 1 | 1 | yes |
| 1 | 0 | 0.5 | 1 | −0.5 | 0 | 0.5 | 1 | 1 | yes |
| 1 | 1 | 0.5 | 1 | 0.5 | 1 | 1.5 | 1 | 0 | no |

Wrong outputs: 1 of 4.
<!-- /generated -->

The network computes OR, so it is wrong only on (1, 1), where XOR gives 0.

Four robots: a right repair, an unneeded one, a missed fault, and a full service instead of a charger repair:

<!-- generated:minutes-table example=minutes_worked lang=en -->
| Robot | Repair | Right repair (label) | Repair cost | Fault left? | Minutes lost |
|---|---|---|---|---|---|
| 1 | `replace_battery` | `replace_battery` | 30 | no | 30 |
| 2 | `repair_charger` | `wait` | 60 | no | 60 |
| 3 | `wait` | `reduce_load` | 0 | yes, + 200 | 200 |
| 4 | `full_service` | `repair_charger` | 150 | no | 150 |

On average (30 + 60 + 200 + 150) / 4 = 110 min per robot.
<!-- /generated -->

The missed fault (robot 3) costs the most. The unneeded charger repair (robot 2) and the full service instead of a charger repair (robot 4) cost only their working time.

### Your turn

The genome of a (2, 2, 1) network:

<!-- generated:genome-table example=genome_exercise lang=en show=inputs -->
The network (2, 2, 1) has 9 genes:

| Gene | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Value | 2 | 1 | −1 | 1 | 1 | −2 | 1 | −1 | 0 |
<!-- /generated -->

Five robots:

<!-- generated:minutes-table example=minutes_exercise lang=en show=inputs -->
| Robot | Repair | Right repair (label) |
|---|---|---|
| 1 | `reduce_load` | `wait` |
| 2 | `wait` | `replace_battery` |
| 3 | `full_service` | `reduce_load` |
| 4 | `replace_battery` | `full_service` |
| 5 | `reduce_load` | `reduce_load` |
<!-- /generated -->

Fill in `task.py`:

- `OUTPUTS`: the network's outputs with the step function (1 when *z* > 0, else 0) for the inputs (0, 0), (0, 1), (1, 0), (1, 1), as a tuple of zeros and ones;
- `WRONG`: on how many of these inputs the output differs from XOR;
- `GENES_4_3_5`: the number of genes of the network (4, 3, 5), the repair classifier with three hidden neurons;
- `MINUTES_LOST`: the mean number of minutes lost by the five robots.

## Properties

| | Evolving weights | Gradient descent |
|---|---|---|
| What it needs | only evaluations of a genome | the derivative of the loss with respect to every weight |
| The loss | any, a staircase too (minutes lost) | smooth (MSE, cross-entropy) |
| Cost | *P* · (*G* + 1) evaluations | epochs, each with a forward and a backward pass |
| Many weights | slower and slower | well |
| Randomness | the first population, tournaments, crossover, mutation | usually only the starting weights |
| Guaranteed progress | with elitism the smallest loss never rises | with a good rate the loss goes down |

## Common mistakes

1. **The bias first.** `decode` gives each neuron its bias first, then its weights. A genome read in another order is another network: the numbers land in the wrong places and agree neither with the lesson's encoding nor with the package's classifier.
2. **A full service that does not fix.** `minutes_lost` adds the downtime after a full service too.
3. **A healthy robot with a fault.** `minutes_lost` treats a robot labelled `wait` as broken and adds the downtime.
4. **Every gene mutated.** `mutate` changes every gene and ignores `rate`. Children differ too much from their parents, so good genes are lost.
5. **No elite.** All children come from tournaments. The best genome can be lost, and the smallest loss can rise.
6. **An elite that changes.** Crossover writes the child into the first parent's list, and the elite is that same list, not a copy. The elite changes before it reaches the new population.
7. **The elite evaluated twice.** `evolve` evaluates the elite once more in every generation. The result does not change, but evaluations are the method's cost, and a fitness from a simulation can give another result at every evaluation.
8. **A start from zeros.** `evolve` starts every genome at zero, as the perceptron rule did in lesson 7.3. The whole first population is then the same, and only mutation brings any variety.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. Write the outputs as a tuple of zeros and ones, the numbers of genes and of mistakes as whole numbers, and round the minutes to three decimal places. The tests compare the outputs and the whole numbers exactly, and the minutes with an error of up to 0.002.

### Part B: implementation

Implement four functions in `task.py`:

- `decode(genome, sizes)`: the network in the format of 7.3 for layer sizes such as (2, 2, 1). A genome of the wrong length raises a `ValueError`;
- `minutes_lost(actions, labels)`: the mean number of minutes lost per robot, with the costs `REPAIR_COSTS` and the downtime `DOWNTIME` already in `task.py`. Lists of different lengths, or empty ones, raise a `ValueError`;
- `mutate(genome, rate, scale, rng)`: a new genome after Gaussian mutation;
- `evolve(fitness, size, rng, population_size, generations, rate, scale, tournament_size=3)`: the pair (best genome, history) following the pseudocode. The history has `generations + 1` values: the smallest loss of the first population and of each following one.

All randomness comes from the `rng` passed in. No function changes its arguments.

The tests check:

- `decode` for the genes 0, 1, … in the networks (2, 2, 1), (2, 3, 1) and (4, 5), against the reference version, the network of the worked example on the XOR inputs, and the `ValueError` for a genome too short and too long;
- `minutes_lost` for every pair (repair, label), for the worked example and for 40 random robots, against the reference version, and the `ValueError` for lists of different lengths and empty ones;
- `mutate`: with `rate` 0 nothing changes, with `rate` 1 every gene changes, with other values about `rate` of the genes change, by 0 on average and with a spread of about `scale`, and the same seed gives the same result;
- `evolve`: genes of the first population with a mean of about 0 and a spread of about 1 (with 0 generations), a tournament that always picks the best genome when `tournament_size` equals the population size, the fitness called exactly `population_size · (generations + 1)` times, a history that never rises and starts with the smallest loss of the first population, a returned genome whose loss equals the last value of the history, an elite that reaches the next generation unchanged, a minimum of Σ(*x* − 3)² in five genes below 0.05 after 100 generations, the same result for the same seed, another for another seed, and no use of the global `random` module;
- that the functions do not change their arguments.

`task.py` does not import `introai.learning.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/07_machine_learning/07_neuroevolution
```

Start with `decode` and `minutes_lost`, then write `mutate`, and `evolve` last.

### Acceptance criteria

- All the lesson's tests pass.
- You can explain why the minutes lost have no useful gradient.
- You can explain why a less accurate classifier can lose fewer minutes.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **The exact sequence of draws.** Two correct implementations may draw in another order and get other populations. The tests therefore check properties of `mutate` and `evolve`, not particular genomes.
- **Crossover.** The tests cannot tell uniform crossover from another kind, such as copying one parent: any of them finds the minimum of a simple bowl. You will see the difference in the notebook's runs.
- **Ties and the elite's place.** With losses that are real numbers exact ties hardly ever happen, so the tests check the rule "the first on a tie" neither in the tournament nor in choosing the elite. Nor do they check that the elite is the first child: it is enough that it reaches the new population unchanged.
- **The choice of parameters.** You choose the population size, the number of generations, `rate` and `scale` in the experiments.
- **Understanding.** Passing tests do not prove you can explain when evolution has an advantage over the gradient.
- **Getting around the import ban.** The test detects a plain import of `introai.learning.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. XOR without a gradient: 20 runs and the history of four of them.
2. Evaluations against epochs: evolution and gradient descent on the same network.
3. The repair classifier on minutes lost, softmax regression and "always wait".
4. Where the minutes go: the confusion matrices.
5. Your turn: another downtime or other repair costs.

## Review questions

1. Why do the minutes lost have no useful gradient with respect to the classifier's weights? What happens to the loss when one weight changes a little?
2. The run with seed 4 stopped at a loss of 0.5 and never fell. What might that mean for the network's outputs? What would you do to make it happen less often?
3. On XOR evolution needs a median of 3186 evaluations, gradient descent 238 epochs. How will that difference change for a network with a thousand weights? When would you choose evolution anyway?
4. The evolved classifier has an accuracy of 77.6% and loses 9.5 minutes per robot, softmax regression 92.5% and 14.4 minutes. Which would you deploy in the service? What would the technician say on seeing 179 healthy robots sent to have their load reduced?
5. With a downtime of 50 minutes the evolved classifier has an accuracy of 89.1% and loses 4.1 minutes, softmax regression 5.7 minutes. Why did evolution change its behaviour? Who should set the costs such a classifier learns from?

## If you get stuck

<details>
<summary>Hint 1: decode and minutes_lost</summary>

In `decode` first count how many genes are needed: the sum of (*n*<sub>in</sub> + 1) · *n*<sub>out</sub> over the pairs of consecutive sizes from `zip(sizes, sizes[1:])`. Then walk an index `k` through the genome: a neuron takes `genome[k : k + n_in]` as its weights and `genome[k + n_in]` as its bias, and `k` grows by `n_in + 1`. In `minutes_lost` add `REPAIR_COSTS[action]` for each pair, and `DOWNTIME` only when a fault remains: the label is not `wait`, the repair is not `full_service`, and the repair differs from the label.

</details>

<details>
<summary>Hint 2: mutate</summary>

Build a new list. For each gene draw `rng.random()`, and when it is smaller than `rate`, add `rng.gauss(0, scale)` to the gene.

</details>

<details>
<summary>Hint 3: evolve</summary>

Keep a list of losses parallel to the population and compute it once per generation. The elite is `list(...)` of the best genome: a copy, so that nothing changes it. A tournament: `rng.sample(range(population_size), tournament_size)` and the index with the smallest loss, the first on a tie. Build the child as a new list: `[x if rng.random() < 0.5 else y for x, y in zip(a, b)]`, then `mutate`.

</details>

## What to remember

- The weights of a network can be written as a genome and chosen by a genetic algorithm. It is enough to be able to judge a network by what it does.
- Evolution pays in evaluations and loses to the gradient when the loss is smooth and the weights many. It wins when the goal cannot be differentiated.
- Learning directly on the costs (minutes lost) gives another classifier than learning on the labels: less accurate, but cheaper.
- People set the goal of learning. Other costs make another classifier.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/07_machine_learning/07_neuroevolution/](../../../solutions/07_machine_learning/07_neuroevolution/).
- This is the last lesson of module 7. [Module 8](../../08_reinforcement_learning/README.md) deals with reinforcement learning: a robot learns from rewards for whole trips, not from labels.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, section 4.1.4 (evolutionary algorithms) and chapter 21 (training neural networks).
- D. J. Montana, L. Davis, "Training feedforward neural networks using genetic algorithms", *Proceedings of IJCAI-89*, 1989, pp. 762–767.
- X. Yao, "Evolving artificial neural networks", *Proceedings of the IEEE* 87(9), 1999, pp. 1423–1447.
- T. Salimans, J. Ho, X. Chen, S. Sidor, I. Sutskever, "Evolution strategies as a scalable alternative to reinforcement learning", arXiv:1703.03864, 2017.
