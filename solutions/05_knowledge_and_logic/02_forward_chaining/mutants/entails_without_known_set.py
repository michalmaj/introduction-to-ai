"""Mutant: fc_entails processes a fact taken from the agenda again; rules fire whenever all
their premises are known, so a cycle of rules refills the agenda for ever.

Violated requirement: a fact that is already known is skipped, in fc_entails as in
forward_chain.
Common mistake in the lesson: "No memory of known facts".
"""

from collections import deque

from introai.logic.rules import Rule

CAUGHT_BY = ("test_cyclic_rules_terminate",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

ORDER: list[str] | None = ["a", "b", "d", "c", "e", "f", "g"]

COUNTS: list[int] | None = [0, 0, 0, 0, 1, 0, 0]


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def forward_chain(rules: list[Rule], facts: list[str]) -> list[str]:
    """Every fact known at the end, in the order it is taken from the agenda for the first time."""
    count = [len(rule.premises) for rule in rules]
    known: list[str] = []
    agenda = deque(facts)
    while agenda:
        fact = agenda.popleft()
        if fact in known:
            continue
        known.append(fact)
        for k, rule in enumerate(rules):
            if fact in rule.premises:
                count[k] -= 1
                if count[k] == 0:
                    agenda.append(rule.conclusion)
    return known


def fc_entails(rules: list[Rule], facts: list[str], query: str) -> bool:
    """Does forward chaining from facts reach query?"""
    known: list[str] = []
    agenda = deque(facts)
    while agenda:
        fact = agenda.popleft()
        if fact == query:
            return True
        if fact not in known:
            known.append(fact)
        for rule in rules:
            if fact in rule.premises and all(p in known for p in rule.premises):
                agenda.append(rule.conclusion)
    return False
