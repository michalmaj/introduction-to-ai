"""Mutant: carries on when a domain becomes empty and returns domains with an empty one.

Violated requirement: AC-3 returns None as soon as a domain is empty.
Common mistake in the lesson: "An empty domain that nobody notices".
"""

from collections import deque

from introai.csp import CSP

CAUGHT_BY = ("test_ac3_detects_a_wipeout",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

AC3_DOMAINS: dict[str, set[int]] | None = {"A": {1, 2}, "B": {2, 3}, "C": {3, 4}, "D": {3, 4}}


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def revise(csp: CSP, domains: dict, x, y) -> bool:
    """Remove from ``domains[x]`` every value with no supporting value in ``domains[y]``."""
    kept = tuple(vx for vx in domains[x] if any(csp.satisfies(x, vx, y, vy) for vy in domains[y]))
    if len(kept) < len(domains[x]):
        domains[x] = kept
        return True
    return False


def ac3(csp: CSP, domains: dict | None = None, arcs: list | None = None) -> dict | None:
    """Make every arc consistent; return the new domains, or None when a domain empties."""
    domains = dict(csp.domains if domains is None else domains)
    if arcs is None:
        arcs = [(x, y) for x in csp.variables for y in csp.neighbours(x)]
    queue = deque()
    queued = set()
    for arc in arcs:
        if arc not in queued:
            queue.append(arc)
            queued.add(arc)
    while queue:
        x, y = queue.popleft()
        queued.discard((x, y))
        if revise(csp, domains, x, y):
            for z in csp.neighbours(x):
                if z != y and (z, x) not in queued:
                    queue.append((z, x))
                    queued.add((z, x))
    return domains
