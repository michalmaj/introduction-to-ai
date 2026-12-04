"""Alternative: evaluate written with a match statement."""

import itertools

from introai.logic.formula import And, Iff, Implies, Not, Or, Symbol, symbols
from introai.logic.hall import FloodedHall, damp, water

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
    match formula:
        case Symbol(name=name):
            return model[name]
        case Not(operand=operand):
            return not evaluate(operand, model)
        case And(operands=operands):
            return all(evaluate(op, model) for op in operands)
        case Or(operands=operands):
            return any(evaluate(op, model) for op in operands)
        case Implies(antecedent=a, consequent=b):
            return not evaluate(a, model) or evaluate(b, model)
        case Iff(left=a, right=b):
            return evaluate(a, model) == evaluate(b, model)
    raise TypeError(f"not a formula: {formula!r}")


def describe_cell(hall: FloodedHall, cell: tuple[int, int], is_damp: bool) -> list:
    """The sentences the robot tells its knowledge base after visiting cell."""
    around = [water(n) for n in hall.neighbours(cell)]
    rule = Iff(damp(cell), Or(*around) if len(around) > 1 else around[0])
    percept = damp(cell) if is_damp else Not(damp(cell))
    return [Not(water(cell)), rule, percept]


def tt_entails(kb, query) -> bool:
    """True when query is true in every model of kb (entailment by model checking)."""
    names = sorted(symbols(kb) | symbols(query))
    for values in itertools.product([False, True], repeat=len(names)):
        model = dict(zip(names, values))
        if evaluate(kb, model) and not evaluate(query, model):
            return False
    return True
