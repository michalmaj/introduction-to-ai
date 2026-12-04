import random

import pytest

from introai.logic.cnf import (
    clauses_formula,
    cnf_clause_list,
    cnf_steps,
    negate,
    show_clause,
    to_cnf,
)
from introai.logic.formula import And, Not, Or, Symbol, equivalent, parse, random_formula


def is_clause_form(formula) -> bool:
    def literal(f):
        return isinstance(f, Symbol) or (
            type(f).__name__ == "Not" and isinstance(f.operand, Symbol)
        )

    def clause(f):
        return literal(f) or (isinstance(f, Or) and all(literal(op) for op in f.operands))

    return clause(formula) or (
        isinstance(formula, And) and all(clause(op) for op in formula.operands)
    )


def test_negate_flips_the_sign():
    assert negate("W12") == "~W12"
    assert negate("~W12") == "W12"


def test_to_cnf_of_the_worked_moisture_rule():
    assert to_cnf(parse("D11 <=> (W12 | W21)")) == {
        frozenset({"~D11", "W12", "W21"}),
        frozenset({"~W12", "D11"}),
        frozenset({"~W21", "D11"}),
    }


def test_to_cnf_of_the_exercise_needs_distribution():
    assert to_cnf(parse("(P => Q) <=> R")) == {
        frozenset({"P", "R"}),
        frozenset({"~P", "Q", "~R"}),
        frozenset({"~Q", "R"}),
    }


def test_to_cnf_is_equivalent_and_has_no_tautologies():
    rng = random.Random(5)
    for _ in range(200):
        f = random_formula(["A", "B", "C", "D"], 3, rng)
        clauses = to_cnf(f)
        assert all(not any(negate(lit) in c for lit in c) for c in clauses)
        if clauses:
            assert equivalent(clauses_formula(clauses), f), f
        else:  # only tautological clauses: the formula is valid
            a = Symbol("A")
            assert equivalent(Or(a, Not(a)), Or(f, And(a, Not(a)))), f


def test_cnf_steps_name_the_four_steps_and_keep_the_meaning():
    f = parse("D11 <=> (W12 | W21)")
    steps = cnf_steps(f)
    assert [name for name, _ in steps] == ["iff", "implies", "not", "distribute"]
    for _, g in steps:
        assert equivalent(g, f)
    assert is_clause_form(steps[-1][1])
    assert set(cnf_clause_list(f)) == to_cnf(f)


def test_cnf_clause_list_keeps_the_order_of_the_last_step():
    assert cnf_clause_list(parse("D11 <=> (W12 | W21)")) == [
        frozenset({"~D11", "W12", "W21"}),
        frozenset({"~W12", "D11"}),
        frozenset({"~W21", "D11"}),
    ]


def test_cnf_steps_on_random_formulas_end_in_clause_form():
    rng = random.Random(8)
    for _ in range(100):
        f = random_formula(["A", "B", "C"], 3, rng)
        last = cnf_steps(f)[-1][1]
        assert is_clause_form(last), f
        assert set(cnf_clause_list(f)) == to_cnf(f)


def test_show_clause_sorts_by_symbol_and_writes_the_empty_clause():
    assert show_clause(frozenset({"W21", "~D11", "W12"})) == "¬D11 ∨ W12 ∨ W21"
    assert show_clause(frozenset()) == "□"


def test_clauses_formula_rejects_the_empty_clause_set_gracefully():
    with pytest.raises(ValueError):
        clauses_formula(set())
