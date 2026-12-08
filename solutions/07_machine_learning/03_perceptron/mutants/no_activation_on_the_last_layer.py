"""Mutant: forward applies the activation to the hidden layers but not to the last one.

Violated requirement: every neuron, in the last layer too, gives activation(sum).
Common mistake in the lesson: "No activation at the output".
"""

CAUGHT_BY = ("test_forward_examples",)
# ---------------------------------------------------------------------------------------
# Part A: answers. Any weights that compute the gates are right; these are one choice.
# ---------------------------------------------------------------------------------------

AND_WEIGHTS: tuple | None = (1, 1, -1.5)
OR_WEIGHTS: tuple | None = (1, 1, -0.5)
NAND_WEIGHTS: tuple | None = (-1, -1, 1.5)
XOR_NETWORK: list | None = [
    [((1, 1), -0.5), ((-1, -1), 1.5)],  # OR and NAND
    [((1, 1), -1.5)],  # AND of the two
]

AFTER_EPOCH_1: tuple | None = (1.0, 0.0, 0.0)
FINAL: tuple | None = (1.0, -1.0, -1.0)
EPOCHS: int | None = 3


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def perceptron_output(weights: list, bias: float, x: tuple) -> int:
    """1 if w1 · x1 + w2 · x2 + … + bias > 0, else 0."""
    total = bias
    for w, value in zip(weights, x):
        total += w * value
    return 1 if total > 0 else 0


def train_perceptron(examples: list, epochs: int, rate: float = 1.0) -> tuple[list, float]:
    """(weights, bias) learned by the perceptron learning rule."""
    weights = [0.0] * len(examples[0][0])
    bias = 0.0
    for _ in range(epochs):
        mistakes = 0
        for x, y in examples:
            error = y - perceptron_output(weights, bias, x)
            if error != 0:
                mistakes += 1
                weights = [w + rate * error * value for w, value in zip(weights, x)]
                bias += rate * error
        if mistakes == 0:
            break
    return weights, bias


def forward(network: list, x: tuple, activation) -> list:
    """The outputs of the last layer."""
    values = list(x)
    for layer in network:
        outputs = []
        for weights, bias in layer:
            if len(weights) != len(values):
                raise ValueError(f"a neuron has {len(weights)} weights for {len(values)} inputs")
            total = bias + sum(w * value for w, value in zip(weights, values))
            outputs.append(total if layer is network[-1] else activation(total))
        values = outputs
    return values
