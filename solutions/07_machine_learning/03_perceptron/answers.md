**English** | [Polski](answers.pl.md)

# Lesson 7.3 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/07_machine_learning/03_perceptron/README.md).

## Part A

```python
AND_WEIGHTS = (1, 1, -1.5)
OR_WEIGHTS = (1, 1, -0.5)
NAND_WEIGHTS = (-1, -1, 1.5)
XOR_NETWORK = [
    [((1, 1), -0.5), ((-1, -1), 1.5)],  # OR and NAND
    [((1, 1), -1.5)],  # AND of the two
]

AFTER_EPOCH_1 = (1.0, 0.0, 0.0)
FINAL = (1.0, -1.0, -1.0)
EPOCHS = 3
```

The gates and the XOR network are one of many right answers. The tests check what the weights compute, not the numbers themselves.

- **AND** (1, 1, −1.5): the sums for (0, 0), (0, 1), (1, 0), (1, 1) are −1.5, −0.5, −0.5 and 0.5. Only the last is positive. With weights (1, 1), any *b* greater than −2 and not greater than −1 works. For *b* = −1 the sum for (1, 0) is 0, so the output is 0, as it should be. For *b* = −2 the sum 0 falls on (1, 1) and gives 0, which is a mistake.
- **OR** (1, 1, −0.5): the sums are −0.5, 0.5, 0.5 and 1.5, so only (0, 0) gives 0.
- **NAND** (−1, −1, 1.5): AND with the signs flipped, so the sums are 1.5, 0.5, 0.5 and −0.5.
- **XOR**: XOR is true when at least one input is 1 (OR), but not both (NAND). The hidden neurons compute OR and NAND, and the output neuron combines them with an AND gate. For (1, 1), OR gives 1 and NAND 0, so AND gives 0. For (0, 1), both hidden neurons give 1, so the output is 1.

<!-- generated:perceptron-trace example=perceptron_exercise lang=en -->
The examples in reading order, (x₁, x₂) → y: (1, 1) → 0, (1, −1) → 1, (1, −2) → 1, (0, −1) → 0. Learning rate 1. Start: w = (0, 0), b = 0.

| Epoch | x | y | w · x + b | Output | Correction | w after | b after |
|---|---|---|---|---|---|---|---|
| 1 | (1, 1) | 0 | 0 | 0 | — | (0, 0) | 0 |
| 1 | (1, −1) | 1 | 0 | 0 | w + x, b + 1 | (1, −1) | 1 |
| 1 | (1, −2) | 1 | 4 | 1 | — | (1, −1) | 1 |
| 1 | (0, −1) | 0 | 2 | 1 | w − x, b − 1 | (1, 0) | 0 |
| 2 | (1, 1) | 0 | 1 | 1 | w − x, b − 1 | (0, −1) | −1 |
| 2 | (1, −1) | 1 | 0 | 0 | w + x, b + 1 | (1, −2) | 0 |
| 2 | (1, −2) | 1 | 5 | 1 | — | (1, −2) | 0 |
| 2 | (0, −1) | 0 | 2 | 1 | w − x, b − 1 | (1, −1) | −1 |
| 3 | (1, 1) | 0 | −1 | 0 | — | (1, −1) | −1 |
| 3 | (1, −1) | 1 | 1 | 1 | — | (1, −1) | −1 |
| 3 | (1, −2) | 1 | 2 | 1 | — | (1, −1) | −1 |
| 3 | (0, −1) | 0 | 0 | 0 | — | (1, −1) | −1 |

Epoch 3 has no mistakes, so learning stops: w = (1, −1), b = −1, after 5 corrections.
<!-- /generated -->

In the first epoch the perceptron gets robot (1, −1) and robot (0, −1) wrong. After the first epoch w = (1, 0), b = 0. In the second epoch it makes three mistakes, including robot (1, −1), whose sum is exactly 0: the output is 0, but it should be 1. The third epoch passes without a mistake, so training ends after 3 epochs with w = (1, −1), b = −1. The boundary *x*<sub>1</sub> − *x*<sub>2</sub> − 1 = 0 means: overloaded when the temperature exceeds the speed by more than 1 (in standard deviations).

## Part B

The reference solution follows the lesson's pseudocode. `perceptron_output` adds the products to the bias in a loop. `train_perceptron` builds a new list of weights after each mistake, so nothing changes in place, and breaks out of the loop after an epoch without mistakes. `forward` keeps the previous layer's outputs in `values` and checks the size of every neuron before computing its sum.

Alternatives:

- [forward_recursive.py](alternatives/forward_recursive.py) computes the first layer and passes its outputs, together with the rest of the network, to itself. An empty network returns its inputs;
- [perceptron_with_a_dot_helper.py](alternatives/perceptron_with_a_dot_helper.py) moves the dot product into a `dot` function, which `perceptron_output` and `forward` both use.

## Review questions

### 1. Why a perceptron does not compute XOR

The conditions on the weights for the four XOR inputs are: (0, 0) → 0, so *b* ≤ 0; (1, 1) → 0, so *w*<sub>1</sub> + *w*<sub>2</sub> + *b* ≤ 0; (0, 1) → 1, so *w*<sub>2</sub> + *b* > 0; (1, 0) → 1, so *w*<sub>1</sub> + *b* > 0. Adding the last two gives *w*<sub>1</sub> + *w*<sub>2</sub> + 2*b* > 0, and adding the first two gives *w*<sub>1</sub> + *w*<sub>2</sub> + 2*b* ≤ 0. A contradiction, so there are no such weights. Geometrically: the points with output 1 lie on one diagonal of the square and those with output 0 on the other, and no line separates them.

A good answer includes:

- the conditions on the weights and the contradiction, or the geometric argument (diagonals, no line);
- that a perceptron draws one line, so it computes only linearly separable functions.

### 2. How a hidden layer helps

Each hidden neuron draws one line and answers on which side of it the input lies. The output neuron gets these answers as new inputs and combines them like a logic gate. For XOR, one hidden neuron computes OR, the other NAND, and the output is the AND of both. In the space of the hidden neurons' answers the XOR points become linearly separable, although in the space of the inputs they were not.

A good answer includes:

- that the hidden neurons are several boundaries, or new features;
- that the output neuron combines them, e.g. as an AND of OR and NAND.

### 3. The perceptron on overloads

Overloaded and healthy robots overlap, so the data are not linearly separable. There is always some robot on the wrong side of the boundary, the rule corrects the weights after each such robot, and it never finishes an epoch without a mistake. The boundary moves towards the latest mistakes, so the result depends on the example at which training is interrupted (over epochs 1–20 the accuracy jumps from 91.6% to 94.8%). One can keep the best weights seen during training (the pocket algorithm) or average the weights over many steps. The choice has to be made on validation data, not on the test data. One can also replace the step with a sigmoid and learn by gradient descent, which settles on one solution instead of going round in circles.

A good answer includes:

- that the data are not linearly separable, so the rule does not stop and the weights depend on when it is interrupted;
- a way of choosing the weights: the best on validation data, averaging, the pocket algorithm, or gradient descent.

### 4. Stuck networks

In the failed starts gradient descent reached a local minimum: every small change of the weights increases the loss, while the network computes something other than XOR. A typical stuck network gives the outputs (0, 0.5, 1, 0.5): it is sure about two inputs and answers "fifty-fifty" for the other two. It is the same phenomenon as hill climbing and local search in lesson 4.1. Random restarts helped there, so here too one can train the network from several random starts and take the one with the smallest loss. A larger network helps as well: with four hidden neurons it worked in 100 of 100 starts.

A good answer includes:

- a local minimum, or a loss that stops falling although the weights change;
- the link to local search and a remedy: restarts or a larger network.

### 5. A network instead of kNN or rules

The network is more accurate and more sensitive to faults, and it is small and fast. Before deploying it, the number of neurons has to be chosen by validation, not on the test set. The rare repairs have to be checked too (as with `full_service` in lesson 7.2), as well as the costs of mistakes and how it works on data from the place of deployment. We lose the explanation: 45 numbers do not tell a mechanic why a robot should go to the service. The responsibility for the decision stays with the service, which should be able to reject a recommendation. A sensible answer may be "yes, but together with the technician's rules for the most expensive cases".

A good answer includes:

- a comparison of accuracy with what still has to be checked (validation, rare repairs, new data);
- the loss of explanation, or the question of responsibility.

## Notebook measurements

Reference version, the same computer as for the earlier lessons.

| Measurement | Result |
|---|---|
| Experiment 1, epochs to learn AND / OR / NAND / XOR (at most 50) | 6 / 4 / 6 / never |
| Experiment 1, weights after learning AND / OR / NAND (only in mode `mine`, here with the reference solution) | (2, 1), *b* = −2 / (1, 1), *b* = 0 / (−2, −1), *b* = 3 |
| Experiment 2, accuracy on overloads after 1 / 3 / 5 / 20 epochs | 94.2% / 91.6% / 94.5% / 93.3% |
| Experiment 2, range over epochs 1–20; "always 0" | 91.6–94.8%; 89.8% |
| Experiment 4, XOR learned in 100 starts, *h* = 2 / 3 / 4 | 77 / 99 / 100 |
| Experiment 4, median epochs to learn | 248 / 225 / 186 |
| Experiment 4, outputs of a stuck network, *h* = 2 | (0, 0.5, 1, 0.5) |
| Experiment 5, network 4–4–5 (45 parameters) | 92.7%; on broken robots 64.2% |
| Experiment 5, kNN, *k* = 15 | 92.1%; on broken robots 58.6% |
| Experiment 6, *h* = 8, rate 1, 3000 epochs | 92.9%; on broken robots 64.8% |
| Notebook running time | about 15 s per language |

The weights learned by the perceptron rule sit exactly on the boundary of some points: for AND, (2, 1), *b* = −2, robot (1, 0) has the sum 0 and gets 0. That is allowed, because output 1 needs a sum greater than 0. With 200 starts (measured with the package when writing the lesson), XOR is learned in 145, 195 and 199 starts for *h* = 2, 3 and 4, in proportions similar to those for 100 starts.
