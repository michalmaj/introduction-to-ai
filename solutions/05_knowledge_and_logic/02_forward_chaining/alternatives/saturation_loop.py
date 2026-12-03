"""Alternative: forward_chain goes over all rules again and again until nothing new is added
(slower, and in another order, but the same facts).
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
    known = list(dict.fromkeys(facts))
    changed = True
    while changed:
        changed = False
        for rule in rules:
            if rule.conclusion not in known and all(p in known for p in rule.premises):
                known.append(rule.conclusion)
                changed = True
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
