"""Mutant: repair_utility charges the downtime whenever the robot had a fault, fixed or not.

Violated requirement: only the faults that remain after the repair cause downtime.
Common mistake in the lesson: "Downtime despite the repair".
"""

from introai.probability.decision import Repair  # noqa: F401

CAUGHT_BY = ("test_repair_utility_examples",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

EU_SAFE: float | None = -10.0
EU_SHORTCUT: float | None = -10.3
BEST: str | None = "safe"
BREAK_EVEN: float | None = 0.429


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def expected_utility(distribution: dict, utility: dict) -> float:
    """EU = the sum over the states of the distribution of P(state) * utility[state]."""
    return sum(p * utility[state] for state, p in distribution.items())


def best_action(distribution: dict, utilities: dict) -> tuple:
    """The action with the highest expected utility, and that expected utility."""
    best = None
    for action, table in utilities.items():
        value = expected_utility(distribution, table)
        if best is None or value > best[1]:
            best = (action, value)
    return best


def repair_utility(repair: Repair, faults: frozenset, downtime: float) -> float:
    """The utility of making repair on a robot with these faults."""
    return -repair.cost - (downtime if faults else 0)
