"""Mutant: class_posterior multiplies the probabilities directly, without logarithms.

Violated requirement: with hundreds of symptoms the products underflow to 0, so the
posterior must be computed with logarithms.
Common mistake in the lesson: "Plain products".
"""

CAUGHT_BY = ("test_class_posterior_with_many_symptoms",)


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
    counts: dict = {}
    true_counts: dict = {}
    for symptoms, label in examples:
        if label not in counts:
            counts[label] = 0
            true_counts[label] = {s: 0 for s in names}
        counts[label] += 1
        for s in names:
            if symptoms[s]:
                true_counts[label][s] += 1
    priors = {label: c / len(examples) for label, c in counts.items()}
    likelihoods = {
        label: {s: (true_counts[label][s] + alpha) / (counts[label] + 2 * alpha) for s in names}
        for label in counts
    }
    return priors, likelihoods


def class_posterior(priors: dict, likelihoods: dict, symptoms: dict) -> dict:
    """P(label | symptoms) under the naive assumption, computed with logarithms."""
    products = {}
    for label, prior in priors.items():
        product = prior
        for s, present in symptoms.items():
            p = likelihoods[label][s]
            product *= p if present else 1 - p
        products[label] = product
    total = sum(products.values())
    if total == 0:
        raise ValueError("every label is impossible for these symptoms")
    return {label: v / total for label, v in products.items()}


def classify(priors: dict, likelihoods: dict, symptoms: dict) -> str:
    """The label with the largest posterior; the first one in priors on a tie."""
    posterior = class_posterior(priors, likelihoods, symptoms)
    best = None
    for label in priors:
        if best is None or posterior[label] > posterior[best]:
            best = label
    return best
