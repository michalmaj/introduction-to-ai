import random

import pytest

from introai.logic.examples import LOGIC_EXAMPLES, LOGIC_EXERCISES, mgu_exercise, unify_worked
from introai.logic.fol import (
    WAREHOUSE,
    Compound,
    Const,
    FolRule,
    Var,
    constants,
    fol_forward_chain,
    ground_rule_count,
    hall_fol_facts,
    parse_fol_rule,
    parse_term,
    random_term,
    read_fol_rules,
    rename_variables,
    same_up_to_renaming,
    standardize_apart,
    subst,
    variables,
)
from introai.logic.reference import occurs, unify, unify_steps

T = parse_term
x, y, z = Var("x"), Var("y"), Var("z")


def shown(theta):
    return {str(k): str(subst(theta, v)) for k, v in theta.items()}


# --- terms ------------------------------------------------------------------------------


def test_parse_term_reads_variables_constants_and_compounds():
    assert T("x") == x
    assert T("Milk") == Const("Milk")
    assert T("Knows(John, Mother(x))") == Compound(
        "Knows", (Const("John"), Compound("Mother", (x,)))
    )
    for text in ["Knows(John, Mother(x))", "Path(x, y, AisleA)", "Robot1", "z"]:
        assert str(T(text)) == text
        assert T(str(T(text))) == T(text)


@pytest.mark.parametrize(
    "text", ["", "Knows(", "Knows(John,)", "Knows John", "P()", "a(b)", "P(x))"]
)
def test_parse_term_explains_bad_text(text):
    with pytest.raises(ValueError):
        T(text)


def test_names_are_checked():
    with pytest.raises(ValueError):
        Var("X")
    with pytest.raises(ValueError):
        Const("milk")
    with pytest.raises(ValueError):
        Compound("knows", (x,))
    with pytest.raises(ValueError):
        Compound("Knows", ())


def test_subst_follows_chains_and_reports_cycles():
    theta = {x: y, y: z, z: Const("AisleA")}
    assert subst(theta, T("Path(x, y, z)")) == T("Path(AisleA, AisleA, AisleA)")
    assert subst({}, T("P(x)")) == T("P(x)")
    with pytest.raises(ValueError, match="cyclic"):
        subst({x: T("F(x)")}, x)
    with pytest.raises(ValueError, match="cyclic"):
        subst({x: y, y: x}, T("P(x)"))


def test_variables_and_standardize_apart():
    rule = parse_fol_rule("Reachable(a, b) & Door(b, c) => Reachable(a, c)")
    assert variables(rule.conclusion) == {Var("a"), Var("c")}
    renamed = standardize_apart(rule, "7")
    assert renamed.conclusion == T("Reachable(a_7, c_7)")
    assert renamed.premises == (T("Reachable(a_7, b_7)"), T("Door(b_7, c_7)"))


def test_same_up_to_renaming():
    assert same_up_to_renaming(T("P(x, y, x)"), T("P(u, v, u)"))
    assert not same_up_to_renaming(T("P(x, y)"), T("P(u, u)"))
    assert not same_up_to_renaming(T("P(x, x)"), T("P(u, v)"))
    assert not same_up_to_renaming(T("P(x)"), T("P(A)"))
    assert rename_variables(T("P(x, y, x)")) == T("P(v1, v2, v1)")


# --- rules ------------------------------------------------------------------------------


def test_parse_fol_rule_and_facts():
    rule = parse_fol_rule("On(p, s) & ShelfIn(s, z) => Stored(p, z)")
    assert rule == FolRule((T("On(p, s)"), T("ShelfIn(s, z)")), T("Stored(p, z)"))
    assert str(rule) == "On(p, s) & ShelfIn(s, z) => Stored(p, z)"
    with pytest.raises(ValueError, match="conclusion"):
        parse_fol_rule("On(p, s) => Stored(p, z)")  # z is not in a premise
    with pytest.raises(ValueError):
        parse_fol_rule("On(p, s) & => Stored(p, s)")


def test_read_fol_rules_splits_rules_and_facts(tmp_path):
    path = tmp_path / "kb.txt"
    path.write_text("# comment\n\nDoor(a, b) => Door(b, a)\nDoor(Dock, AisleA)\n", encoding="utf-8")
    rules, facts = read_fol_rules(path)
    assert rules == [parse_fol_rule("Door(a, b) => Door(b, a)")]
    assert facts == [T("Door(Dock, AisleA)")]
    path.write_text("Door(a, Dock)\n", encoding="utf-8")
    with pytest.raises(ValueError, match="variable"):
        read_fol_rules(path)


# --- unification --------------------------------------------------------------------------


def test_unify_on_the_textbook_pairs():
    assert shown(unify(T("Knows(John, x)"), T("Knows(John, Jane)"), {})) == {"x": "Jane"}
    assert shown(unify(T("Knows(John, x)"), T("Knows(y, Bill)"), {})) == {"y": "John", "x": "Bill"}
    assert shown(unify(T("Knows(John, x)"), T("Knows(y, Mother(y))"), {})) == {
        "y": "John",
        "x": "Mother(John)",
    }
    assert unify(T("Knows(John, x)"), T("Knows(x, Elizabeth)"), {}) is None
    assert shown(unify(T("Knows(John, x)"), T("Knows(z17, Elizabeth)"), {})) == {
        "z17": "John",
        "x": "Elizabeth",
    }


def test_unify_failures():
    assert unify(T("P(x, x)"), T("P(A, B)"), {}) is None
    assert unify(T("P(x)"), T("Q(x)"), {}) is None
    assert unify(T("P(x)"), T("P(x, y)"), {}) is None
    assert unify(T("A"), T("B"), {}) is None
    assert unify(T("x"), T("F(x)"), {}) is None
    assert unify(T("P(x, y)"), T("P(y, F(x))"), {}) is None  # the occurs check looks through θ


def test_unify_respects_and_keeps_theta():
    theta = {x: Const("A")}
    assert unify(x, Const("B"), theta) is None
    result = unify(y, Const("B"), theta)
    assert result[x] == Const("A") and result[y] == Const("B")
    assert theta == {x: Const("A")}  # not changed
    assert unify(x, Const("A"), theta) == theta
    assert unify(T("P(x)"), T("P(x)"), {}) == {}


def test_occurs_looks_through_theta():
    assert occurs(x, T("F(G(x))"), {})
    assert not occurs(x, T("F(y)"), {})
    assert occurs(x, T("F(y)"), {y: T("G(x)")})
    assert occurs(x, x, {})


def test_unify_steps_record_the_worked_pair():
    steps, theta = unify_steps(T("Knows(John, x)"), T("Knows(y, Mother(y))"))
    assert [(str(s.left), str(s.right), s.action) for s in steps] == [
        ("Knows(John, x)", "Knows(y, Mother(y))", "same"),
        ("John", "y", "bind"),
        ("x", "Mother(y)", "bind"),
    ]
    assert shown(theta) == {"y": "John", "x": "Mother(John)"}
    steps, theta = unify_steps(T("Near(x, Zone(x))"), T("Near(y, y)"))
    assert theta is None and steps[-1].action == "occurs"


def test_random_unification_results_are_most_general_unifiers():
    rng = random.Random(4)
    unified = 0
    for _ in range(300):
        a, b = random_term(rng), random_term(rng)
        theta = unify(a, b, {})
        if theta is None:
            continue
        unified += 1
        assert subst(theta, a) == subst(theta, b)
    assert unified > 30


# --- examples ---------------------------------------------------------------------------


def test_unify_examples_are_registered():
    assert {"unify_worked", "mgu_exercise"} <= set(LOGIC_EXAMPLES)
    assert "mgu_exercise" in LOGIC_EXERCISES
    assert len(unify_worked().pairs) == 4


def test_the_mgu_exercise():
    results = [unify(a, b, {}) for a, b in mgu_exercise().pairs]
    assert [None if r is None else shown(r) for r in results[:4]] == [
        {"x": "Milk", "z": "ColdRoom"},
        {"x": "Robot1", "y": "Zone(Robot1)"},
        None,
        None,
    ]
    assert set(shown(results[4]).values()) == {"AisleA"}
    a, b = mgu_exercise().pairs[5]
    common = subst(results[5], a)
    assert same_up_to_renaming(common, T("Stored(u, u)"))


# --- forward chaining ---------------------------------------------------------------------


def test_forward_chaining_on_the_warehouse():
    rules, facts = read_fol_rules(WAREHOUSE)
    assert (len(rules), len(facts)) == (7, 40)
    chain = fol_forward_chain(rules, facts, unify)
    derived = [f for round_ in chain.rounds for f in round_]
    assert (len(derived), len(chain.rounds)) == (50, 4)  # a fifth round finds nothing
    misplaced = sorted(str(f.args[0]) for f in derived if f.op == "Misplaced")
    assert misplaced == ["Cheese", "Paint"]
    pickable = {str(f.args[0]) for f in derived if f.op == "Pickable"}
    products = {str(f.args[0]) for f in facts if f.op == "On"}
    assert products - pickable == {"Boxes"}
    assert chain.known == facts + derived
    assert chain.unify_calls > 0
    assert len(constants(rules, facts)) == 31
    assert ground_rule_count(rules, constants(rules, facts)) == 64387


def test_forward_chaining_on_the_hall():
    facts = hall_fol_facts(12, 20, [(1, 1), (1, 2), (2, 1)])
    assert sum(f.op == "Adjacent" for f in facts) == 896
    chain = fol_forward_chain([parse_fol_rule("Dry(c) & Adjacent(c, n) => Safe(n)")], facts, unify)
    assert [len(r) for r in chain.rounds] == [6]
    assert {str(f) for f in chain.rounds[0]} == {
        "Safe(C1_2)",
        "Safe(C2_1)",
        "Safe(C1_1)",
        "Safe(C1_3)",
        "Safe(C2_2)",
        "Safe(C3_1)",
    }


def test_function_symbols_need_a_round_limit():
    rules = [parse_fol_rule("Nat(x) => Nat(S(x))")]
    facts = [T("Nat(Zero)")]
    with pytest.raises(ValueError, match="max_rounds"):
        fol_forward_chain(rules, facts, unify)
    chain = fol_forward_chain(rules, facts, unify, max_rounds=3)
    assert [[str(f) for f in r] for r in chain.rounds] == [
        ["Nat(S(Zero))"],
        ["Nat(S(S(Zero)))"],
        ["Nat(S(S(S(Zero))))"],
    ]


def test_forward_chaining_reports_a_variable_left_in_a_fact():
    def bad_unify(a, b, theta):
        return dict(theta)  # "unifies" anything without binding

    rules, facts = read_fol_rules(WAREHOUSE)
    with pytest.raises(ValueError, match="variable"):
        fol_forward_chain(rules, facts, bad_unify)


def test_facts_must_be_ground():
    with pytest.raises(ValueError, match="variable"):
        fol_forward_chain([], [T("Door(a, Dock)")], unify)
