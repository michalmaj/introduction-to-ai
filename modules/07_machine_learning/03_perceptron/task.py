"""Lesson 7.3: the perceptron and a small neural network.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: choose the weights of three gates and of a network for XOR, and trace the
perceptron learning rule by hand.
Part B: implement perceptron_output, train_perceptron and forward.

Check your work from the repository root:

    uv run pytest modules/07_machine_learning/03_perceptron
"""

# ---------------------------------------------------------------------------------------
# Part A: "Your turn".
#   - a gate is a tuple (w1, w2, b) for perceptron_output, e.g. (0.5, 2, -1);
#   - a network is a list of layers, a layer a list of neurons, a neuron a pair
#     (weights, bias); with the step activation. For example, a network with three
#     inputs and one hidden neuron: [[((1, 1, 1), -2)], [((1,), 0)]];
#   - the trace: (w1, w2, b) as a tuple of numbers, e.g. (0.5, -1.0, 2.0); EPOCHS as an
#     integer, counting the last epoch, the one without mistakes.
# ---------------------------------------------------------------------------------------

AND_WEIGHTS: tuple | None = None
OR_WEIGHTS: tuple | None = None
NAND_WEIGHTS: tuple | None = None
XOR_NETWORK: list | None = None

AFTER_EPOCH_1: tuple | None = None  # (w1, w2, b) after the first epoch
FINAL: tuple | None = None  # (w1, w2, b) at the end of training
EPOCHS: int | None = None  # how many epochs training took


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - weights and inputs are lists or tuples of numbers of the same length;
#   - an example of the perceptron is a pair (x, y): x a tuple of numbers, y 0 or 1;
#   - activation is a function of one number, e.g. step or sigmoid from
#     introai.learning.network (the tests and the notebook pass it in);
#   - no function changes its arguments.
# ---------------------------------------------------------------------------------------


def perceptron_output(weights: list, bias: float, x: tuple) -> int:
    """1 if w1 · x1 + w2 · x2 + … + bias > 0, else 0 (a sum of exactly 0 gives 0)."""
    raise NotImplementedError(
        "TODO: implement perceptron_output in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def train_perceptron(examples: list, epochs: int, rate: float = 1.0) -> tuple[list, float]:
    """(weights, bias) learned by the perceptron learning rule.

    Start from zero weights and bias 0. Go through the examples in order; right after
    each example the perceptron gets wrong, add rate · (y − output) · x_i to each weight
    and rate · (y − output) to the bias. Stop after an epoch with no mistakes, or after
    epochs epochs.
    """
    raise NotImplementedError(
        "TODO: implement train_perceptron in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def forward(network: list, x: tuple, activation) -> list:
    """The outputs of the last layer.

    Each neuron gives activation(Σ w_i · input_i + bias); the first layer takes x, each
    next layer takes the outputs of the previous one. If a neuron has a different number
    of weights than its layer has inputs, raise a ValueError.
    """
    raise NotImplementedError(
        "TODO: implement forward in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
