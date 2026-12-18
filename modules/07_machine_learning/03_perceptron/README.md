**English** | [Polski](README.pl.md)

# Lesson 7.3 — The perceptron and a small neural network

**Core** · Prerequisites: 7.2 Generalization and overfitting (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- describe an artificial neuron: weights, threshold, activation function and a linear decision boundary;
- trace and implement the perceptron learning rule, and explain when it stops;
- explain why a single perceptron cannot learn XOR, and build a network with a hidden layer that can;
- describe in words how a network learns by gradient descent and why it can get stuck;
- implement the perceptron's output, its training and the forward pass of a network.

## The problem

The kNN of lesson 7.1 remembers the whole log and goes through it again on every question. A model can also be built differently: instead of remembering examples, it learns a few numbers that are enough to answer. The oldest and simplest such model is Frank Rosenblatt's **perceptron** of 1958, loosely modelled on a nerve cell. If you did lesson 1.4, you know it from the history of AI: great hopes first, then the criticism of 1969, and years later a comeback in the form of multi-layer networks.

In this lesson the perceptron learns logic gates and how to recognize an overloaded motor from its temperature and speed. You will also see what a single perceptron cannot do, and how a small network gets past that limit.

## Intuition

The technician of lesson 7.2 looked at the measurements and checked thresholds: "hot and slow, so overloaded". A perceptron does something similar, only with numbers. It gives each feature a weight, which says how strongly, and in which direction, the feature speaks for the answer "yes". It adds up the votes and answers "yes" when the sum passes a threshold. Learning means correcting the weights after each mistake.

## The neuron

A perceptron with inputs *x*<sub>1</sub>, …, *x*<sub>*d*</sub> has weights *w*<sub>1</sub>, …, *w*<sub>*d*</sub> and a **bias** *b*. It computes a weighted sum and passes it through the step **activation function**:

$$z = w_1 x_1 + \dots + w_d x_d + b, \qquad \text{output} = \begin{cases} 1, & z > 0, \\ 0, & z \le 0. \end{cases}$$

The bias shifts the threshold: the perceptron answers 1 when the sum of weights times inputs passes −*b*. A sum of exactly 0 gives 0.

With two inputs, the points where *z* = 0 lie on the line *w*<sub>1</sub>*x*<sub>1</sub> + *w*<sub>2</sub>*x*<sub>2</sub> + *b* = 0. On one side of it the perceptron answers 1, on the other 0. So a perceptron draws one **linear decision boundary**: a line in the plane, and with more inputs a plane or a hyperplane.

Two examples on inputs 0 and 1:

- **NOT** (one input): *w* = −1, *b* = 0.5. For *x* = 0 the sum is 0.5 > 0, so the output is 1. For *x* = 1 the sum is −0.5, so 0.
- **"*x*<sub>1</sub> and not *x*<sub>2</sub>"**: *w* = (1, −1), *b* = −0.5. The sums for the inputs (0, 0), (0, 1), (1, 0), (1, 1) are −0.5, −1.5, 0.5 and −0.5, so only (1, 0) gives output 1.

## The perceptron learning rule

The weights need not be chosen by hand. For examples (**x**, *y*) with *y* equal to 0 or 1, Rosenblatt proposed a simple rule: start from zeros, read the examples in order, and after each mistake move the weights towards the right answer.

$$w_i \leftarrow w_i + \eta \, (y - \text{output}) \, x_i, \qquad b \leftarrow b + \eta \, (y - \text{output}).$$

*η* is the **learning rate** (the step). When the perceptron answered 0 instead of 1, *y* − output is +1 and the weights move towards **x**, so the sum for this example grows. When it answered 1 instead of 0, they move the other way. When the answer is right, nothing changes. One pass through all the examples is an **epoch**.

### Pseudocode

```
function TRAIN-PERCEPTRON(examples, epochs, η):
    w ← (0, …, 0), b ← 0
    repeat at most epochs times:
        mistakes ← 0
        for each (x, y) in examples, in order:
            output ← 1 if w · x + b > 0, else 0
            if output ≠ y:
                mistakes ← mistakes + 1
                w ← w + η · (y − output) · x
                b ← b + η · (y − output)
        if mistakes = 0: stop
    return w, b
```

The correction comes right after a mistake, so the next example already meets the new weights. Training ends after an epoch without mistakes, or after the given number of epochs.

**The convergence theorem** (Novikoff, 1962): if there is a line (hyperplane) that separates the examples with *y* = 1 from those with *y* = 0 without error, that is, if the data are **linearly separable**, the perceptron rule makes finitely many mistakes and stops. If there is no such line, the rule never stops correcting the weights.

## XOR and the limits of one neuron

The XOR gate gives 1 when exactly one input is 1. The points (0, 1) and (1, 0) have output 1, and (0, 0) and (1, 1) output 0. They lie on the diagonals of a square, and no line separates them. So a single perceptron cannot compute XOR, and the learning rule goes round in circles forever. Marvin Minsky and Seymour Papert described this and other limits of single-layer perceptrons in their 1969 book *Perceptrons*. Their analysis is often named as one of the reasons why research on networks slowed down in the 1970s.

The same limit applies to real data. Overloaded and healthy robots overlap in the space of temperature and speed, so no line separates them without error. The perceptron keeps correcting its weights, and its accuracy jumps from epoch to epoch between 91.6% and 94.8% (experiment 2).

## A hidden layer

The way out is several neurons joined into a **network**. The neurons of a **hidden layer** get the inputs, and each draws its own boundary. The **output** neuron gets their answers and combines them, as a logic gate combines statements in module 5. Every logic function can be built from gates, so a network with one hidden layer and enough neurons can compute any function of zeros and ones.

**Example: a temperature band.** A robot needs attention when the motor temperature *t* is above 50 °C but not above 60 °C. The task has a single input, and still no single perceptron can solve it. The answer "yes" lies between two answers "no", and one threshold cuts the number line into only two parts. Two hidden neurons and one output neuron are enough:

```mermaid
flowchart LR
    t(["t"]) -- "weight 1" --> h1["h₁ = step(t − 50)<br/>is t > 50?"]
    t -- "weight 1" --> h2["h₂ = step(t − 60)<br/>is t > 60?"]
    h1 -- "weight 1" --> o["output = step(h₁ − h₂ − 0.5)<br/>h₁ and not h₂"]
    h2 -- "weight −1" --> o
```

For *t* = 55 °C: *h*<sub>1</sub> = 1, *h*<sub>2</sub> = 0, and the output neuron gets 1 − 0 − 0.5 = 0.5 > 0, so it answers 1. For *t* = 65 °C both hidden neurons give 1, and the output 1 − 1 − 0.5 < 0 gives 0. The output neuron is the gate "*x*<sub>1</sub> and not *x*<sub>2</sub>" of the previous section.

We write a network as a list of layers. A layer is a list of neurons, and a neuron is a pair (weights, bias). The band network is `[[((1,), -50), ((1,), -60)], [((1, -1), -0.5)]]`. The **forward pass** computes the outputs layer by layer: the first layer gets the network's inputs, and each next layer the outputs of the previous one.

## Training a network by gradient descent

The perceptron rule corrects the weights of a single neuron based on its own mistake. With a hidden layer it is not known which hidden neuron "is to blame", and a step does not say whether the result was close to the threshold. So networks that learn use a smooth function instead of a step, most often the **sigmoid** σ(*z*) = 1 / (1 + *e*<sup>−*z*</sup>). Its value rises smoothly from 0 to 1.

Learning goes like this:

1. A **loss function** measures, with one number, how far the network's outputs on the training data are from the targets.
2. For each weight, we compute how the loss changes when the weight changes a little. These derivatives make up the **gradient**.
3. Each weight moves by a small step in the direction in which the loss falls fastest (**gradient descent**), and this repeats.

The gradient for all weights at once is computed by the **backpropagation** algorithm, popularized by Rumelhart, Hinton and Williams in 1986. This lesson does not derive it: a ready function of the course package trains the networks, and you write the forward pass that this function uses.

Gradient descent resembles the local search of lesson 4.1. It always goes downhill, so it can get stuck in a **local minimum**. A network with two hidden neurons learns XOR in 77 of 100 random starts, and in the others it gets stuck with outputs like (0, 0.5, 1, 0.5). With four hidden neurons it succeeds in 100 of 100 (experiment 4). A larger network has more paths to a good solution.

A 4–4–5 network (four measurements, four hidden neurons, one output per repair) trained on the service log has 45 parameters: 36 weights and 9 biases. On the test robots it has an accuracy of 92.7% and recognizes 64.2% of the broken ones. kNN with *k* = 15 has an accuracy of 92.1% and recognizes 58.6%, although it remembers the whole log: 2000 robots with four measurements each (experiment 5).

## Limitations

- **One neuron, one line.** A perceptron separates only linearly separable data. On data that overlap, the learning rule never stops, and the result depends on when we interrupt it.
- **How many neurons.** The number of hidden neurons, the learning rate and the number of epochs are parameters that have to be chosen by validation, like *k* in lesson 7.2.
- **Local minima.** Gradient descent does not guarantee the best weights. The result depends on the random start.
- **Explanation.** 45 numbers are hard to turn into a sentence like "because the motor is hot". The network is often right, but it cannot justify its decisions the way the technician's rules can.
- **The scope of this lesson.** Deep networks, backpropagation step by step and how to train them are a separate, large topic beyond this course.

## Trace it by hand

### Worked example: the perceptron learns from four robots

Four robots with the standardized temperature *x*<sub>1</sub> and speed *x*<sub>2</sub>. Output 1 means an overload: a hot and slow motor.

<!-- generated:perceptron-trace example=perceptron_worked lang=en -->
The examples in reading order, (x₁, x₂) → y: (−2, −1) → 0, (1, −2) → 1, (0, −1) → 0, (1, 0) → 1. Learning rate 1. Start: w = (0, 0), b = 0.

| Epoch | x | y | w · x + b | Output | Correction | w after | b after |
|---|---|---|---|---|---|---|---|
| 1 | (−2, −1) | 0 | 0 | 0 | — | (0, 0) | 0 |
| 1 | (1, −2) | 1 | 0 | 0 | w + x, b + 1 | (1, −2) | 1 |
| 1 | (0, −1) | 0 | 3 | 1 | w − x, b − 1 | (1, −1) | 0 |
| 1 | (1, 0) | 1 | 1 | 1 | — | (1, −1) | 0 |
| 2 | (−2, −1) | 0 | −1 | 0 | — | (1, −1) | 0 |
| 2 | (1, −2) | 1 | 3 | 1 | — | (1, −1) | 0 |
| 2 | (0, −1) | 0 | 1 | 1 | w − x, b − 1 | (1, 0) | −1 |
| 2 | (1, 0) | 1 | 0 | 0 | w + x, b + 1 | (2, 0) | 0 |
| 3 | (−2, −1) | 0 | −4 | 0 | — | (2, 0) | 0 |
| 3 | (1, −2) | 1 | 2 | 1 | — | (2, 0) | 0 |
| 3 | (0, −1) | 0 | 0 | 0 | — | (2, 0) | 0 |
| 3 | (1, 0) | 1 | 2 | 1 | — | (2, 0) | 0 |

Epoch 3 has no mistakes, so learning stops: w = (2, 0), b = 0, after 4 corrections.
<!-- /generated -->

In the first epoch the perceptron makes two mistakes, and the corrections move the boundary back and forth. In the second epoch the sum for robot (1, 0) is exactly 0: the output is 0 but should be 1, so there is another correction. The third epoch passes without a mistake. The final weights w = (2, 0), b = 0 mean the boundary *x*<sub>1</sub> = 0: every robot warmer than average is overloaded. On these four robots, that is enough.

### Your turn

1. Choose the weights of three gates for inputs 0 and 1, as tuples (*w*<sub>1</sub>, *w*<sub>2</sub>, *b*): `AND_WEIGHTS` (1 only for (1, 1)), `OR_WEIGHTS` (0 only for (0, 0)) and `NAND_WEIGHTS` (0 only for (1, 1)).
2. Build `XOR_NETWORK`: a network with one hidden layer that computes XOR with the step function.
3. Trace the perceptron rule, with learning rate 1, on four other robots:

<!-- generated:perceptron-trace example=perceptron_exercise lang=en show=inputs -->
The examples in reading order, (x₁, x₂) → y: (1, 1) → 0, (1, −1) → 1, (1, −2) → 1, (0, −1) → 0. Learning rate 1. Start: w = (0, 0), b = 0.
<!-- /generated -->

Fill in `task.py` with the weights and the bias after the first epoch (`AFTER_EPOCH_1`) and at the end of training (`FINAL`), as tuples (*w*<sub>1</sub>, *w*<sub>2</sub>, *b*), and the number of epochs (`EPOCHS`), counting the last one, without mistakes.

## Properties

| | Perceptron | Network with a hidden layer |
|---|---|---|
| Model | *d* weights and a bias | the weights and biases of all neurons |
| Boundary | one line (hyperplane) | any shape, depending on the number of neurons |
| Learning | the perceptron rule, a correction after each mistake | gradient descent, gradient from backpropagation |
| Stopping | after an epoch without mistakes; never on non-separable data | after the given number of epochs, or when the loss stops falling |
| Answer | one weighted sum | the forward pass, layer by layer |
| Pitfalls | data that are not linearly separable | local minima, the choice of the number of neurons and the step |

## Common mistakes

1. **Firing at zero.** `perceptron_output` compares the sum with `>= 0`. A sum of exactly 0 has to give 0.
2. **A bias that never learns.** `train_perceptron` corrects the weights but not *b*. The boundary then always passes through the origin, and the perceptron cannot learn even AND.
3. **Corrections once per epoch.** `train_perceptron` sums the corrections of a whole epoch and applies them at the end. That is a different algorithm: the perceptron rule corrects right after a mistake.
4. **Every layer reads the inputs.** `forward` gives every layer the network's inputs instead of the previous layer's outputs.
5. **No activation at the output.** `forward` applies the activation function in the hidden layers but not in the last one.
6. **Sizes left unchecked.** `forward` does not check whether a neuron has as many weights as its layer has inputs, or checks only one direction (too many weights, but not too few). `zip` silently cuts off the excess, and the network computes something other than it should.

The lesson's tests catch each of these mistakes.

## The task

### Part A: by hand

Fill in the constants from "Your turn" in `task.py`. The tests check the gates and the XOR network on the four inputs, so any correct weights pass. Write the perceptron trace as tuples of numbers, e.g. `(0.5, -1.0, 2.0)`, and the number of epochs as an integer. The tests accept an error of up to 0.002.

### Part B: implementation

Implement three functions in `task.py`, following the sections on the neuron, the perceptron rule and the hidden layer:

- `perceptron_output(weights, bias, x)`: 1 if *w*<sub>1</sub>*x*<sub>1</sub> + … + *b* > 0, else 0;
- `train_perceptron(examples, epochs, rate=1.0)`: the pair (weights, bias), following the pseudocode. An example is a pair (**x**, *y*) with *y* equal to 0 or 1;
- `forward(network, x, activation)`: the list of the outputs of the last layer. The activation function comes as an argument, e.g. `step` or `sigmoid` from `introai.learning.network`. A neuron with a different number of weights than its layer has inputs gives `ValueError`.

No function changes its arguments.

The tests check:

- `perceptron_output` on examples, including a sum of exactly 0 and three inputs;
- `train_perceptron` on the worked example, on the gates AND, OR and NAND, with learning rates 0.5 and 0.25 and after a single epoch, against the reference;
- that `train_perceptron` on XOR stops after the given number of epochs (1, 2 and 10);
- `forward` on the band network, on a network with three layers, with the step function, the sigmoid and no squashing, and on a 4–4–5 network trained by the package on 300 robots of the log;
- that `forward` raises an error for wrong sizes, with too many weights and with too few;
- that the functions do not change their arguments.

`task.py` does not import `introai.learning.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/07_machine_learning/03_perceptron
```

Start with `perceptron_output`, then write `train_perceptron`, and finally `forward`.

### Acceptance criteria

- All of the lesson's tests pass.
- You can explain why a single perceptron does not compute XOR, while a network with a hidden layer does.
- You can explain why the perceptron rule does not stop on the overload data.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **Which weights you chose in Part A.** Every gate and XOR network that gives the right outputs is correct, whatever its number of neurons and layers.
- **How you compute.** A loop, `zip` with `sum`, or a helper function give the same result. `forward` can also be written recursively.
- **Stopping after an epoch without mistakes.** Such an epoch changes nothing, so the result is the same with and without stopping. Stopping only saves time.
- **Training networks.** The course package provides gradient descent and backpropagation. The tests do not check whether you understand how they work.
- **Understanding.** Passing tests do not prove that you can explain what a linear boundary is.
- **Ways around the import ban.** The test detects a plain import of `introai.learning.reference`, not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. The perceptron on the gates AND, OR, NAND and XOR: the number of epochs, or "never", with a drawing of the boundaries.
2. The perceptron recognizes an overload from temperature and speed: the accuracy after successive epochs, and the boundary after 1, 5 and 20 epochs.
3. Your XOR network and the band network, run through your `forward`.
4. A 2–*h*–1 network learns XOR by gradient descent: how many times out of 100 it succeeds with *h* = 2, 3 and 4.
5. A 4–4–5 network on the service log against kNN.
6. Your turn: another number of neurons, another step or another number of epochs.

## Review questions

1. Show that no perceptron computes XOR. Hint: write the conditions on *w*<sub>1</sub>, *w*<sub>2</sub> and *b* for the four inputs and add two of them side by side.
2. How does a hidden layer make it possible to compute XOR? What does each hidden neuron do, and what does the output neuron do?
3. A perceptron trained on overloads has an accuracy of 94.2% after 1 epoch, 91.6% after 3 epochs and 93.3% after 20 epochs, and it never stops. Why? Which version of the weights would you choose, and how?
4. A network with two hidden neurons learns XOR in 77 of 100 random starts, and with four in 100 of 100. What happens in the failed starts? What from module 4 does this resemble, and what helped there?
5. A 4–4–5 network with 45 parameters recognizes 64.2% of the broken robots, kNN with *k* = 15 only 58.6%. Would you deploy the network instead of kNN or the technician's rules? What would you still have to check, and what do you lose?

## If you get stuck

<details>
<summary>Hint 1: the gates and XOR</summary>

For AND you are looking for weights that make the sum for (1, 1) positive and for (0, 1) and (1, 0) not. Try *w*<sub>1</sub> = *w*<sub>2</sub> = 1 and choose *b*. XOR is true when at least one input is 1, but not both at once. A single perceptron can compute each of these two parts, and a third one can combine them.

</details>

<details>
<summary>Hint 2: train_perceptron</summary>

Start with `weights = [0.0] * len(examples[0][0])` and `bias = 0.0`. Count the mistakes in each epoch. After a mistake, `error = y - output` and the new weights are `[w + rate * error * v for w, v in zip(weights, x)]`; this builds a new list, so nothing changes in place. After an epoch without mistakes, break out of the loop.

</details>

<details>
<summary>Hint 3: forward</summary>

Keep a list `values`, at first equal to `list(x)`. For each layer compute `outputs`: for each neuron `(weights, bias)` check `len(weights) == len(values)`, compute the sum and append `activation(sum)`. At the end of the layer set `values = outputs`.

</details>

## What to remember

- A perceptron computes a weighted sum of its inputs plus a bias and answers 1 when it is positive. It draws one linear boundary.
- The perceptron rule corrects the weights after each mistake. On linearly separable data it stops, on other data never.
- XOR is not linearly separable. A network with a hidden layer combines several boundaries and computes any logic function.
- Networks are trained by gradient descent with the gradient from backpropagation. It can get stuck in a local minimum.

## What next

- After your own attempt, compare with the solution and the answers in [solutions/07_machine_learning/03_perceptron/](../../../solutions/07_machine_learning/03_perceptron/).
- This is the last core lesson of module 7. Next you can choose optional lessons, in any order:
  - [7.4 k-means clustering](../04_k_means/README.md) learns without labels and chooses where to put the packing stations in the hall;
  - [7.5 Decision trees](../05_decision_trees/README.md) goes back to the service log and learns rules the technician can read.
  - [7.6 Linear regression](../06_linear_regression/README.md) predicts the energy of a route and shows the gradient descent by which the network of this lesson learns;
  - [7.7 Neuroevolution](../07_neuroevolution/README.md) comes back to the networks of this lesson and chooses their weights with the genetic algorithm of module 4.

## References

- F. Rosenblatt, "The perceptron: a probabilistic model for information storage and organization in the brain", *Psychological Review* 65(6), 1958, pp. 386–408.
- A. B. J. Novikoff, "On convergence proofs on perceptrons", *Proceedings of the Symposium on the Mathematical Theory of Automata* 12, 1962, pp. 615–622.
- M. Minsky, S. Papert, *Perceptrons*, MIT Press, 1969.
- D. E. Rumelhart, G. E. Hinton, R. J. Williams, "Learning representations by back-propagating errors", *Nature* 323, 1986, pp. 533–536.
- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sections 19.6 (linear classification, including classifiers with a hard threshold) and 21.1 (simple feedforward networks).
