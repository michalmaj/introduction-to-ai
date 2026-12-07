"""Alternative: best_test takes max over the unknown tests; max keeps the first of equal
elements, so the tie rule holds.
"""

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
            later += p * decide({**evidence, variable: value})[1]
    return later - now


def best_test(network, evidence: dict, tests: dict, ask, decide) -> tuple[str, float] | None:
    """The test with the largest VPI − cost, if it is above 0; the first one on a tie."""
    nets = [
        (name, value_of_information(network, evidence, variable, ask, decide) - cost)
        for name, (variable, cost) in tests.items()
        if variable not in evidence
    ]
    if not nets:
        return None
    best = max(nets, key=lambda pair: pair[1])
    return best if best[1] > 0 else None
