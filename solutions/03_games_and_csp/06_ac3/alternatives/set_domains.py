"""Alternative: AC-3 that keeps every domain as a set.

The tests compare domains as sets, so a correct AC-3 may return sets instead of tuples.
Removing the values without support is then a set difference.
"""

from collections import deque

from introai.csp import CSP

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

AC3_DOMAINS: dict[str, set[int]] | None = {"A": {1, 2}, "B": {2, 3}, "C": {3, 4}, "D": {3, 4}}


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def revise(csp: CSP, domains: dict, x, y) -> bool:
    """Remove from ``domains[x]`` every value with no supporting value in ``domains[y]``."""
    unsupported = {
        vx for vx in domains[x] if not any(csp.satisfies(x, vx, y, vy) for vy in domains[y])
    }
    if unsupported:
        domains[x] = set(domains[x]) - unsupported
        return True
    return False


def ac3(csp: CSP, domains: dict | None = None, arcs: list | None = None) -> dict | None:
    """Make every arc consistent; return the new domains, or None when a domain empties."""
    source = csp.domains if domains is None else domains
    domains = {var: set(values) for var, values in source.items()}
    if arcs is None:
        arcs = [(x, y) for x in csp.variables for y in csp.neighbours(x)]
    queue = deque(dict.fromkeys(arcs))
    while queue:
        x, y = queue.popleft()
        if revise(csp, domains, x, y):
            if not domains[x]:
                return None
            for z in csp.neighbours(x):
                if z != y and (z, x) not in queue:
                    queue.append((z, x))
    return domains
