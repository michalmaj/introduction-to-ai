"""Lesson 5.4: resolution.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: a formula in conjunctive normal form by hand, then a proof by resolution.
Part B: implement resolve and pl_resolution.

Check your work from the repository root:

    uv run pytest modules/05_knowledge_and_logic/04_resolution
"""

from introai.logic.cnf import negate, to_cnf  # noqa: F401
from introai.logic.formula import And, Not  # noqa: F401

# ---------------------------------------------------------------------------------------
# Part A, exercise 1: (P ⇒ Q) ⇔ R in CNF, section "Your turn" on CNF.
# Write each clause as a set of literals: {"P", "~Q"} means P ∨ ¬Q.
# ---------------------------------------------------------------------------------------

CNF: list[set[str]] | None = None

# ---------------------------------------------------------------------------------------
# Part A, exercise 2: prove W13 by resolution, section "Your turn" on refutation.
# The lesson numbers the clauses 1–13. Each step (i, j, resolvent) resolves clauses i and
# j; the first step's resolvent gets the number 14, the next one 15, and so on, so later
# steps can use it. The last resolvent must be the empty clause, set().
# For example, (1, 2, {"A", "~C"}) would say that clauses 1 and 2 resolve into A ∨ ¬C.
# ---------------------------------------------------------------------------------------

PROOF: list[tuple[int, int, set[str]]] | None = None


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a literal is a string, "W12" or "~W12"; negate(literal) gives the other one;
#   - a clause is a frozenset of literals; frozenset() is the empty clause □;
#   - to_cnf(formula) gives the set of clauses of a formula (introai.logic.cnf);
#   - And(f, g) and Not(f) build formulas (introai.logic.formula).
# ---------------------------------------------------------------------------------------


def resolve(c1: frozenset, c2: frozenset) -> set[frozenset]:
    """All resolvents of the clauses c1 and c2.

    One resolvent for each literal of c1 whose negation is in c2: the other literals of
    both clauses together. Resolvents with a pair like A and ~A may be left out.
    """
    raise NotImplementedError(
        "TODO: implement resolve in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def pl_resolution(kb, query) -> bool:
    """True when kb entails query, proved by resolution (proof by contradiction).

    Start from the clauses of kb ∧ ¬query and resolve every pair of clauses, round after
    round. Return True as soon as the empty clause appears, and False after a round that
    adds no clause that was not there before.
    """
    raise NotImplementedError(
        "TODO: implement pl_resolution in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
