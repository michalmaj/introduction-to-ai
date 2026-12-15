"""Lesson 9.4: evaluating AI answers.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: F1 of two answers, two penalized scores and a threshold, by hand.
Part B: implement exact_match, token_f1, penalized_score and calibration_table.

Check your work from the repository root:

    uv run pytest modules/09_modern_ai/04_evaluating_ai_answers
"""

# ---------------------------------------------------------------------------------------
# Part A: the exercises in "Your turn". Numbers rounded to three decimal places, e.g.
# 0.123; a score may be negative.
# ---------------------------------------------------------------------------------------

F1_NEGATION: float | None = None  # token F1 of the negated answer (exercise 1)
F1_SENTENCE: float | None = None  # token F1 of the answer in a sentence (exercise 1)

SCORE_CAREFUL: float | None = None  # the careful system's score (exercise 2)
SCORE_GUESSER: float | None = None  # the guessing system's score (exercise 2)

THRESHOLD: float | None = None  # the confidence above which answering pays (exercise 3)

# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - an answer and a reference answer are lists of tokens, e.g. ["cold", "room", "."];
#     exact_match and token_f1 drop the tokens in PUNCTUATION first;
#   - an outcome is "correct", "wrong" or "abstained" (the system said "I don't know");
#   - confidences are numbers from 0 to 1, and correct says for each answer whether it
#     was right;
#   - no function changes its arguments.
# ---------------------------------------------------------------------------------------

PUNCTUATION = (".", ",", ":", ";", "!", "?")


def exact_match(answer: list, reference: list) -> bool:
    """True when the two token lists are equal once the punctuation tokens are dropped."""
    raise NotImplementedError(
        "TODO: implement exact_match in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def token_f1(answer: list, reference: list) -> float:
    """F1 of the tokens of answer against reference, punctuation dropped.

    common = how many tokens the two lists share, a token counting as many times as it is
    in both; precision = common / len(answer), recall = common / len(reference),
    F1 = 2 * precision * recall / (precision + recall). Two empty lists give 1.0; one empty
    list, or no common token, gives 0.0.
    """
    raise NotImplementedError(
        "TODO: implement token_f1 in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def penalized_score(outcomes: list, penalty: float) -> float:
    """(number correct - penalty * number wrong) / number of outcomes.

    An abstention scores 0 but counts in the number of outcomes. An empty list, an outcome
    other than "correct", "wrong" or "abstained", or a negative penalty raise a ValueError.
    """
    raise NotImplementedError(
        "TODO: implement penalized_score in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def calibration_table(confidences: list, correct: list, bins: int) -> list:
    """One entry per bin, in order: (mean confidence, accuracy, count), or None when the
    bin is empty.

    A confidence c goes to bin min(int(c * bins), bins - 1), so 1.0 is in the last bin.
    Lists of different lengths, a confidence outside [0, 1] or bins < 1 raise a ValueError.
    """
    raise NotImplementedError(
        "TODO: implement calibration_table in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
