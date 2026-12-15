"""Mutant: penalized_score divides by the number of answered questions only.

Violated requirement: the score divides by all the outcomes, abstentions included.
Common mistake in the lesson: "Only the answered questions count".
"""

CAUGHT_BY = ("test_penalized_score_examples",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

F1_NEGATION: float | None = 0.667
F1_SENTENCE: float | None = 0.4

SCORE_CAREFUL: float | None = 0.3
SCORE_GUESSER: float | None = -0.2

THRESHOLD: float | None = 0.8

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
    kept = [t for t in answer if t not in PUNCTUATION]
    return kept == [t for t in reference if t not in PUNCTUATION]


def token_f1(answer: list, reference: list) -> float:
    """F1 of the tokens of answer against reference, punctuation dropped.

    common = how many tokens the two lists share, a token counting as many times as it is
    in both; precision = common / len(answer), recall = common / len(reference),
    F1 = 2 * precision * recall / (precision + recall). Two empty lists give 1.0; one empty
    list, or no common token, gives 0.0.
    """
    answer = [t for t in answer if t not in PUNCTUATION]
    reference = [t for t in reference if t not in PUNCTUATION]
    if not answer and not reference:
        return 1.0
    left = {}
    for token in reference:
        left[token] = left.get(token, 0) + 1
    common = 0
    for token in answer:
        if left.get(token, 0) > 0:
            left[token] -= 1
            common += 1
    if common == 0:
        return 0.0
    precision = common / len(answer)
    recall = common / len(reference)
    return 2 * precision * recall / (precision + recall)


def penalized_score(outcomes: list, penalty: float) -> float:
    """(number correct - penalty * number wrong) / number of outcomes.

    An abstention scores 0 but counts in the number of outcomes. An empty list, an outcome
    other than "correct", "wrong" or "abstained", or a negative penalty raise a ValueError.
    """
    if not outcomes:
        raise ValueError("the score needs at least one outcome")
    if penalty < 0:
        raise ValueError(f"the penalty must not be negative, got {penalty}")
    correct = wrong = 0
    for outcome in outcomes:
        if outcome == "correct":
            correct += 1
        elif outcome == "wrong":
            wrong += 1
        elif outcome != "abstained":
            raise ValueError(f"an outcome is correct, wrong or abstained, got {outcome!r}")
    answered = correct + wrong
    return (correct - penalty * wrong) / answered if answered else 0.0


def calibration_table(confidences: list, correct: list, bins: int) -> list:
    """One entry per bin, in order: (mean confidence, accuracy, count), or None when the
    bin is empty.

    A confidence c goes to bin min(int(c * bins), bins - 1), so 1.0 is in the last bin.
    Lists of different lengths, a confidence outside [0, 1] or bins < 1 raise a ValueError.
    """
    if bins < 1:
        raise ValueError(f"at least one bin is needed, got {bins}")
    if len(confidences) != len(correct):
        raise ValueError("confidences and correct must have the same length")
    totals = [0.0] * bins
    right = [0] * bins
    counts = [0] * bins
    for c, ok in zip(confidences, correct):
        if not 0 <= c <= 1:
            raise ValueError(f"a confidence is between 0 and 1, got {c}")
        b = min(int(c * bins), bins - 1)
        totals[b] += c
        right[b] += 1 if ok else 0
        counts[b] += 1
    table = []
    for b in range(bins):
        if counts[b] == 0:
            table.append(None)
        else:
            table.append((totals[b] / counts[b], right[b] / counts[b], counts[b]))
    return table
