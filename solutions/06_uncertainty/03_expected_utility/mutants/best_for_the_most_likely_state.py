"""Mutant: best_action picks the best action for the most likely state.

Violated requirement: the best action maximizes the expected utility over all states.
Common mistake in the lesson: "Deciding for the most likely state".
"""

from introai.probability.decision import Repair  # noqa: F401

CAUGHT_BY = ("test_best_action_examples",)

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
    likeliest = max(distribution, key=distribution.get)
    action = max(utilities, key=lambda a: utilities[a][likeliest])
    return action, expected_utility(distribution, utilities[action])


def repair_utility(repair: Repair, faults: frozenset, downtime: float) -> float:
    """The utility of making repair on a robot with these faults."""
    left = faults - repair.fixes
    return -repair.cost - (downtime if left else 0)
