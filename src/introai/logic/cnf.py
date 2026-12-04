"""Conjunctive normal form (lesson 5.4).

A *literal* is a symbol or its negation, written as a string: ``"W12"`` or ``"~W12"``.
A *clause* is a disjunction of literals, kept as a ``frozenset`` of literals; the empty
clause ``frozenset()`` (written □) is false in every model. A formula in *conjunctive
normal form* (CNF) is a conjunction of clauses, kept as a set of clauses.

Every formula can be brought into CNF in four steps:

1. ``iff``: replace α ⇔ β with (α ⇒ β) ∧ (β ⇒ α);
2. ``implies``: replace α ⇒ β with ¬α ∨ β;
3. ``not``: move ¬ inwards (De Morgan's laws), dropping double negations;
4. ``distribute``: distribute ∨ over ∧, so that the formula is a conjunction of clauses.
"""

from __future__ import annotations

import itertools

from introai.logic.formula import And, Iff, Implies, Not, Or, Symbol, conjoin

Clause = frozenset


def negate(literal: str) -> str:
    """The complementary literal: ``"W12"`` ↔ ``"~W12"``."""
    return literal[1:] if literal.startswith("~") else "~" + literal


def _symbol_of(literal: str) -> str:
    return literal.lstrip("~")


def show_clause(clause) -> str:
    """A clause with ¬ and ∨, literals sorted by symbol; the empty clause is □."""
    if not clause:
        return "□"
    ordered = sorted(clause, key=lambda lit: (_symbol_of(lit), lit.startswith("~")))
    return " ∨ ".join("¬" + lit[1:] if lit.startswith("~") else lit for lit in ordered)


def _flat(kind, operands):
    """``kind`` (And or Or) of ``operands`` with nested ``kind`` nodes merged."""
    out = []
    for op in operands:
        out.extend(op.operands if isinstance(op, kind) else [op])
    return out[0] if len(out) == 1 else kind(*out)


def _rebuild(f, step):
    if isinstance(f, Symbol):
        return f
    if isinstance(f, Not):
        return Not(step(f.operand))
    if isinstance(f, (And, Or)):
        return _flat(type(f), [step(op) for op in f.operands])
    if isinstance(f, Implies):
        return Implies(step(f.antecedent), step(f.consequent))
    if isinstance(f, Iff):
        return Iff(step(f.left), step(f.right))
    raise TypeError(f"not a formula: {f!r}")


def _no_iff(f):
    if isinstance(f, Iff):
        left, right = _no_iff(f.left), _no_iff(f.right)
        return And(Implies(left, right), Implies(right, left))
    return _rebuild(f, _no_iff)


def _no_implies(f):
    if isinstance(f, Implies):
        return _flat(Or, [Not(_no_implies(f.antecedent)), _no_implies(f.consequent)])
    return _rebuild(f, _no_implies)


def _not_inwards(f):
    if isinstance(f, Not):
        inner = f.operand
        if isinstance(inner, Symbol):
            return f
        if isinstance(inner, Not):
            return _not_inwards(inner.operand)
        if isinstance(inner, And):
            return _flat(Or, [_not_inwards(Not(op)) for op in inner.operands])
        if isinstance(inner, Or):
            return _flat(And, [_not_inwards(Not(op)) for op in inner.operands])
        raise ValueError("remove ⇔ and ⇒ before moving ¬ inwards")
    return _rebuild(f, _not_inwards)


def _conjuncts(f) -> list:
    return list(f.operands) if isinstance(f, And) else [f]


def _distribute(f):
    if isinstance(f, And):
        return _flat(And, [_distribute(op) for op in f.operands])
    if isinstance(f, Or):
        parts = [_conjuncts(_distribute(op)) for op in f.operands]
        clauses = [_flat(Or, list(combo)) for combo in itertools.product(*parts)]
        return _flat(And, clauses)
    return f


def cnf_steps(formula) -> list[tuple[str, object]]:
    """The formula after each step of the conversion: ``[(name, formula), ...]``."""
    steps = []
    f = _no_iff(formula)
    steps.append(("iff", f))
    f = _no_implies(f)
    steps.append(("implies", f))
    f = _not_inwards(f)
    steps.append(("not", f))
    f = _distribute(f)
    steps.append(("distribute", f))
    return steps


def _literal(f) -> str:
    if isinstance(f, Symbol):
        return f.name
    return "~" + f.operand.name


def cnf_clause_list(formula) -> list[frozenset]:
    """The clauses of the formula's CNF in the order of the last step.

    Repeated clauses are kept once and tautological ones (with A and ¬A) are dropped.
    """
    out: list[frozenset] = []
    for conjunct in _conjuncts(cnf_steps(formula)[-1][1]):
        literals = conjunct.operands if isinstance(conjunct, Or) else [conjunct]
        clause = frozenset(_literal(lit) for lit in literals)
        if any(negate(lit) in clause for lit in clause) or clause in out:
            continue
        out.append(clause)
    return out


def to_cnf(formula) -> set[frozenset]:
    """The CNF of ``formula`` as a set of clauses, without tautological clauses."""
    return set(cnf_clause_list(formula))


def _literal_formula(literal: str):
    return Not(Symbol(literal[1:])) if literal.startswith("~") else Symbol(literal)


def clause_formula(clause):
    """A non-empty clause as a formula (a literal or a disjunction)."""
    if not clause:
        raise ValueError("the empty clause □ has no formula: it is false in every model")
    ordered = sorted(clause, key=lambda lit: (_symbol_of(lit), lit.startswith("~")))
    literals = [_literal_formula(lit) for lit in ordered]
    return literals[0] if len(literals) == 1 else Or(*literals)


def clauses_formula(clauses):
    """A non-empty set of clauses as a formula (a conjunction of clauses)."""
    if not clauses:
        raise ValueError("an empty set of clauses is true in every model and has no formula")
    ordered = sorted(clauses, key=lambda c: (len(c), sorted(c)))
    return conjoin([clause_formula(c) for c in ordered])
