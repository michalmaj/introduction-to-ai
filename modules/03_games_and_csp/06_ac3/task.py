"""Lesson 3.6: constraint propagation with AC-3.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: run AC-3 by hand on a small problem.
Part B: implement revise() and ac3().

Check your work from the repository root:

    uv run pytest modules/03_games_and_csp/06_ac3
"""

from introai.csp import CSP

# ---------------------------------------------------------------------------------------
# Part A: compute it by hand.
# The problem is in the lesson, section "Your turn".
# ---------------------------------------------------------------------------------------

# The domains after AC-3, for example {"A": {1}, "B": {1}, "C": {1}, "D": {1}}.
AC3_DOMAINS: dict[str, set[int]] | None = None


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - domains are current domains: a dict {variable: tuple of values};
#   - an arc is a pair (x, y) of neighbours; it is consistent when every value of x
#     has a value of y that goes with it: csp.satisfies(x, vx, y, vy);
#   - csp.neighbours(x) lists the variables that share a constraint with x.
# ---------------------------------------------------------------------------------------


def revise(csp: CSP, domains: dict, x, y) -> bool:
    """Remove from ``domains[x]`` every value with no supporting value in ``domains[y]``.

    Change ``domains`` in place and return True if any value was removed.
    """
    raise NotImplementedError(
        "TODO: implement revise in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def ac3(csp: CSP, domains: dict | None = None, arcs: list | None = None) -> dict | None:
    """Make every arc consistent; return the new domains, or None when a domain empties.

    Start from ``domains`` (by default ``csp.domains``) and from the queue ``arcs`` (by
    default every arc (x, y) in both directions). Work on a copy: the dict you were given
    stays unchanged.
    """
    raise NotImplementedError(
        "TODO: implement ac3 in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
