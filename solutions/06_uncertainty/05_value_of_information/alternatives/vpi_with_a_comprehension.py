"""Alternative: value_of_information as one sum over the values of the variable."""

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
    weights = ask(network, variable, evidence)
    later = sum(p * decide({**evidence, variable: x})[1] for x, p in weights.items() if p > 0)
    return later - decide(evidence)[1]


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
