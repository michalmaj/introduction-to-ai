"""Alternative: explain walks the proof with a stack instead of recursion."""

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
    lines = []
    stack = [(proof, 0)]
    while stack:
        node, depth = stack.pop()
        pad = "  " * depth
        if node.rule is None:
            lines.append(f"{pad}{node.fact}: observed")
        else:
            lines.append(f"{pad}{node.fact}: from {' and '.join(node.rule.premises)}")
            stack.extend((child, depth + 1) for child in reversed(node.premises))
    return lines
