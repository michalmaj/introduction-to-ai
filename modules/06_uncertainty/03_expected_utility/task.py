"""Lesson 6.3: decisions under uncertainty.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: the risky shortcut by hand.
Part B: implement expected_utility, best_action and repair_utility.

Check your work from the repository root:

    uv run pytest modules/06_uncertainty/03_expected_utility
"""

from introai.probability.decision import Repair  # noqa: F401

# ---------------------------------------------------------------------------------------
# Part A: the risky shortcut in "Your turn". Utilities are minus minutes of driving.
# Round to three decimal places, e.g. -12.5 or 0.125.
# ---------------------------------------------------------------------------------------

EU_SAFE: float | None = None  # the expected utility of the safe route
EU_SHORTCUT: float | None = None  # the expected utility of the shortcut
BEST: str | None = None  # "safe" or "shortcut"
BREAK_EVEN: float | None = None  # P(blocked) at which both routes are equally good


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a distribution is a dict {state: probability};
#   - a utility table is a dict {state: utility}; it may list more states than the
#     distribution has;
#   - utilities is a dict {action: utility table}, in the order the actions are listed;
#   - a repair is Repair(cost, fixes): repair.cost in minutes and repair.fixes, a
#     frozenset of the faults it fixes. A robot's faults are a frozenset of names.
# ---------------------------------------------------------------------------------------


def expected_utility(distribution: dict, utility: dict) -> float:
    """EU = the sum over the states of the distribution of P(state) * utility[state]."""
    raise NotImplementedError(
        "TODO: implement expected_utility in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def best_action(distribution: dict, utilities: dict) -> tuple:
    """The action with the highest expected utility, and that expected utility.

    Return a tuple (action, expected utility). When several actions are equally good,
    return the one that comes first in utilities.
    """
    raise NotImplementedError(
        "TODO: implement best_action in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def repair_utility(repair: Repair, faults: frozenset, downtime: float) -> float:
    """The utility of making repair on a robot with these faults.

    Minus the repair's cost, and minus downtime once more if any fault remains after the
    repair (however many remain).
    """
    raise NotImplementedError(
        "TODO: implement repair_utility in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
