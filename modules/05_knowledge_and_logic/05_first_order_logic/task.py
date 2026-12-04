"""Lesson 5.5: an introduction to first-order logic.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: choose how to write four sentences, then most general unifiers by hand.
Part B: implement occurs and unify.

Check your work from the repository root:

    uv run pytest modules/05_knowledge_and_logic/05_first_order_logic
"""

from introai.logic.fol import Compound, Const, Var  # noqa: F401

# ---------------------------------------------------------------------------------------
# Part A, exercise 1: for each statement of "Your turn", the letter of the correct
# sentence: "a", "b" or "c".
# ---------------------------------------------------------------------------------------

SENTENCES: dict[int, str | None] = {1: None, 2: None, 3: None, 4: None}

# ---------------------------------------------------------------------------------------
# Part A, exercise 2: a most general unifier for each of the six pairs, in order.
# Write it as a dict {variable: term}, both as text, e.g. {"x": "Milk", "y": "Zone(Milk)"},
# or the string "failure" when the pair has no unifier.
# ---------------------------------------------------------------------------------------

MGU: list[dict[str, str] | str | None] = [None] * 6


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - Var(name) is a variable (name starts with a lower-case letter), Const(name) a
#     constant, Compound(op, args) an atom or a function term: op is its name and args a
#     tuple of terms (introai.logic.fol). parse_term("Knows(John, x)") builds one;
#   - a substitution θ is a dict {Var: term}. A variable may be bound to another bound
#     variable (x bound to y, y bound to AisleA): follow such chains when you look up.
# ---------------------------------------------------------------------------------------


def occurs(var: Var, term, theta: dict) -> bool:
    """True when var occurs in term, also through the bindings of theta."""
    raise NotImplementedError(
        "TODO: implement occurs in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def unify(x, y, theta: dict) -> dict | None:
    """A most general unifier of x and y that extends theta, or None if there is none.

    x and y are terms or atoms. Do not change theta: return a new dict when you add a
    binding.
    """
    raise NotImplementedError(
        "TODO: implement unify in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
