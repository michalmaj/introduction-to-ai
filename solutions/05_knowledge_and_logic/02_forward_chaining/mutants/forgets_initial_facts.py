"""Mutant: the result lists only the derived facts, not the initial ones.

Violated requirement: the result lists every known fact, the initial ones too.
Common mistake in the lesson: "Forgetting the initial facts".
"""

from collections import deque

from introai.logic.rules import Rule

CAUGHT_BY = ("test_forward_chain_examples",)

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
    return [f for f in known if f not in facts]


def fc_entails(rules: list[Rule], facts: list[str], query: str) -> bool:
    """Does forward chaining from facts reach query?"""
    count = [len(rule.premises) for rule in rules]
    known: set[str] = set()
    agenda = deque(facts)
    while agenda:
        fact = agenda.popleft()
        if fact == query:
            return True
        if fact in known:
            continue
        known.add(fact)
        for k, rule in enumerate(rules):
            if fact in rule.premises:
                count[k] -= 1
                if count[k] == 0:
                    agenda.append(rule.conclusion)
    return False
