"""Mutant: update_all multiplies and divides the prior dict it was given, in place.

Violated requirement: update_all does not change its prior.
Common mistake in the lesson: "Changing the prior".
"""

CAUGHT_BY = ("test_update_all_does_not_change_its_input",)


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
    total = sum(dist.values())
    if total == 0:
        raise ValueError("cannot normalize: every value is 0")
    return {key: value / total for key, value in dist.items()}


def posterior(prior: dict, likelihood: dict, observation) -> dict:
    """Bayes' rule: P(h | observation) for every hypothesis h of the prior."""
    return normalize({h: prior[h] * likelihood[h][observation] for h in prior})


def update_all(prior: dict, likelihood: dict, observations: list) -> dict:
    """The distribution after all observations, applying Bayes' rule one reading at a time."""
    belief = prior
    for observation in observations:
        for h in belief:
            belief[h] *= likelihood[h][observation]
        total = sum(belief.values())
        for h in belief:
            belief[h] /= total
    return belief
