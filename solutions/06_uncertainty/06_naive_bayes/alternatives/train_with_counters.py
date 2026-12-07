"""Alternative: train counts the labels and the symptoms with collections.Counter."""

import math
from collections import Counter

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

PRIOR_WAIT: float | None = 0.400
P_LIGHT_GIVEN_BATTERY: float | None = 0.800
P_HOT_GIVEN_WAIT: float | None = 0.333
FIRST: str | None = "replace_battery"
SECOND: str | None = "reduce_load"


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def train(examples: list, alpha: float = 1.0) -> tuple[dict, dict]:
    """Priors and smoothed likelihoods, counted from the examples."""
    if not examples:
        raise ValueError("there are no examples to learn from")
    names = list(examples[0][0])
    counts = Counter(label for _, label in examples)
    hits = Counter((label, s) for symptoms, label in examples for s in names if symptoms[s])
    priors = {label: n / len(examples) for label, n in counts.items()}
    likelihoods = {
        label: {s: (hits[label, s] + alpha) / (n + 2 * alpha) for s in names}
        for label, n in counts.items()
    }
    return priors, likelihoods


def class_posterior(priors: dict, likelihoods: dict, symptoms: dict) -> dict:
    """P(label | symptoms) under the naive assumption, computed with logarithms."""
    scores = {}
    for label, prior in priors.items():
        factors = [prior]
        for s, present in symptoms.items():
            p = likelihoods[label][s]
            factors.append(p if present else 1 - p)
        if min(factors) <= 0:
            scores[label] = -math.inf
        else:
            scores[label] = sum(math.log(f) for f in factors)
    top = max(scores.values())
    if top == -math.inf:
        raise ValueError("every label is impossible for these symptoms")
    weights = {label: math.exp(score - top) for label, score in scores.items()}
    total = sum(weights.values())
    return {label: w / total for label, w in weights.items()}


def classify(priors: dict, likelihoods: dict, symptoms: dict) -> str:
    """The label with the largest posterior; the first one in priors on a tie."""
    posterior = class_posterior(priors, likelihoods, symptoms)
    best = None
    for label in priors:
        if best is None or posterior[label] > posterior[best]:
            best = label
    return best
