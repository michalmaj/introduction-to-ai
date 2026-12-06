"""Lesson 6.2: probabilistic inference and Bayesian networks.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: the probability of one full assignment of the diagnostics network, then a
small network with a common effect.
Part B: implement probability, joint_probability and enumeration_ask.

Check your work from the repository root:

    uv run pytest modules/06_uncertainty/02_bayesian_networks
"""

from introai.probability.network import BayesNet, Node, robot_diagnostics  # noqa: F401

# ---------------------------------------------------------------------------------------
# Part A, exercise 1: P(full assignment) for the diagnostics network in "Your turn".
# Write it with at least three significant digits, e.g. 0.0123.
# ---------------------------------------------------------------------------------------

JOINT: float | None = None

# ---------------------------------------------------------------------------------------
# Part A, exercise 2: the network with a common effect in "Your turn". Round to three
# decimal places, e.g. 0.125.
# ---------------------------------------------------------------------------------------

P_BATTERY_GIVEN_LIGHT: float | None = None  # P(battery_worn | battery_light_red)
P_BATTERY_GIVEN_LIGHT_AND_CHARGER: float | None = None  # ... and charger_fault as well


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - network.variables lists the variable names in topological order (parents first);
#   - network[name] is a Node with .parents (a tuple of names) and .cpt, a dict that maps
#     the parents' values, in the order of .parents, to P(name = True | those values).
#     A node without parents has the single key (), e.g. {(): 0.05};
#   - every variable is True or False; an assignment (or evidence) is a dict
#     {variable name: True or False}.
# ---------------------------------------------------------------------------------------


def probability(network: BayesNet, variable: str, value: bool, assignment: dict) -> float:
    """P(variable = value | the values of its parents in assignment).

    The table stores only P(True); P(False) is 1 minus that. assignment may hold other
    variables too: use only the parents.
    """
    raise NotImplementedError(
        "TODO: implement probability in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def joint_probability(network: BayesNet, assignment: dict) -> float:
    """P(a full assignment): the product of probability(...) over all variables."""
    raise NotImplementedError(
        "TODO: implement joint_probability in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def enumeration_ask(network: BayesNet, query: str, evidence: dict) -> dict:
    """P(query | evidence) as a dict {True: p, False: 1 - p} (ENUMERATION-ASK).

    Sum the product of the network's factors over every value of the hidden variables,
    once with query = True and once with query = False, then normalize. Do not change
    the evidence dict you are given.
    """
    raise NotImplementedError(
        "TODO: implement enumeration_ask in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
