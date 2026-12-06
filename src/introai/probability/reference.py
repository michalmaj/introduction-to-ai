"""Reference implementations for module 6.

- 6.1: ``normalize``, ``posterior``, ``update_all``;
- 6.2: ``probability``, ``joint_probability``, ``enumeration_ask`` (AIMA's
  ENUMERATION-ASK), and sampling: ``prior_sample``, ``rejection_sampling``,
  ``likelihood_weighting``;
- 6.3: ``expected_utility``, ``best_action``, ``repair_utility``.

A distribution is a dict {value: probability}. Lesson ``task.py`` files never import
the function the student writes from here; tests and notebooks do.
"""

from __future__ import annotations

import random
from collections.abc import Hashable, Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from introai.probability.network import BayesNet

if TYPE_CHECKING:
    from introai.probability.decision import Repair

# --- 6.1: Bayes' rule -------------------------------------------------------------------


def normalize(dist: Mapping[Hashable, float]) -> dict:
    """A new dict with the same keys and values divided by their sum."""
    total = sum(dist.values())
    if total == 0:
        raise ValueError("cannot normalize: every value is 0")
    return {key: value / total for key, value in dist.items()}


def posterior(prior: Mapping, likelihood: Mapping, observation: Hashable) -> dict:
    """Bayes' rule: P(h | observation) ∝ P(observation | h) · P(h)."""
    return normalize({h: prior[h] * likelihood[h][observation] for h in prior})


def update_all(prior: Mapping, likelihood: Mapping, observations: Sequence) -> dict:
    """Apply ``posterior`` reading by reading (readings independent given h)."""
    belief = dict(prior)
    for observation in observations:
        belief = posterior(belief, likelihood, observation)
    return belief


# --- 6.2: Bayesian networks -------------------------------------------------------------


def probability(network: BayesNet, variable: str, value: bool, assignment: Mapping) -> float:
    """P(variable = value | its parents' values in ``assignment``)."""
    node = network[variable]
    p_true = node.cpt[tuple(assignment[parent] for parent in node.parents)]
    return p_true if value else 1 - p_true


def joint_probability(network: BayesNet, assignment: Mapping) -> float:
    """P(full assignment): the product of every variable's table entry."""
    result = 1.0
    for variable in network.variables:
        result *= probability(network, variable, assignment[variable], assignment)
    return result


def enumerate_all(network: BayesNet, variables: Sequence[str], assignment: dict) -> float:
    """ENUMERATE-ALL: the sum over the unassigned variables of the product of factors."""
    if not variables:
        return 1.0
    first, rest = variables[0], variables[1:]
    if first in assignment:
        return probability(network, first, assignment[first], assignment) * enumerate_all(
            network, rest, assignment
        )
    total = 0.0
    for value in (True, False):
        extended = {**assignment, first: value}
        total += probability(network, first, value, extended) * enumerate_all(
            network, rest, extended
        )
    return total


def _check_query(network: BayesNet, query: str, evidence: Mapping) -> None:
    if query not in network:
        raise ValueError(f"unknown query variable {query!r}")
    unknown = [v for v in evidence if v not in network]
    if unknown:
        raise ValueError(f"unknown evidence variable {unknown[0]!r}")
    if query in evidence:
        raise ValueError(f"the query {query!r} is also in the evidence")


def enumeration_ask(network: BayesNet, query: str, evidence: Mapping) -> dict[bool, float]:
    """ENUMERATION-ASK: P(query | evidence) as {True: p, False: 1 − p}."""
    _check_query(network, query, evidence)
    q = {value: enumerate_all(network, network.variables, {**evidence, query: value})
         for value in (True, False)}  # fmt: skip
    if q[True] + q[False] == 0:
        raise ValueError("the evidence has probability 0")
    return normalize(q)


@dataclass
class Estimate:
    """A sampled estimate of P(query | evidence) and how many samples counted.

    ``distribution`` is None when no sample agreed with the evidence.
    """

    distribution: dict[bool, float] | None
    used: int


def prior_sample(network: BayesNet, rng: random.Random) -> dict[str, bool]:
    """PRIOR-SAMPLE: draw every variable in topological order from its table."""
    sample: dict[str, bool] = {}
    for variable in network.variables:
        sample[variable] = rng.random() < probability(network, variable, True, sample)
    return sample


def rejection_sampling(
    network: BayesNet, query: str, evidence: Mapping, n: int, rng: random.Random
) -> Estimate:
    """REJECTION-SAMPLING: keep the prior samples that agree with the evidence."""
    _check_query(network, query, evidence)
    counts = {True: 0, False: 0}
    for _ in range(n):
        sample = prior_sample(network, rng)
        if all(sample[v] == value for v, value in evidence.items()):
            counts[sample[query]] += 1
    used = counts[True] + counts[False]
    return Estimate(normalize(counts) if used else None, used)


def likelihood_weighting(
    network: BayesNet, query: str, evidence: Mapping, n: int, rng: random.Random
) -> Estimate:
    """LIKELIHOOD-WEIGHTING: fix the evidence, weight each sample by P(evidence | parents)."""
    _check_query(network, query, evidence)
    weights = {True: 0.0, False: 0.0}
    used = 0
    for _ in range(n):
        sample: dict[str, bool] = {}
        weight = 1.0
        for variable in network.variables:
            if variable in evidence:
                sample[variable] = evidence[variable]
                weight *= probability(network, variable, evidence[variable], sample)
            else:
                sample[variable] = rng.random() < probability(network, variable, True, sample)
        if weight > 0:
            weights[sample[query]] += weight
            used += 1
    return Estimate(normalize(weights) if used else None, used)


# --- 6.3: decisions ---------------------------------------------------------------------


def expected_utility(distribution: Mapping, utility: Mapping) -> float:
    """EU = Σ P(s) · U(s) over the states of ``distribution``."""
    return sum(p * utility[state] for state, p in distribution.items())


def best_action(distribution: Mapping, utilities: Mapping) -> tuple:
    """The action with the highest expected utility, and that utility.

    ``utilities`` maps each action to its utility table. On a tie, the action that
    comes first in ``utilities`` wins.
    """
    best = None
    for action, table in utilities.items():
        value = expected_utility(distribution, table)
        if best is None or value > best[1]:
            best = (action, value)
    if best is None:
        raise ValueError("there are no actions to choose from")
    return best


def repair_utility(repair: Repair, faults: frozenset, downtime: float) -> float:
    """−cost, and −downtime once more if any fault remains after the repair."""
    left = faults - repair.fixes
    return -repair.cost - (downtime if left else 0)
