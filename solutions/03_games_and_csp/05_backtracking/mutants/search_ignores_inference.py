"""Mutant: the search checks for a wipeout but continues with the old domains.

Violated requirement: after forward checking the search continues with the pruned domains.
Common mistake in the lesson: "Forward checking whose result is thrown away".
"""

from introai.csp import CSP

CAUGHT_BY = ("test_backtracking_needs_few_checks",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

MRV_CHOICE: str | None = "LD"

DOMAINS_AFTER_FC: dict[str, set[str]] | None = {
    "KP": {"green"},
    "OP": {"red", "green"},
    "SL": {"red"},
    "WP": {"red", "green"},
}


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def select_unassigned_variable(csp: CSP, assignment: dict, domains: dict):
    """MRV: the unassigned variable with the fewest values left in ``domains``."""

    def key(var):
        unassigned = sum(1 for other in csp.neighbours(var) if other not in assignment)
        return len(domains[var]), -unassigned

    # min keeps the first of equal keys, so remaining ties go to csp.variables order
    return min((var for var in csp.variables if var not in assignment), key=key)


def order_domain_values(csp: CSP, var, assignment: dict, domains: dict) -> list:
    """LCV: the values of ``var`` from ``domains[var]``, the least constraining first."""

    def ruled_out(value) -> int:
        return sum(
            1
            for other in csp.neighbours(var)
            if other not in assignment
            for y in domains[other]
            if not csp.satisfies(var, value, other, y)
        )

    return sorted(domains[var], key=ruled_out)


def forward_check(csp: CSP, var, value, assignment: dict, domains: dict) -> dict | None:
    """Remove the values of unassigned neighbours of ``var`` that conflict with ``var = value``."""
    new = dict(domains)
    new[var] = (value,)
    for other in csp.neighbours(var):
        if other in assignment:
            continue
        kept = tuple(y for y in domains[other] if csp.satisfies(var, value, other, y))
        if not kept:
            return None
        new[other] = kept
    return new


def backtracking_search(csp: CSP) -> dict | None:
    """A solution of ``csp`` (a complete, consistent assignment) or None if there is none."""

    def backtrack(assignment: dict, domains: dict) -> dict | None:
        if len(assignment) == len(csp.variables):
            return dict(assignment)
        var = select_unassigned_variable(csp, assignment, domains)
        for value in order_domain_values(csp, var, assignment, domains):
            if not csp.consistent(var, value, assignment):
                continue
            assignment[var] = value
            new = forward_check(csp, var, value, assignment, domains)
            if new is not None:
                result = backtrack(assignment, domains)
                if result is not None:
                    return result
            del assignment[var]
        return None

    return backtrack({}, dict(csp.domains))
