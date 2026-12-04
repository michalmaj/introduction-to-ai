"""Mutant: the search stops only when a round produces no resolvent at all.

Violated requirement: stop after a round that adds no clause that was not there before;
when the query does not follow, the rounds keep producing old resolvents forever.
Common mistake in the lesson: "Waiting for an empty round".
"""

import itertools

from introai.logic.cnf import negate, to_cnf
from introai.logic.formula import And, Not

CAUGHT_BY = ("test_pl_resolution_terminates",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

CNF: list[set[str]] | None = [{"P", "R"}, {"~Q", "R"}, {"~P", "Q", "~R"}]

PROOF: list[tuple[int, int, set[str]]] | None = [
    (4, 13, {"~D12", "W11", "W22"}),
    (3, 14, {"W11", "W22"}),
    (2, 15, {"W11"}),
    (1, 16, set()),
]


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
    resolvents = set()
    for literal in c1:
        if negate(literal) in c2:
            resolvent = (c1 - {literal}) | (c2 - {negate(literal)})
            if not any(negate(other) in resolvent for other in resolvent):
                resolvents.add(frozenset(resolvent))
    return resolvents


def pl_resolution(kb, query) -> bool:
    """True when kb entails query, proved by resolution (proof by contradiction).

    Start from the clauses of kb ∧ ¬query and resolve every pair of clauses, round after
    round. Return True as soon as the empty clause appears, and False after a round that
    adds no clause that was not there before.
    """
    clauses = to_cnf(And(kb, Not(query)))
    while True:
        new = set()
        for c1, c2 in itertools.combinations(list(clauses), 2):
            resolvents = resolve(c1, c2)
            if frozenset() in resolvents:
                return True
            new |= resolvents
        if not new:
            return False
        clauses |= new
