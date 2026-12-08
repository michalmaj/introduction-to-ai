"""Mutant: train_perceptron sums the corrections of a whole epoch and applies them once,
at the end of the epoch.

Violated requirement: the perceptron learning rule corrects right after each mistake,
so the next example already meets the new weights.
Common mistake in the lesson: "Corrections once per epoch".
"""

CAUGHT_BY = ("test_train_perceptron_examples",)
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
        change = [0.0] * len(weights)
        change_bias = 0.0
        for x, y in examples:
            error = y - perceptron_output(weights, bias, x)
            if error != 0:
                mistakes += 1
                change = [c + rate * error * value for c, value in zip(change, x)]
                change_bias += rate * error
        weights = [w + c for w, c in zip(weights, change)]
        bias += change_bias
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
            outputs.append(activation(total))
        values = outputs
    return values
