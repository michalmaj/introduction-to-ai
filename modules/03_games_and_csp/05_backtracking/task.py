"""Lesson 3.5: backtracking with heuristics and forward checking.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: follow MRV and forward checking by hand on the 3-colour map.
Part B: implement MRV, LCV, forward checking and backtracking search that uses them.

Check your work from the repository root:

    uv run pytest modules/03_games_and_csp/05_backtracking
"""

from introai.csp import CSP

# ---------------------------------------------------------------------------------------
# Part A: compute it by hand.
# The exercise is in the lesson, section "Your turn".
# ---------------------------------------------------------------------------------------

# The voivodeship MRV chooses next (its code), for example "DS".
MRV_CHOICE: str | None = None

# After that voivodeship gets "blue" and forward checking runs: the remaining colours of
# each of its UNASSIGNED neighbours, for example {"DS": {"red", "green"}, ...}.
DOMAINS_AFTER_FC: dict[str, set[str]] | None = None


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - an assignment is a dict {variable: value};
#   - domains are the CURRENT domains: a dict {variable: tuple of values}, which starts as
#     dict(csp.domains) and shrinks as forward checking removes values;
#   - csp.neighbours(var) lists the variables that share a constraint with var, and
#     csp.satisfies(x, vx, y, vy) says whether x = vx and y = vy break no constraint;
#   - csp.consistent(var, value, assignment) checks var = value against the assigned
#     neighbours.
# ---------------------------------------------------------------------------------------


def select_unassigned_variable(csp: CSP, assignment: dict, domains: dict):
    """MRV: the unassigned variable with the fewest values left in ``domains``.

    Ties go to the variable with more UNASSIGNED neighbours (the degree heuristic), and
    remaining ties to the variable that comes first in ``csp.variables``.
    """
    raise NotImplementedError(
        "TODO: implement select_unassigned_variable in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def order_domain_values(csp: CSP, var, assignment: dict, domains: dict) -> list:
    """LCV: the values of ``var`` from ``domains[var]``, the least constraining first.

    A value's cost is how many values it would remove from the current domains of the
    UNASSIGNED neighbours of ``var``. Values with equal cost keep their order in
    ``domains[var]``.
    """
    raise NotImplementedError(
        "TODO: implement order_domain_values in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def forward_check(csp: CSP, var, value, assignment: dict, domains: dict) -> dict | None:
    """Remove the values of unassigned neighbours of ``var`` that conflict with ``var = value``.

    Return NEW domains and leave ``domains`` unchanged; return None as soon as some
    neighbour has no value left.
    """
    raise NotImplementedError(
        "TODO: implement forward_check in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def backtracking_search(csp: CSP) -> dict | None:
    """A solution of ``csp`` (a complete, consistent assignment) or None if there is none.

    Use your three functions above: MRV to choose the variable, LCV to order its values
    and forward checking after each assignment.
    """
    raise NotImplementedError(
        "TODO: implement backtracking_search in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
