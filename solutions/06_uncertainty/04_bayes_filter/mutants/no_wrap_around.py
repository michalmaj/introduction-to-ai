"""Mutant: predict lets probability fall off the end of the corridor.

Violated requirement: the corridor is a loop, so cell n − 1 plus one step is cell 0.
Common mistake in the lesson: "No loop".
"""

CAUGHT_BY = ("test_predict_wraps_around_the_loop",)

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
            if i + step < n:
                new[i + step] += b * p
    return new


def update(belief: list[float], likelihood: list[float]) -> list[float]:
    """The sensor step: belief[i] · likelihood[i], divided by the sum of the products."""
    products = [b * lik for b, lik in zip(belief, likelihood)]
    total = sum(products)
    if total == 0:
        raise ValueError("the reading is impossible: every product is 0")
    return [x / total for x in products]
