"""Lesson 6.1: conditional probability and Bayes' rule.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: a joint table by hand, then the alarms of a lidar sensor.
Part B: implement normalize, posterior and update_all.

Check your work from the repository root:

    uv run pytest modules/06_uncertainty/01_bayes_rule
"""

# ---------------------------------------------------------------------------------------
# Part A, exercise 1: the joint table of water W and a "wet" reading R in "Your turn".
# Write each probability as a number rounded to three decimal places, e.g. 0.125.
# ---------------------------------------------------------------------------------------

P_WATER: float | None = None  # P(W)
P_READING: float | None = None  # P(R)
P_WATER_GIVEN_READING: float | None = None  # P(W | R)
P_WATER_GIVEN_NO_READING: float | None = None  # P(W | ¬R)

# ---------------------------------------------------------------------------------------
# Part A, exercise 2: the lidar sensor in "Your turn". The probability that the lidar is
# faulty after the readings, rounded to three decimal places.
# ---------------------------------------------------------------------------------------

AFTER_ONE_ALARM: float | None = None  # after: alarm
AFTER_TWO_ALARMS: float | None = None  # after: alarm, alarm
AFTER_ALARM_AND_SILENCE: float | None = None  # after: alarm, silence


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a distribution is a dict {hypothesis: probability}, e.g. {"fault": 0.3, "healthy": 0.7};
#     hypotheses can be any hashable values;
#   - a likelihood (sensor model) is a dict {hypothesis: {reading: P(reading | hypothesis)}},
#     e.g. {"fault": {"alarm": 0.9, "silence": 0.1}, "healthy": {...}}.
# ---------------------------------------------------------------------------------------


def normalize(dist: dict) -> dict:
    """A new dict with the same keys and every value divided by the sum of the values.

    Zeros stay zero. When every value is 0 there is nothing to normalize: raise an
    error (a ValueError, or the ZeroDivisionError of a plain division). Do not change
    the dict you are given.
    """
    raise NotImplementedError(
        "TODO: implement normalize in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def posterior(prior: dict, likelihood: dict, observation) -> dict:
    """Bayes' rule: P(h | observation) for every hypothesis h of the prior.

    Multiply each prior probability by P(observation | h), then normalize.
    """
    raise NotImplementedError(
        "TODO: implement posterior in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def update_all(prior: dict, likelihood: dict, observations: list) -> dict:
    """The distribution after all observations, applying Bayes' rule one reading at a time.

    The posterior after one reading is the prior for the next one. With no observations,
    return the prior's probabilities. Do not change the prior dict you are given.
    """
    raise NotImplementedError(
        "TODO: implement update_all in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
