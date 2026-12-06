"""Mutant: probability looks up the parents' values in alphabetical order.

Violated requirement: a table row lists the parents' values in the order of node.parents.
Common mistake in the lesson: "Parents in the wrong order".
"""

from introai.probability.network import BayesNet, Node, robot_diagnostics  # noqa: F401

CAUGHT_BY = ("test_probability_examples",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

JOINT: float | None = 0.0166

P_BATTERY_GIVEN_LIGHT: float | None = 0.630
P_BATTERY_GIVEN_LIGHT_AND_CHARGER: float | None = 0.117


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def probability(network: BayesNet, variable: str, value: bool, assignment: dict) -> float:
    """P(variable = value | the values of its parents in assignment)."""
    node = network[variable]
    p_true = node.cpt[tuple(assignment[parent] for parent in sorted(node.parents))]
    return p_true if value else 1 - p_true


def joint_probability(network: BayesNet, assignment: dict) -> float:
    """P(a full assignment): the product of probability(...) over all variables."""
    result = 1.0
    for variable in network.variables:
        result *= probability(network, variable, assignment[variable], assignment)
    return result


def enumerate_all(network: BayesNet, variables: list, assignment: dict) -> float:
    """ENUMERATE-ALL: the sum over the unassigned variables of the product of factors."""
    if not variables:
        return 1.0
    first, rest = variables[0], variables[1:]
    if first in assignment:
        factor = probability(network, first, assignment[first], assignment)
        return factor * enumerate_all(network, rest, assignment)
    total = 0.0
    for value in (True, False):
        extended = {**assignment, first: value}
        total += probability(network, first, value, extended) * enumerate_all(
            network, rest, extended
        )
    return total


def enumeration_ask(network: BayesNet, query: str, evidence: dict) -> dict:
    """P(query | evidence) as a dict {True: p, False: 1 - p} (ENUMERATION-ASK)."""
    q = {}
    for value in (True, False):
        q[value] = enumerate_all(network, network.variables, {**evidence, query: value})
    total = q[True] + q[False]
    return {value: q[value] / total for value in q}
