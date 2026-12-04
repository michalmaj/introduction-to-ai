"""Lesson 5.5: an introduction to first-order logic.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: choose how to write four sentences, then most general unifiers by hand.
Part B: implement occurs and unify.

Check your work from the repository root:

    uv run pytest modules/05_knowledge_and_logic/05_first_order_logic
"""

from introai.logic.fol import Compound, Var

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

SENTENCES: dict[int, str | None] = {1: "b", 2: "c", 3: "a", 4: "b"}

MGU: list[dict[str, str] | str | None] = [
    {"x": "Milk", "z": "ColdRoom"},
    {"x": "Robot1", "y": "Zone(Robot1)"},
    "failure",
    "failure",
    {"x": "AisleA", "y": "AisleA", "z": "AisleA"},
    {"x": "z", "y": "z"},
]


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
    if term == var:
        return True
    if isinstance(term, Var) and term in theta:
        return occurs(var, theta[term], theta)
    if isinstance(term, Compound):
        return any(occurs(var, arg, theta) for arg in term.args)
    return False


def unify(x, y, theta: dict) -> dict | None:
    """A most general unifier of x and y that extends theta, or None if there is none.

    x and y are terms or atoms. Do not change theta: return a new dict when you add a
    binding.
    """
    if theta is None:
        return None
    if x == y:
        return theta
    if isinstance(x, Var):
        return unify_var(x, y, theta)
    if isinstance(y, Var):
        return unify_var(y, x, theta)
    if isinstance(x, Compound) and isinstance(y, Compound):
        if x.op != y.op or len(x.args) != len(y.args):
            return None
        for a, b in zip(x.args, y.args):
            theta = unify(a, b, theta)
            if theta is None:
                return None
        return theta
    return None


def unify_var(var: Var, x, theta: dict) -> dict | None:
    """Unify the variable var with x: AIMA's UNIFY-VAR."""
    if var in theta:
        return unify(theta[var], x, theta)
    if isinstance(x, Var) and x in theta:
        return unify(var, theta[x], theta)
    if occurs(var, x, theta):
        return None
    return {**theta, var: x}
