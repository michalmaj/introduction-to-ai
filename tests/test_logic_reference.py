import itertools
import random

from introai.logic.examples import LOGIC_EXAMPLES, LOGIC_EXERCISES
from introai.logic.formula import And, Not, Or, Symbol, conjoin, equivalent, parse, random_formula
from introai.logic.hall import HALLS_DIR, FloodedHall, damp, water
from introai.logic.proof import Proof
from introai.logic.reference import (
    backward_chain,
    describe_cell,
    diagnose,
    dpll_entails,
    evaluate,
    explain,
    explore,
    explore_with_rules,
    fc_entails,
    forward_chain,
    forward_chain_steps,
    frontier_models,
    hall_horn_rules,
    tt_entails,
)
from introai.logic.rules import DIAGNOSES, Rule, observations, parse_rule, robot_diagnostics


def rules_of(text):
    return [parse_rule(line) for line in text.strip().splitlines()]


def rows(names, formula):
    return [
        evaluate(formula, dict(zip(names, values)))
        for values in itertools.product([False, True], repeat=len(names))
    ]


# --- 5.1 --------------------------------------------------------------------------------


def test_evaluate_each_connective():
    model = {"P": True, "Q": False}
    assert evaluate(parse("P & Q"), model) is False
    assert evaluate(parse("P | Q"), model) is True
    assert evaluate(parse("P => Q"), model) is False
    assert evaluate(parse("Q => P"), model) is True
    assert evaluate(parse("P <=> Q"), model) is False
    assert evaluate(parse("~Q"), model) is True


def test_tt_entails_agrees_with_dpll_on_random_formulas():
    rng = random.Random(0)
    names = ["A", "B", "C", "D", "E"]
    agree = entailed = 0
    for _ in range(200):
        kb, query = random_formula(names, 3, rng), random_formula(names[:3], 2, rng)
        a, b = tt_entails(kb, query), dpll_entails(kb, query)
        agree += a == b
        entailed += a
    assert agree == 200
    assert 10 < entailed < 190


def test_tt_entails_special_cases():
    assert tt_entails(parse("P"), parse("P | Q"))  # Q only in the query
    assert not tt_entails(parse("P"), parse("Q"))
    assert tt_entails(parse("P & ~P"), parse("Q"))  # unsatisfiable KB
    names = [f"S{i}" for i in range(22)]
    tautology = conjoin([Or(Symbol(n), Not(Symbol(n))) for n in names])
    assert not tt_entails(tautology, conjoin([Symbol(n) for n in names]))


def test_describe_cell_matches_the_moisture_rule():
    hall = FloodedHall.from_text("R..\n..W\n...\n")
    corner = conjoin(describe_cell(hall, (1, 1), False))
    assert equivalent(corner, parse("~W11 & ~D11 & (D11 <=> (W12 | W21))"))
    middle = conjoin(describe_cell(hall, (2, 2), True))
    assert equivalent(middle, parse("~W22 & D22 & (D22 <=> (W12 | W21 | W23 | W32))"))


def test_truth_table_examples():
    ex = LOGIC_EXAMPLES["truth_table_exercise"]()
    assert rows(ex.symbols, ex.kb) == [False, False, True, False, False, True, False, False]
    assert [tt_entails(ex.kb, q) for q in ex.queries] == [True, False, True]
    assert [str(q) for q in ex.queries] == ["Q <=> ~P", "R", "~(P & Q)"]
    worked = LOGIC_EXAMPLES["truth_table_worked"]()
    assert rows(worked.symbols, worked.kb) == [False, False, True, False, False, False, True, False]
    assert [tt_entails(worked.kb, q) for q in worked.queries] == [True, False, True]


def test_hall_examples():
    worked = frontier_models(*LOGIC_EXAMPLES["hall_worked"]().situation())
    assert worked.frontier == [(2, 1), (2, 3), (3, 2)]
    assert sum(worked.consistent) == 2
    assert (worked.safe, worked.water, worked.unknown) == ([(2, 1)], [(2, 3)], [(3, 2)])
    ex = frontier_models(*LOGIC_EXAMPLES["hall_exercise"]().situation())
    assert ex.frontier == [(1, 3), (2, 4), (3, 1), (3, 2), (3, 3)]
    assert sum(ex.consistent) == 4
    assert (ex.safe, ex.water, ex.unknown) == ([(3, 1), (3, 2)], [(1, 3)], [(2, 4), (3, 3)])


def test_the_hall_examples_are_reachable_by_the_robot():
    for name in ("hall_worked", "hall_exercise"):
        example = LOGIC_EXAMPLES[name]()
        for k in range(1, len(example.visited)):
            before = frontier_models(example.hall, example.visited[:k])
            assert example.visited[k] in before.safe, (name, example.visited[k])


def test_the_robot_in_the_4x4_hall():
    hall = FloodedHall.from_file(HALLS_DIR / "flooded_4x4.txt")
    run = explore(hall, describe_cell, dpll_entails)
    assert run.stopped == "stuck"
    assert set(run.visited) == {
        (1, 1),
        (1, 2),
        (1, 3),
        (2, 1),
        (2, 2),
        (2, 3),
        (3, 1),
        (3, 2),
        (4, 1),
    }
    assert run.water_found == [(1, 4), (4, 2)]
    assert not set(run.visited) & hall.water
    horn = explore_with_rules(hall, fc_entails)
    assert set(horn.visited) == set(run.visited) and horn.water_found == []


def test_model_checking_and_dpll_drive_the_robot_alike():
    hall = FloodedHall.from_text("R...\n..W.\n....\n")
    a = explore(hall, describe_cell, tt_entails)
    b = explore(hall, describe_cell, dpll_entails)
    assert a.visited == b.visited and a.water_found == b.water_found
    assert max(q.symbols for q in a.questions) == 19  # still about a second


def test_the_symbol_cap_stops_the_robot():
    hall = FloodedHall.from_file(HALLS_DIR / "flooded_5x5.txt")
    run = explore(hall, describe_cell, dpll_entails, max_symbols=12)
    assert run.stopped == "too many symbols"
    assert max(q.symbols for q in run.questions) <= 12
    # cells the robot did not ask about are not "unknown": they were never examined
    assert run.unasked and not set(run.unasked) & set(run.unknown)
    four = explore(
        FloodedHall.from_file(HALLS_DIR / "flooded_4x4.txt"), describe_cell, dpll_entails
    )
    assert four.unasked == [] and four.unknown == [(2, 4), (3, 3)]


def test_a_wrong_entailment_drives_into_water():
    hall = FloodedHall.from_text("R.W\n...\n")
    run = explore(hall, describe_cell, lambda kb, query: True)
    assert run.stopped == "drove into water"


def test_hall_horn_rules():
    hall = FloodedHall.from_text("R.W\n...\n")
    rules, facts = hall_horn_rules(hall, [(1, 1), (1, 2)])
    assert Rule(("dry11",), "safe21") in rules
    assert "dry11" in facts and "dry12" not in facts and "safe12" in facts


# --- 5.2 --------------------------------------------------------------------------------


def test_fc_examples():
    ex = LOGIC_EXAMPLES["fc_exercise"]()
    assert forward_chain(ex.rules, ex.facts) == ["a", "b", "d", "c", "e", "f", "g"]
    assert forward_chain_steps(ex.rules, ex.facts)[-1].counts == [0, 0, 0, 0, 1, 0, 0]
    worked = LOGIC_EXAMPLES["fc_worked"]()
    assert forward_chain(worked.rules, worked.facts) == ["a", "b", "c", "d", "f"]
    assert forward_chain_steps(worked.rules, worked.facts)[-1].counts == [0, 0, 1, 0]


def test_fc_handles_cycles_and_repeats():
    rules = rules_of("a => b\nb => a\nb & c => d")
    assert set(forward_chain(rules, ["a", "a", "c"])) == {"a", "b", "c", "d"}
    assert fc_entails(rules, ["a", "c"], "d") and not fc_entails(rules, ["a"], "d")


def test_fc_on_the_diagnostics():
    rules = robot_diagnostics()
    known = forward_chain(rules, ["battery_light_red", "charging_slow", "charger_led_off"])
    assert {"power_fault", "charger_fault", "repair_charger"} <= set(known)
    assert "battery_worn" not in known


# --- 5.3 --------------------------------------------------------------------------------


def scripted(answers):
    asked = []

    def ask(observation, chain):
        asked.append((observation, list(chain)))
        return answers[observation]

    return ask, asked


def test_bc_examples():
    ex = LOGIC_EXAMPLES["bc_exercise"]()
    ask, asked = scripted(ex.answers)
    proof = backward_chain(ex.rules, ex.goal, ask)
    assert asked == [("a", ["g", "d"]), ("b", ["g", "d"]), ("c", ["g", "d"])]
    assert explain(proof) == ["g: from f", "  f: from c", "    c: observed"]
    worked = LOGIC_EXAMPLES["bc_worked"]()
    ask, asked = scripted(worked.answers)
    proof = backward_chain(worked.rules, worked.goal, ask)
    assert asked == [("a", ["g", "c"]), ("b", ["g", "d"]), ("f", ["g", "e"])]
    assert proof.rule == worked.rules[1]


def test_bc_terminates_on_cycles_and_asks_observations_only():
    rules = rules_of("a => b\nb => a\nc => a")
    ask, asked = scripted({"c": False})
    assert backward_chain(rules, "a", ask) is None
    assert asked == [("c", ["a"])]


def test_bc_proves_an_observation_goal_directly():
    ask, asked = scripted({"x": True})
    assert backward_chain(rules_of("a => b"), "x", ask) == Proof("x")
    assert asked == [("x", [])]


def test_diagnose_shares_answers_across_goals():
    rules = robot_diagnostics()
    truth = {"battery_light_red", "charging_slow", "charger_led_off"}
    seen = []

    def ask(observation, chain):
        seen.append(observation)
        return observation in truth

    goal, proof = diagnose(rules, DIAGNOSES, ask)
    assert goal == "repair_charger"
    assert len(seen) == len(set(seen))
    assert explain(proof)[0] == "repair_charger: from charger_fault"
    assert set(seen) <= set(observations(rules))


def test_bc_finds_what_fc_derives_on_random_horn_bases():
    rng = random.Random(1)
    names = [f"s{i}" for i in range(12)]
    for _ in range(100):
        rules = [
            Rule(tuple(rng.sample(names, rng.randint(1, 3))), rng.choice(names)) for _ in range(10)
        ]
        rules = [r for r in rules if r.conclusion not in r.premises]
        obs = set(observations(rules))
        true_obs = {o for o in obs if rng.random() < 0.6}
        goal = rng.choice(names)
        proof = backward_chain(rules, goal, lambda o, chain: o in true_obs)
        derived = set(forward_chain(rules, sorted(true_obs)))
        assert (proof is not None) == (goal in derived), (rules, true_obs, goal)


def test_examples_registry():
    assert LOGIC_EXERCISES == {
        "truth_table_exercise",
        "hall_exercise",
        "fc_exercise",
        "bc_exercise",
        "cnf_exercise",
        "resolution_exercise",
        "mgu_exercise",
    }
    assert LOGIC_EXERCISES <= set(LOGIC_EXAMPLES)
    assert isinstance(water((1, 1)), Symbol) and isinstance(damp((1, 1)), Symbol)
    assert And(Symbol("A"), Symbol("B")).operands == (Symbol("A"), Symbol("B"))


def test_the_indexed_version_gives_the_same_facts_in_the_same_order():
    from introai.logic.reference import forward_chain_indexed

    rng = random.Random(2)
    names = [f"s{i}" for i in range(10)]
    for _ in range(100):
        rules = [
            Rule(tuple(rng.sample(names, rng.randint(1, 3))), rng.choice(names)) for _ in range(12)
        ]
        facts = rng.sample(names, 3)
        assert forward_chain_indexed(rules, facts) == forward_chain(rules, facts)
    diagnostics = robot_diagnostics()
    facts = ["battery_light_red", "charging_slow", "charger_led_off", "robot_slow", "motor_hot"]
    assert forward_chain_indexed(diagnostics, facts) == forward_chain(diagnostics, facts)
