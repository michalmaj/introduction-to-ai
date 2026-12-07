"""Mutant: value_of_information returns the expected utility with the information and does
not subtract the expected utility of deciding now.

Violated requirement: VPI is the gain from the information, so it is 0 when the
information changes nothing.
Common mistake in the lesson: "Forgetting the decision without information".
"""

CAUGHT_BY = ("test_value_of_information_examples",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

EU_WITHOUT: float | None = -11.8
BEST_WITHOUT: str | None = "ramp"
EU_WITH: float | None = -6.4
VPI: float | None = 5.4
CHECK_WORTH_6_MIN: bool | None = False


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def value_of_information(network, evidence: dict, variable: str, ask, decide) -> float:
    """VPI = Σ_x P(x | evidence) · EU(best | evidence, x) − EU(best | evidence)."""
    later = 0.0
    for value, p in ask(network, variable, evidence).items():
        if p > 0:
            later += p * decide({**evidence, variable: value})[1]
    return later


def best_test(network, evidence: dict, tests: dict, ask, decide) -> tuple[str, float] | None:
    """The test with the largest VPI − cost, if it is above 0; the first one on a tie."""
    best = None
    for name, (variable, cost) in tests.items():
        if variable in evidence:
            continue
        net = value_of_information(network, evidence, variable, ask, decide) - cost
        if net > 0 and (best is None or net > best[1]):
            best = (name, net)
    return best
