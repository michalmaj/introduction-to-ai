"""What a student sees when common wrong code meets a lesson's tests.

Each case runs the lesson's real test_task.py on the reference solution changed in one
place, and checks that the failure names the rule instead of showing a raw exception.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def solution(lesson: str, old: str, new: str) -> str:
    """The reference solution of ``lesson`` with ``old`` replaced once by ``new``."""
    source = (REPO / "solutions" / lesson / "task.py").read_text(encoding="utf-8")
    assert source.count(old) == 1, f"{old!r} is not in the solution of {lesson} exactly once"
    return source.replace(old, new)


def test_3_4_repeated_domain_values_get_a_hint(run_lesson):
    lesson = "03_games_and_csp/04_csp_modelling"
    source = solution(lesson, "        domains[d.name] = [\n",
                      "        domains[d.name] = 2 * [\n")  # fmt: skip
    output = run_lesson(lesson, source, "test_domains_follow_hours_and_cooling")
    assert "failed" in output
    assert "each value once" in output


def test_3_8_max_of_an_empty_list_gets_a_hint(run_lesson):
    lesson = "03_games_and_csp/08_mcts"
    source = solution(lesson, "    while not node.untried and node.children:\n",
                      "    while not node.untried:\n")  # fmt: skip
    output = run_lesson(lesson, source)
    assert "failed" in output
    assert "select called max() or min() on an empty list" in output
    assert "ValueError: max()" not in output


def test_3_8_terminal_root_gets_its_own_hint(run_lesson):
    lesson = "03_games_and_csp/08_mcts"
    source = solution(lesson, "    if not root.children:\n        return None, root\n", "")
    output = run_lesson(lesson, source, "test_mcts_at_the_end_of_the_game")
    assert "1 failed" in output
    assert "return (None, root)" in output
    assert "SELECT must stop" not in output


def test_4_2_ga_tests_check_the_crossover_first(run_lesson):
    lesson = "04_nature_inspired/02_genetic_algorithms"
    docstring = '    """Order crossover (OX): a child that keeps p1[i…j] in place."""\n'
    source = solution(lesson, docstring, docstring + "    return None\n")
    output = run_lesson(lesson, source, "test_genetic_algorithm_returns_a_tour_and_its_history")
    assert "1 failed" in output
    assert "it must return the child, a new list" in output
    assert "TypeError" not in output


def test_5_1_robot_test_checks_describe_cell(run_lesson):
    lesson = "05_knowledge_and_logic/01_propositional_logic"
    source = solution(lesson, "    return [Not(water(cell)), rule, percept]\n",
                      "    return And(Not(water(cell)), rule, percept)\n")  # fmt: skip
    output = run_lesson(lesson, source, "test_the_robot_reaches_the_dry_cells")
    assert "1 failed" in output
    assert "it must return a list of formulas" in output


def test_5_1_query_symbols_with_a_default_get_the_rule(run_lesson):
    lesson = "05_knowledge_and_logic/01_propositional_logic"
    source = solution(lesson, "        return model[formula.name]\n",
                      "        return model.get(formula.name, False)\n")  # fmt: skip
    source = source.replace("    names = sorted(symbols(kb) | symbols(query))\n",
                            "    names = sorted(symbols(kb))\n")  # fmt: skip
    output = run_lesson(lesson, source, "test_tt_entails_examples")
    assert "1 failed" in output
    assert "in every assignment to the symbols of both" in output


def test_5_3_type_error_hint_names_the_cause(run_lesson):
    lesson = "05_knowledge_and_logic/03_backward_chaining"
    wrong_call = solution(lesson, "bool(ask(fact, chain))", "bool(ask(fact))")
    output = run_lesson(lesson, wrong_call)
    assert "Call ask(observation, chain)" in output
    other = solution(lesson, "bool(ask(fact, chain))", "bool(ask(fact, chain + fact))")
    output = run_lesson(lesson, other)
    assert "failed" in output
    assert "can only concatenate" in output
    assert "Call ask(observation, chain)" not in output


def test_5_3_ask_hint_is_not_given_for_own_helpers(run_lesson):
    lesson = "05_knowledge_and_logic/03_backward_chaining"
    source = solution(lesson, "proof = prove(premise, chain + [fact])", "proof = prove(premise)")
    output = run_lesson(lesson, source)
    assert "failed" in output
    assert "prove() missing 1 required positional argument" in output
    assert "Call ask(observation, chain)" not in output


def test_7_3_a_bias_that_never_changes_gets_the_bias_hint(run_lesson):
    lesson = "07_machine_learning/03_perceptron"
    source = solution(lesson, "                bias += rate * error\n", "")
    output = run_lesson(lesson, source, "test_train_perceptron_examples")
    assert "1 failed" in output
    assert "The bias never changed" in output


def test_7_3_layers_that_read_the_network_inputs_get_a_hint(run_lesson):
    lesson = "07_machine_learning/03_perceptron"
    source = solution(lesson, "        values = outputs\n    return values\n",
                      "    return outputs\n")  # fmt: skip
    output = run_lesson(lesson, source, "test_forward_examples")
    assert "1 failed" in output
    assert "previous layer" in output


def test_7_3_part_a_names_the_group_of_a_wrong_answer(run_lesson):
    lesson = "07_machine_learning/03_perceptron"
    source = solution(lesson, "NAND_WEIGHTS: tuple | None = ",
                      "NAND_WEIGHTS: tuple | None = (0, 0, 0)  # ")  # fmt: skip
    output = run_lesson(lesson, source, "test_part_a")
    assert "1 of the 7 answers is not right yet" in output
    assert "the gates" in output


BANDITS = "08_reinforcement_learning/01_bandits"
UCB1_START = "    unvisited = first_unvisited(counts)\n    if unvisited is not None:\n        return unvisited\n    t = sum(counts)\n"  # noqa: E501


def test_8_1_ucb1_without_the_unvisited_rule_is_blamed_on_ucb1(run_lesson):
    source = solution(BANDITS, UCB1_START, "    t = sum(counts)\n")
    output = run_lesson(BANDITS, source, "test_ucb1_tries_every_station_first",
                        "test_run_bandit_finds_the_best_station")  # fmt: skip
    assert "2 failed" in output
    assert "ucb1 divided by zero" in output
    assert "1 / count" not in output
    assert "run_bandit raised" not in output
    assert "Check that run_bandit updates" not in output


def test_8_1_ucb1_taking_ln_0_gets_a_hint(run_lesson):
    source = solution(BANDITS, UCB1_START,
                      "    t = sum(counts)\n    math.log(t)\n" + UCB1_START)  # fmt: skip
    output = run_lesson(BANDITS, source, "test_ucb1_tries_every_station_first")
    assert "1 failed" in output
    assert "ln t needs t ≥ 1" in output


def test_8_1_a_wrong_mean_is_blamed_on_update_estimate(run_lesson):
    source = solution(BANDITS, "    return estimate + step * (reward - estimate)\n",
                      "    return (estimate + reward) / 2\n")  # fmt: skip
    output = run_lesson(BANDITS, source, "test_run_bandit_finds_the_best_station")
    assert "1 failed" in output
    assert "the estimate is their mean" in output
    assert "Check that run_bandit updates" not in output


FORMULATION = "01_agents/03_problem_formulation"


def test_1_3_pick_always_listed_is_blamed_on_pick(run_lesson):
    pick_if_parcel = '        if cell in parcels:\n            moves.append("PICK")\n'
    source = solution(FORMULATION, pick_if_parcel, '        moves.append("PICK")\n')
    output = run_lesson(FORMULATION, source, "test_actions_never_leave_the_map")
    assert "1 failed" in output
    assert "no parcel lies on the robot's cell" in output
    assert "moves off the map" not in output


def test_1_3_discard_on_a_frozenset_gets_a_hint(run_lesson):
    discard = "            parcels.discard(cell)\n            return (cell, parcels)  #"
    source = solution(FORMULATION, "            return (cell, parcels - {cell})", discard)
    output = run_lesson(FORMULATION, source, "test_result_pick_removes_parcel")
    assert "1 failed" in output
    assert "cannot be changed in place" in output


def test_2_3_a_max_heap_gets_the_priority_queue_hint(run_lesson):
    lesson = "02_search/03_uniform_cost_search"
    push = "(child.path_cost, next(counter), child)"
    source = solution(lesson, push, "(-child.path_cost, next(counter), child)")
    output = run_lesson(lesson, source, "test_ucs_expands_in_nondecreasing_path_cost")
    assert "failed" in output
    assert "is the frontier a priority queue ordered by path cost" in output
    output = run_lesson(lesson, source, "test_ucs_finds_the_cheapest_path")
    assert "failed" in output
    assert "the cheapest node first" in output
