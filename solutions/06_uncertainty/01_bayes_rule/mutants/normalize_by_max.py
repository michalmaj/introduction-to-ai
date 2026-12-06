"""Mutant: normalize divides by the largest value instead of the sum.

Violated requirement: normalized values sum to 1.
Common mistake in the lesson: "Dividing by the largest value".
"""

CAUGHT_BY = ("test_normalize_examples",)


# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

P_WATER: float | None = 0.200
P_READING: float | None = 0.260
P_WATER_GIVEN_READING: float | None = 0.692
P_WATER_GIVEN_NO_READING: float | None = 0.027

AFTER_ONE_ALARM: float | None = 0.308
AFTER_TWO_ALARMS: float | None = 0.640
AFTER_ALARM_AND_SILENCE: float | None = 0.100


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def normalize(dist: dict) -> dict:
    """A new dict with the same keys and every value divided by the sum of the values."""
    top = max(dist.values())
    if top == 0:
        raise ValueError("cannot normalize: every value is 0")
    return {key: value / top for key, value in dist.items()}


def posterior(prior: dict, likelihood: dict, observation) -> dict:
    """Bayes' rule: P(h | observation) for every hypothesis h of the prior."""
    return normalize({h: prior[h] * likelihood[h][observation] for h in prior})


def update_all(prior: dict, likelihood: dict, observations: list) -> dict:
    """The distribution after all observations, applying Bayes' rule one reading at a time."""
    belief = dict(prior)
    for observation in observations:
        belief = posterior(belief, likelihood, observation)
    return belief
