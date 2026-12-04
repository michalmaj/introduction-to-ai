"""Alternative: unify with a stack of pairs instead of recursion."""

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

    A stack of pairs still to unify instead of recursion; theta is copied first.
    """
    if theta is None:
        return None
    theta = dict(theta)
    stack = [(x, y)]
    while stack:
        a, b = stack.pop()
        a, b = walk(a, theta), walk(b, theta)
        if a == b:
            continue
        if isinstance(a, Var) or isinstance(b, Var):
            var, other = (a, b) if isinstance(a, Var) else (b, a)
            if occurs(var, other, theta):
                return None
            theta[var] = other
        elif (
            isinstance(a, Compound)
            and isinstance(b, Compound)
            and a.op == b.op
            and len(a.args) == len(b.args)
        ):
            stack.extend(zip(a.args, b.args))
        else:
            return None
    return theta


def walk(term, theta: dict):
    """Follow the bindings of a variable until a term that is not a bound variable."""
    while isinstance(term, Var) and term in theta:
        term = theta[term]
    return term
