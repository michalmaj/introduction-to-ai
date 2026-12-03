"""Lesson 5.2: rules and forward chaining.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: trace forward chaining by hand.
Part B: implement forward_chain and fc_entails.

Check your work from the repository root:

    uv run pytest modules/05_knowledge_and_logic/02_forward_chaining
"""

from collections import deque

from introai.logic.rules import Rule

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
