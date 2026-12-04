import itertools
import random

from introai.logic.cnf import to_cnf
from introai.logic.examples import (
    LOGIC_EXAMPLES,
    LOGIC_EXERCISES,
    cnf_exercise,
    cnf_worked,
    resolution_exercise,
    resolution_worked,
)
from introai.logic.formula import Not, conjoin, parse, random_formula
from introai.logic.hall import HALLS_DIR, FloodedHall, water
from introai.logic.reference import (
    _frontier,
    describe_cell,
    dpll,
    dpll_entails,
    explore,
    pl_resolution,
    random_3sat,
    refutation,
    resolution_stats,
    resolve,
    walksat,
)


def clause(*literals):
    return frozenset(literals)


def satisfied(clauses, model):
    return all(
        any(model.get(lit.lstrip("~")) == (not lit.startswith("~")) for lit in c) for c in clauses
    )


# --- resolve ----------------------------------------------------------------------------


def test_resolve_one_pair():
    assert resolve(clause("~D11", "W12", "W21"), clause("D11")) == {clause("W12", "W21")}
    assert resolve(clause("W21"), clause("~W21")) == {frozenset()}


def test_resolve_drops_tautologies_from_two_pairs():
    # each resolvent keeps one complementary pair, so both are tautologies
    assert resolve(clause("A", "B"), clause("~A", "~B")) == set()


def test_resolve_without_complementary_literals():
    assert resolve(clause("A", "B"), clause("A", "~C")) == set()


def test_resolve_works_in_both_directions():
    assert resolve(clause("A", "~B"), clause("B", "C")) == {clause("A", "C")}
    assert resolve(clause("B", "C"), clause("A", "~B")) == {clause("A", "C")}


# --- pl_resolution -----------------------------------------------------------------------


def test_pl_resolution_on_hand_cases():
    assert pl_resolution(parse("~D11 & (D11 <=> (W12 | W21))"), parse("~W21"))
    assert not pl_resolution(parse("D11 & (D11 <=> (W12 | W21))"), parse("W21"))
    assert pl_resolution(parse("P & ~P"), parse("Q"))  # an unsatisfiable KB entails everything
    assert not pl_resolution(parse("P"), parse("Q"))  # the query's symbol is not in the KB
    assert pl_resolution(parse("P"), parse("Q | ~Q"))  # a valid query


def test_pl_resolution_agrees_with_dpll_on_random_formulas():
    rng = random.Random(11)
    for _ in range(200):
        kb = random_formula(["A", "B", "C", "D"], 2, rng)
        query = random_formula(["A", "B", "C"], 2, rng)
        assert pl_resolution(kb, query) == dpll_entails(kb, query), (kb, query)


def test_resolution_stats_on_the_robot_questions():
    hall = FloodedHall.from_file(HALLS_DIR / "flooded_4x4.txt")
    run = explore(hall, describe_cell, dpll_entails)
    visited, sentences, found = [hall.start], [], []
    sentences.extend(describe_cell(hall, hall.start, hall.is_damp(hall.start)))
    for step in run.visited[1:5]:
        kb = conjoin(sentences)
        for cell in _frontier(hall, visited):
            stats = resolution_stats(kb, Not(water(cell)))
            found.append((len(visited), cell, stats.answer, stats.clauses))
            if stats.answer:
                break
        visited.append(step)
        sentences.extend(describe_cell(hall, step, hall.is_damp(step)))
    unsafe = [(n, c, k) for n, c, a, k in found if not a]
    assert unsafe == [(3, (1, 4), 145), (4, (1, 4), 302)]
    assert all(k <= 100 for _, _, a, k in found if a)


def test_resolution_stats_stops_at_the_cap():
    hall = FloodedHall.from_file(HALLS_DIR / "flooded_4x4.txt")
    run = explore(hall, describe_cell, dpll_entails)
    sentences = []
    for cell in run.visited[:4]:
        sentences.extend(describe_cell(hall, cell, hall.is_damp(cell)))
    full = resolution_stats(conjoin(sentences), Not(water((1, 4))))
    assert (full.answer, full.clauses) == (False, 302)
    capped = resolution_stats(conjoin(sentences), Not(water((1, 4))), max_clauses=200)
    assert capped.answer is None and capped.clauses > 200


def test_refutation_of_the_worked_example():
    example = resolution_worked()
    steps = refutation(example.clauses)
    assert [(s.left, s.right, s.resolvent) for s in steps] == [
        (4, 5, clause("D11")),
        (1, 6, frozenset()),
    ]


def test_refutation_of_the_exercise_has_four_valid_steps():
    example = resolution_exercise()
    assert len(example.clauses) == 13
    steps = refutation(example.clauses)
    assert len(steps) == 4
    known = list(example.clauses)
    for number, step in enumerate(steps, start=len(known) + 1):
        assert step.number == number
        assert step.resolvent in resolve(known[step.left - 1], known[step.right - 1])
        known.append(step.resolvent)
    assert known[-1] == frozenset()


def test_resolution_examples_are_registered():
    for name in ["cnf_worked", "cnf_exercise", "resolution_worked", "resolution_exercise"]:
        assert name in LOGIC_EXAMPLES
    assert {"cnf_exercise", "resolution_exercise"} <= LOGIC_EXERCISES
    assert cnf_worked().formula == parse("D11 <=> (W12 | W21)")
    assert to_cnf(cnf_exercise().formula) == {
        clause("P", "R"),
        clause("~P", "Q", "~R"),
        clause("~Q", "R"),
    }


def test_the_resolution_exercise_proves_the_water_of_lesson_5_1():
    example = resolution_exercise()
    assert example.query == parse("W13")
    assert pl_resolution(example.kb, example.query)
    assert example.clauses[-1] == clause("~W13")


# --- DPLL, WalkSAT and random 3-SAT ------------------------------------------------------


def brute_force(clauses):
    names = sorted({lit.lstrip("~") for c in clauses for lit in c})
    for values in itertools.product([False, True], repeat=len(names)):
        if satisfied(clauses, dict(zip(names, values))):
            return True
    return False


def test_random_3sat_has_three_distinct_symbols_per_clause():
    clauses = random_3sat(10, 40, random.Random(1))
    assert len(clauses) == 40
    for c in clauses:
        assert len({lit.lstrip("~") for lit in c}) == 3
        assert all(lit.lstrip("~") in {f"X{i}" for i in range(1, 11)} for lit in c)


def test_dpll_agrees_with_brute_force_and_returns_a_model():
    rng = random.Random(2)
    for _ in range(60):
        clauses = random_3sat(12, rng.randint(30, 70), rng)
        model, calls = dpll(clauses)
        assert calls >= 1
        assert (model is not None) == brute_force(clauses)
        if model is not None:
            assert satisfied(clauses, model)


def test_dpll_on_clauses_with_the_empty_clause():
    assert dpll([frozenset()])[0] is None
    assert dpll([])[0] == {}


def test_walksat_returns_a_model_or_gives_up():
    rng = random.Random(3)
    solved = 0
    for _ in range(30):
        clauses = random_3sat(20, 60, rng)
        model, flips = walksat(clauses, rng=random.Random(4))
        if model is not None:
            solved += 1
            assert satisfied(clauses, model)
    assert solved == 30
    unsat = [clause("A"), clause("~A")]
    model, flips = walksat(unsat, max_flips=50, rng=random.Random(5))
    assert model is None and flips == 50
