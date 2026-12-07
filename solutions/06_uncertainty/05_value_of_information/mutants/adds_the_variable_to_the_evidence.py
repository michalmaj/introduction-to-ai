"""Mutant: value_of_information writes each value of the variable into the evidence it
was given.

Violated requirement: the evidence is not changed; the caller (and best_test, for the
next test) still needs it as it was.
Common mistake in the lesson: "Changing the evidence".
"""

CAUGHT_BY = ("test_functions_do_not_change_the_evidence",)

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
    later = 0.0
    for value, p in ask(network, variable, evidence).items():
        if p > 0:
            evidence[variable] = value
            later += p * decide(evidence)[1]
    return later - now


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
