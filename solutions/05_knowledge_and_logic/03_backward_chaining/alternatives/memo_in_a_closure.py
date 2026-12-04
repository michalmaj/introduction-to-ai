"""Alternative: the answers are remembered by a small function wrapped around ask."""

from collections.abc import Callable

from introai.logic.proof import Proof
from introai.logic.rules import Rule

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
    remembered: dict[str, bool] = {}

    def ask_once(fact: str, chain: list[str]) -> bool:
        if fact not in remembered:
            remembered[fact] = bool(ask(fact, chain))
        return remembered[fact]

    def prove(fact: str, chain: list[str]) -> Proof | None:
        if fact in chain:
            return None
        if fact not in concluded:
            return Proof(fact) if ask_once(fact, chain) else None
        for rule in rules:
            if rule.conclusion != fact:
                continue
            proofs = []
            for premise in rule.premises:
                proof = prove(premise, chain + [fact])
                if proof is None:
                    break
                proofs.append(proof)
            else:
                return Proof(fact, rule, tuple(proofs))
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
