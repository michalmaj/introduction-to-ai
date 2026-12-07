"""Reference implementations for module 6.

- 6.1: ``normalize``, ``posterior``, ``update_all``;
- 6.2: ``probability``, ``joint_probability``, ``enumeration_ask`` (AIMA's
  ENUMERATION-ASK), and sampling: ``prior_sample``, ``rejection_sampling``,
  ``likelihood_weighting``;
- 6.3: ``expected_utility``, ``best_action``, ``repair_utility``;
- 6.4: ``predict``, ``update`` (a histogram Bayes filter on a loop corridor);
- 6.5: ``value_of_information``, ``best_test``;
- 6.6: ``train``, ``class_posterior``, ``classify`` (naive Bayes).

A distribution is a dict {value: probability}. Lesson ``task.py`` files never import
the function the student writes from here; tests and notebooks do.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Hashable, Mapping, Sequence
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


# --- 6.4: the Bayes filter --------------------------------------------------------------


def predict(belief: Sequence[float], motion: Mapping[int, float]) -> list[float]:
    """The motion step: new[(i + step) % n] += belief[i] · P(step) on a loop of n cells."""
    n = len(belief)
    new = [0.0] * n
    for i, b in enumerate(belief):
        for step, p in motion.items():
            new[(i + step) % n] += b * p
    return new


def update(belief: Sequence[float], likelihood: Sequence[float]) -> list[float]:
    """The sensor step: belief[i] · P(reading | cell i), normalized."""
    product = [b * lik for b, lik in zip(belief, likelihood, strict=True)]
    total = sum(product)
    if total == 0:
        raise ValueError("the reading is impossible under the belief: every product is 0")
    return [x / total for x in product]


# --- 6.5: the value of information -------------------------------------------------------


def value_of_information(
    network: BayesNet, evidence: Mapping, variable: str, ask: Callable, decide: Callable
) -> float:
    """VPI: Σ_x P(variable = x | evidence) · EU(best decision | evidence, x) − EU(best | evidence).

    ``decide(evidence)`` returns (action, expected utility); ``ask`` has the signature of
    ``enumeration_ask``. Values with probability 0 are skipped.
    """
    if variable in evidence:
        raise ValueError(f"{variable!r} is already known")
    now = decide(evidence)[1]
    later = 0.0
    for value, p in ask(network, variable, evidence).items():
        if p > 0:
            later += p * decide({**evidence, variable: value})[1]
    return later - now


def best_test(
    network: BayesNet, evidence: Mapping, tests: Mapping, ask: Callable, decide: Callable
) -> tuple[str, float] | None:
    """The test with the largest VPI − cost, and that value, if it is above 0; else None.

    ``tests`` maps a name to (variable, cost). Tests of known variables are skipped; on
    a tie, the test that comes first in ``tests`` wins.
    """
    best = None
    for name, (variable, cost) in tests.items():
        if variable in evidence:
            continue
        net = value_of_information(network, evidence, variable, ask, decide) - cost
        if net > 0 and (best is None or net > best[1]):
            best = (name, net)
    return best


# --- 6.6: naive Bayes -------------------------------------------------------------------


def train(examples: Sequence[tuple[Mapping[str, bool], str]], alpha: float = 1.0) -> tuple:
    """Priors {label: share} and likelihoods {label: {symptom: P(true | label)}}.

    P(true | label) = (count of true + alpha) / (count of label + 2 · alpha) (Laplace
    smoothing). Labels come in the order of their first appearance.
    """
    if not examples:
        raise ValueError("there are no examples to learn from")
    names = list(examples[0][0])
    counts: dict[str, int] = {}
    true_counts: dict[str, dict[str, int]] = {}
    for symptoms, label in examples:
        if label not in counts:
            counts[label] = 0
            true_counts[label] = {s: 0 for s in names}
        counts[label] += 1
        for s in names:
            true_counts[label][s] += bool(symptoms[s])
    priors = {label: c / len(examples) for label, c in counts.items()}
    likelihoods = {
        label: {s: (true_counts[label][s] + alpha) / (counts[label] + 2 * alpha) for s in names}
        for label in counts
    }
    return priors, likelihoods


def class_posterior(priors: Mapping, likelihoods: Mapping, symptoms: Mapping) -> dict:
    """P(label | symptoms) under the naive assumption, computed with logarithms.

    An absent symptom contributes 1 − P(true | label). A factor of 0 makes a label
    impossible (posterior 0); when every label is impossible, ValueError.
    """
    logs: dict = {}
    for label, prior in priors.items():
        factors = [prior] + [
            likelihoods[label][s] if present else 1 - likelihoods[label][s]
            for s, present in symptoms.items()
        ]
        logs[label] = -math.inf if min(factors) <= 0 else sum(math.log(f) for f in factors)
    top = max(logs.values())
    if top == -math.inf:
        raise ValueError("every label is impossible for these symptoms")
    weights = {label: math.exp(v - top) for label, v in logs.items()}
    return normalize(weights)


def classify(priors: Mapping, likelihoods: Mapping, symptoms: Mapping) -> str:
    """The label with the largest posterior; on a tie, the first in ``priors``."""
    posterior_ = class_posterior(priors, likelihoods, symptoms)
    return max(posterior_, key=posterior_.__getitem__)
