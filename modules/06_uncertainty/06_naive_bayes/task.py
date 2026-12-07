"""Lesson 6.6: the naive Bayes classifier.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: learn from ten robots and classify two new ones, by hand.
Part B: implement train, class_posterior and classify.

Check your work from the repository root:

    uv run pytest modules/06_uncertainty/06_naive_bayes
"""

# ---------------------------------------------------------------------------------------
# Part A: the robots in "Your turn", with Laplace smoothing (alpha = 1). Probabilities
# rounded to three decimal places, e.g. 0.125; labels as strings, e.g. "wait".
# ---------------------------------------------------------------------------------------

PRIOR_WAIT: float | None = None  # P(wait)
P_LIGHT_GIVEN_BATTERY: float | None = None  # P(light | replace_battery)
P_HOT_GIVEN_WAIT: float | None = None  # P(hot | wait)
FIRST: str | None = None  # the most likely label of the first new robot
SECOND: str | None = None  # the most likely label of the second new robot


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - an example is a pair (symptoms, label): symptoms is a dict {symptom: True or False},
#     e.g. {"light": True, "hot": False}, and label is a string, e.g. "replace_battery";
#     every example has the same symptom names;
#   - priors is a dict {label: P(label)};
#   - likelihoods is a dict {label: {symptom: P(symptom is True | label)}}.
# ---------------------------------------------------------------------------------------


def train(examples: list, alpha: float = 1.0) -> tuple[dict, dict]:
    """Learn (priors, likelihoods) by counting, with Laplace smoothing.

    P(label) is the share of examples with that label. P(symptom is True | label) is
    (examples of the label with the symptom True + alpha) / (examples of the label +
    2 · alpha). Labels come in the order in which they first appear in the examples.
    With no examples, raise a ValueError. Do not change the examples.
    """
    raise NotImplementedError(
        "TODO: implement train in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def class_posterior(priors: dict, likelihoods: dict, symptoms: dict) -> dict:
    """P(label | symptoms) for every label in priors, assuming the symptoms independent
    given the label.

    Work with logarithms: the score of a label is log P(label) plus, for each symptom,
    log P(symptom | label) if it is True, or log(1 − P(symptom | label)) if it is False.
    With hundreds of symptoms the plain product is too small for a float and becomes 0.
    Turn the scores into probabilities: subtract the largest score, take exp of each, and
    normalize. A factor of 0 (possible when alpha = 0) makes a label impossible: its
    posterior is 0 (check for 0 before math.log, which fails on it). When every label is
    impossible, raise a ValueError. Do not change the arguments.
    """
    raise NotImplementedError(
        "TODO: implement class_posterior in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def classify(priors: dict, likelihoods: dict, symptoms: dict) -> str:
    """The label with the largest posterior; on a tie, the one that comes first in priors."""
    raise NotImplementedError(
        "TODO: implement classify in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
