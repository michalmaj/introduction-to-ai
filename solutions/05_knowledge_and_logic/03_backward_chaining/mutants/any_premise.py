"""Mutant: a rule succeeds as soon as one of its premises is proved.

Violated requirement: a rule succeeds only when all of its premises are proved.
Common mistake in the lesson: "One premise is enough".
"""

from collections.abc import Callable

from introai.logic.proof import Proof
from introai.logic.rules import Rule

CAUGHT_BY = ("test_backward_chain_examples",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

QUESTIONS: list[str] | None = ["a", "b", "c"]

WHY: list[str] | None = ["g", "d"]

HOW: list[str] | None = ["g: from f", "  f: from c", "    c: observed"]


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def backward_chain(rules: list[Rule], goal: str, ask: Callable) -> Proof | None:
    """Prove goal from the rules; return its proof, or None if it cannot be proved."""
    concluded = {rule.conclusion for rule in rules}
    answers: dict[str, bool] = {}

    def prove(fact: str, chain: list[str]) -> Proof | None:
        if fact in chain:
            return None
        if fact not in concluded:
            if fact not in answers:
                answers[fact] = bool(ask(fact, chain))
            return Proof(fact) if answers[fact] else None
        for rule in rules:
            if rule.conclusion != fact:
                continue
            for premise in rule.premises:
                proof = prove(premise, chain + [fact])
                if proof is not None:
                    return Proof(fact, rule, (proof,))
        return None

    return prove(goal, [])


def explain(proof: Proof) -> list[str]:
    """How the proof's fact was established, one line per fact, depth first."""
    if proof.rule is None:
        return [f"{proof.fact}: observed"]
    lines = [f"{proof.fact}: from {' and '.join(proof.rule.premises)}"]
    for premise in proof.premises:
        lines += ["  " + line for line in explain(premise)]
    return lines
