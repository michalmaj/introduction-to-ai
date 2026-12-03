import random

import pytest

from introai.logic.formula import (
    And,
    Iff,
    Implies,
    Not,
    Or,
    Symbol,
    conjoin,
    equivalent,
    parse,
    random_formula,
    show,
    symbols,
)

P, Q, R = Symbol("P"), Symbol("Q"), Symbol("R")


def test_parse_respects_precedence():
    assert parse("~P & Q | R") == Or(And(Not(P), Q), R)
    assert parse("P | Q & R") == Or(P, And(Q, R))
    assert parse("P & Q => R") == Implies(And(P, Q), R)
    assert parse("P => Q <=> R") == Iff(Implies(P, Q), R)
    assert parse("~~P") == Not(Not(P))


def test_implication_is_right_associative_and_and_is_n_ary():
    assert parse("P => Q => R") == Implies(P, Implies(Q, R))
    assert parse("P & Q & R") == And(P, Q, R)
    assert parse("(P & Q) & R") == And(And(P, Q), R)
    assert parse("P | Q | R") == Or(P, Q, R)


def test_parse_reads_hall_symbols():
    assert parse("D12 <=> (W11 | W13 | W22)") == Iff(
        Symbol("D12"), Or(Symbol("W11"), Symbol("W13"), Symbol("W22"))
    )


@pytest.mark.parametrize("text", ["", "P &", "(P | Q", "P Q", "P => => Q", "P $ Q", "~"])
def test_parse_rejects_bad_input_with_a_message(text):
    with pytest.raises(ValueError, match="formula"):
        parse(text)


def test_and_and_or_need_two_operands():
    with pytest.raises(ValueError):
        And(P)
    with pytest.raises(ValueError):
        Or()


def test_str_round_trips_and_show_uses_symbols():
    rng = random.Random(0)
    for _ in range(300):
        f = random_formula(["P", "Q", "R", "S"], 4, rng)
        assert parse(str(f)) == f
    f = parse("~P & (Q | R) => (P <=> R)")
    assert str(f) == "~P & (Q | R) => (P <=> R)"
    assert show(f) == "¬P ∧ (Q ∨ R) ⇒ (P ⇔ R)"
    assert str(parse("(P => Q) => R")) == "(P => Q) => R"
    assert str(And(And(P, Q), R)) == "(P & Q) & R"


def test_symbols_and_conjoin():
    assert symbols(parse("D12 <=> (W11 | ~W13)")) == {"D12", "W11", "W13"}
    assert conjoin([P]) == P
    assert conjoin([P, Q, R]) == And(P, Q, R)
    with pytest.raises(ValueError):
        conjoin([])


def test_equivalent_compares_truth_tables():
    assert equivalent(parse("P => Q"), parse("~P | Q"))
    assert equivalent(parse("P <=> Q"), parse("(P => Q) & (Q => P)"))
    assert equivalent(parse("~(P & Q)"), parse("~P | ~Q"))
    assert not equivalent(parse("P => Q"), parse("Q => P"))
    assert not equivalent(P, parse("P & Q"))
    assert equivalent(P, parse("P & (Q | ~Q)"))


def test_random_formula_is_reproducible():
    a = random_formula(["A", "B"], 3, random.Random(5))
    assert a == random_formula(["A", "B"], 3, random.Random(5))
    assert symbols(a) <= {"A", "B"}
