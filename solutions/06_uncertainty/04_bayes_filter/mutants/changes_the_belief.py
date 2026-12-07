"""Mutant: update multiplies and divides the belief it was given in place.

Violated requirement: update does not change its arguments; the caller may still need
the old belief.
Common mistake in the lesson: "Changing the belief in place".
"""

CAUGHT_BY = ("test_functions_do_not_change_their_input",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

AFTER_READING: list[float] | None = [0.053, 0.421, 0.421, 0.053, 0.053]
AFTER_MOVE: list[float] | None = [0.053, 0.053, 0.311, 0.421, 0.163]
AFTER_SECOND_READING: list[float] | None = [0.073, 0.016, 0.096, 0.587, 0.227]
MOST_LIKELY_CELL: int | None = 3


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def predict(belief: list[float], motion: dict[int, float]) -> list[float]:
    """The motion step: belief[i] goes to cell (i + step) % n with probability motion[step]."""
    n = len(belief)
    new = [0.0] * n
    for i, b in enumerate(belief):
        for step, p in motion.items():
            new[(i + step) % n] += b * p
    return new


def update(belief: list[float], likelihood: list[float]) -> list[float]:
    """The sensor step: belief[i] · likelihood[i], divided by the sum of the products."""
    for i, lik in enumerate(likelihood):
        belief[i] *= lik
    total = sum(belief)
    if total == 0:
        raise ValueError("the reading is impossible: every product is 0")
    for i in range(len(belief)):
        belief[i] /= total
    return belief
