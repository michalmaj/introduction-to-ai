"""Alternative: enumeration_ask sums joint_probability over every completion of the hidden
variables, without the recursion of ENUMERATE-ALL.
"""

import itertools

from introai.probability.network import BayesNet, Node, robot_diagnostics  # noqa: F401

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
    p_true = node.cpt[tuple(assignment[parent] for parent in node.parents)]
    return p_true if value else 1 - p_true


def joint_probability(network: BayesNet, assignment: dict) -> float:
    """P(a full assignment): the product of probability(...) over all variables."""
    result = 1.0
    for variable in network.variables:
        result *= probability(network, variable, assignment[variable], assignment)
    return result


def enumeration_ask(network: BayesNet, query: str, evidence: dict) -> dict:
    """P(query | evidence) as a dict {True: p, False: 1 - p} (ENUMERATION-ASK)."""
    hidden = [v for v in network.variables if v != query and v not in evidence]
    q = {}
    for value in (True, False):
        q[value] = 0.0
        for values in itertools.product((True, False), repeat=len(hidden)):
            assignment = {**evidence, query: value, **dict(zip(hidden, values))}
            q[value] += joint_probability(network, assignment)
    total = q[True] + q[False]
    return {value: q[value] / total for value in q}
