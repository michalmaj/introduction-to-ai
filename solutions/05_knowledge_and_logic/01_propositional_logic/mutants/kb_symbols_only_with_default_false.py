"""Mutant: only the knowledge base's symbols are enumerated, and a missing symbol is false.

Violated requirement: a model assigns every symbol of the knowledge base and of the query.
Unlike only_kb_symbols, evaluate does not fail on the missing symbol, so the mistake shows
only in the answer: with KB = P, the query ~Q seems to follow.
Common mistake in the lesson: "Forgetting the query's symbols".
"""

import itertools

from introai.logic.formula import And, Iff, Implies, Not, Or, Symbol, symbols
from introai.logic.hall import FloodedHall, damp, water

CAUGHT_BY = ("test_tt_entails_examples",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

KB_TRUE: list[bool | None] = [False, False, True, False, False, True, False, False]

ENTAILS: dict[str, bool | None] = {"Q <=> ~P": True, "R": False, "~(P & Q)": True}

MODELS: int | None = 4

SAFE: list[tuple[int, int]] | None = [(3, 1), (3, 2)]
WATER: list[tuple[int, int]] | None = [(1, 3)]


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def evaluate(formula, model: dict[str, bool]) -> bool:
    """The truth value of formula in model."""
    if isinstance(formula, Symbol):
        return model.get(formula.name, False)
    if isinstance(formula, Not):
        return not evaluate(formula.operand, model)
    if isinstance(formula, And):
        return all(evaluate(operand, model) for operand in formula.operands)
    if isinstance(formula, Or):
        return any(evaluate(operand, model) for operand in formula.operands)
    if isinstance(formula, Implies):
        return not evaluate(formula.antecedent, model) or evaluate(formula.consequent, model)
    if isinstance(formula, Iff):
        return evaluate(formula.left, model) == evaluate(formula.right, model)
    raise TypeError(f"not a formula: {formula!r}")


def describe_cell(hall: FloodedHall, cell: tuple[int, int], is_damp: bool) -> list:
    """The sentences the robot tells its knowledge base after visiting cell."""
    around = [water(n) for n in hall.neighbours(cell)]
    rule = Iff(damp(cell), Or(*around) if len(around) > 1 else around[0])
    percept = damp(cell) if is_damp else Not(damp(cell))
    return [Not(water(cell)), rule, percept]


def tt_entails(kb, query) -> bool:
    """True when query is true in every model of kb (entailment by model checking)."""
    names = sorted(symbols(kb))
    for values in itertools.product([False, True], repeat=len(names)):
        model = dict(zip(names, values))
        if evaluate(kb, model) and not evaluate(query, model):
            return False
    return True
