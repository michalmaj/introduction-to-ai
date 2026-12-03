"""Lesson 5.1: knowledge representation and propositional logic.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: a truth table and entailment by hand, then what the robot knows in a small hall.
Part B: implement evaluate, describe_cell and tt_entails.

Check your work from the repository root:

    uv run pytest modules/05_knowledge_and_logic/01_propositional_logic
"""

from introai.logic.formula import And, Iff, Implies, Not, Or, Symbol, symbols  # noqa: F401
from introai.logic.hall import FloodedHall, damp, water  # noqa: F401

# ---------------------------------------------------------------------------------------
# Part A, exercise 1: the truth table in the lesson, section "Your turn".
# ---------------------------------------------------------------------------------------

# Is KB true in each row? Rows in the order P Q R = 000, 001, 010, …, 111.
KB_TRUE: list[bool | None] = [None] * 8

# Does KB entail each query? True or False.
ENTAILS: dict[str, bool | None] = {"Q <=> ~P": None, "R": None, "~(P & Q)": None}

# ---------------------------------------------------------------------------------------
# Part A, exercise 2: the robot in the 3 × 4 hall of "Your turn".
# Cells are (row, column) tuples, numbered from 1 at the top left.
# ---------------------------------------------------------------------------------------

# How many assignments of water to the frontier cells agree with the percepts?
MODELS: int | None = None

# The frontier cells that surely have no water, and those that surely have water.
SAFE: list[tuple[int, int]] | None = None
WATER: list[tuple[int, int]] | None = None


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a formula is a tree of Symbol, Not, And, Or, Implies and Iff (introai.logic.formula):
#     Symbol.name, Not.operand, And.operands and Or.operands (tuples of two or more),
#     Implies.antecedent and Implies.consequent, Iff.left and Iff.right;
#   - a model is a dict {symbol name: True or False};
#   - symbols(formula) gives the set of symbol names in a formula;
#   - water(cell) and damp(cell) are the symbols W23 and D23 of cell (2, 3), and
#     hall.neighbours(cell) lists the neighbouring cells inside the hall.
# ---------------------------------------------------------------------------------------


def evaluate(formula, model: dict[str, bool]) -> bool:
    """The truth value of formula in model."""
    raise NotImplementedError(
        "TODO: implement evaluate in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def describe_cell(hall: FloodedHall, cell: tuple[int, int], is_damp: bool) -> list:
    """The sentences the robot tells its knowledge base after visiting cell.

    Three sentences: there is no water on cell; the moisture rule for cell (cell is damp
    if and only if water stands on one of its neighbours); and the percept (damp or not).
    """
    raise NotImplementedError(
        "TODO: implement describe_cell in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def tt_entails(kb, query) -> bool:
    """True when query is true in every model of kb (entailment by model checking).

    Enumerate all assignments to the symbols of kb and query; stop at the first model
    of kb in which query is false.
    """
    raise NotImplementedError(
        "TODO: implement tt_entails in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
