"""Mutant: value_of_information averages the two values of the variable equally.

Violated requirement: each value is weighted by P(variable = value | evidence).
Common mistake in the lesson: "Equal weights".
"""

CAUGHT_BY = ("test_value_of_information_weights_by_the_posterior",)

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
    now = decide(evidence)[1]
    later = [decide({**evidence, variable: value})[1] for value in (True, False)]
    return sum(later) / 2 - now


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
