import pytest

from introai.games import examples
from introai.games.core import CHANCE
from introai.games.examples import (
    CHANCE_EXAMPLES,
    GAME_EXAMPLES,
    GAME_EXERCISES,
    squared_leaves,
    tree_evaluation,
)
from introai.games.trees import ChanceTree, GameTree
from introai.trace import record


def small():
    return GameTree({"A": ["B", "C"], "B": ["D", "E"]}, {"C": 1, "D": 2, "E": 3}, "A")


def shape(tree, node=None):
    """The tree as nested (name, value) and (name, [children]) pairs."""
    node = tree.initial if node is None else node
    if tree.is_terminal(node):
        return (node, tree.leaves[node])
    return (node, [shape(tree, child) for child in tree.actions(node)])


def test_players_alternate_with_depth():
    tree = small()
    assert tree.players == ("MAX", "MIN")
    assert [tree.to_move(node) for node in "ABCDE"] == ["MAX", "MIN", "MIN", "MAX", "MAX"]


def test_actions_are_child_names_and_result_is_the_child():
    tree = small()
    assert tree.actions("A") == ["B", "C"]
    assert tree.actions("C") == []
    assert tree.result("A", "C") == "C"


@pytest.mark.parametrize("state, action", [("A", "D"), ("Z", "B"), ("C", "A")])
def test_result_rejects_moves_that_are_not_children(state, action):
    with pytest.raises(ValueError):
        small().result(state, action)


def test_leaves_are_terminal_with_utility_for_max_and_negated_for_min():
    tree = small()
    assert tree.is_terminal("D") and not tree.is_terminal("B")
    assert tree.utility("E", "MAX") == 3
    assert tree.utility("E", "MIN") == -3


def test_utility_of_an_internal_node_raises():
    with pytest.raises(ValueError, match="leaf"):
        small().utility("B", "MAX")


def test_subtree_starts_at_the_node_and_keeps_the_players():
    sub = small().subtree("B")
    assert sub.initial == "B"
    assert sub.to_move("B") == "MIN"
    assert sub.actions("B") == ["D", "E"]
    with pytest.raises(ValueError):
        small().subtree("Z")


@pytest.mark.parametrize(
    "children, leaves, root",
    [
        ({"A": ["B"]}, {"A": 1, "B": 2}, "A"),
        ({"A": ["B", "C"]}, {"B": 1}, "A"),
        ({"A": ["B", "C"], "B": ["C"]}, {"C": 1}, "A"),
        ({"A": ["B"]}, {"B": 1}, "Z"),
    ],
    ids=["leaf_with_children", "child_without_value", "two_parents", "unknown_root"],
)
def test_malformed_trees_are_rejected(children, leaves, root):
    with pytest.raises(ValueError):
        GameTree(children, leaves, root)


def test_result_and_utility_report_events():
    tree = small()
    with record() as trace:
        tree.utility(tree.result("A", "C"), "MAX")
    assert [(e.kind, e.data) for e in trace.events] == [
        ("result", {"state": "A", "action": "C"}),
        ("utility", {"state": "C"}),
    ]


def test_worked_tree_shape():
    assert shape(examples.worked_tree()) == (
        "A",
        [
            ("B", [("B1", 4), ("B2", 9), ("B3", 6)]),
            ("C", [("C1", 2), ("C2", 7), ("C3", 1)]),
            ("D", [("D1", 5), ("D2", 3), ("D3", 8)]),
        ],
    )


def test_minimax_exercise_shape():
    assert shape(examples.minimax_exercise()) == (
        "A",
        [
            ("B", [("D", [("H", 3), ("I", 7)]), ("E", [("J", 5), ("K", 1)])]),
            ("C", [("F", [("L", 2), ("M", 6)]), ("G", [("N", 9), ("O", 4)])]),
        ],
    )


def test_alpha_beta_exercise_shape():
    assert shape(examples.alpha_beta_exercise()) == (
        "A",
        [
            ("B", [("E", [("K", 3), ("L", 6)]), ("F", [("M", 7), ("N", 2)])]),
            ("C", [("G", [("O", 5), ("P", 8)]), ("H", [("Q", 1), ("R", 4)])]),
            ("D", [("I", [("S", 2), ("T", 1)]), ("J", [("U", 9), ("V", 6)])]),
        ],
    )


def test_ties_tree_shape():
    assert shape(examples.ties_tree()) == (
        "A",
        [("B", [("B1", 3), ("B2", 5)]), ("C", [("C1", 3), ("C2", 9)])],
    )


def test_evaluation_tree_is_the_worked_tree_with_evaluations():
    tree = examples.evaluation_tree()
    assert shape(tree) == shape(examples.worked_tree())
    assert tree.evaluations == {"B": 5, "C": 2, "D": 6}


def test_cutoff_tree_shape_and_evaluations():
    tree = examples.cutoff_tree()
    assert shape(tree) == (
        "A",
        [
            ("B", [("D", [("H", 5), ("I", 1)]), ("E", [("J", 8), ("K", 6)])]),
            ("C", [("F", [("L", 3), ("M", 2)]), ("G", [("N", 9), ("O", 7)])]),
        ],
    )
    assert tree.evaluations == {"A": 4, "B": 6, "C": 3, "D": 2, "E": 7, "F": 5, "G": 4}


def test_tree_evaluation_reads_the_evaluations_negated_for_min():
    tree = examples.cutoff_tree()
    assert tree_evaluation(tree, "B", "MAX") == 6
    assert tree_evaluation(tree, "B", "MIN") == -6
    with pytest.raises(ValueError, match="leaf"):
        tree_evaluation(tree, "H", "MAX")
    with pytest.raises(ValueError):
        tree_evaluation(examples.worked_tree(), "B", "MAX")


def test_random_game_tree_has_distinct_leaf_values_and_depends_on_the_seed():
    tree = examples.random_game_tree(3, 4, seed=1)
    assert sorted(tree.leaves.values()) == list(range(1, 82))
    assert all(len(tree.actions(node)) == 3 for node in tree.children)
    assert shape(examples.random_game_tree(3, 4, seed=1)) == shape(tree)
    assert shape(examples.random_game_tree(3, 4, seed=2)) != shape(tree)


def test_registry_of_examples():
    assert set(GAME_EXAMPLES) == {
        "worked_tree",
        "minimax_exercise",
        "alpha_beta_exercise",
        "ties_tree",
        "evaluation_tree",
        "cutoff_tree",
    }
    assert {"minimax_exercise", "alpha_beta_exercise"} <= GAME_EXERCISES
    assert all(isinstance(make(), GameTree) for make in GAME_EXAMPLES.values())


def chance_shape(tree, node=None):
    """A chance tree as nested (name, kind, children) and (name, value) pairs."""
    node = tree.initial if node is None else node
    if tree.is_terminal(node):
        return (node, tree.leaves[node])
    kind = tree.to_move(node)
    kids = [chance_shape(tree, child) for child in tree.actions(node)]
    if kind == CHANCE:
        kids = [(tree.probability(node, kid[0]), kid) for kid in kids]
    return (node, kind, kids)


def small_chance():
    return ChanceTree(
        {"A": ["B", "C"], "B": ["D", "E"], "D": ["D1", "D2"]},
        {"C": 1, "D1": 2, "D2": 3, "E": 4},
        "A",
        kinds={"A": "MAX", "B": "CHANCE", "D": "MIN"},
        probabilities={"D": 0.25, "E": 0.75},
    )


def test_chance_tree_has_explicit_kinds_and_probabilities():
    tree = small_chance()
    assert tree.players == ("MAX", "MIN")
    assert [tree.to_move(n) for n in "ABD"] == ["MAX", CHANCE, "MIN"]
    assert tree.actions("B") == ["D", "E"]
    assert tree.probability("B", "D") == 0.25 and tree.probability("B", "E") == 0.75
    assert tree.result("B", "E") == "E"
    assert not tree.is_terminal("B") and tree.is_terminal("E")
    assert tree.utility("D1", "MAX") == 2 and tree.utility("D1", "MIN") == -2


def test_probability_is_only_for_children_of_chance_nodes():
    tree = small_chance()
    with pytest.raises(ValueError, match="chance"):
        tree.probability("A", "B")
    with pytest.raises(ValueError, match="child"):
        tree.probability("B", "C")


def test_chance_tree_subtree_keeps_the_kinds():
    sub = small_chance().subtree("D")
    assert sub.initial == "D" and sub.to_move("D") == "MIN"
    assert sub.actions("D") == ["D1", "D2"]


def test_leaves_of_a_chance_tree_name_the_next_player():
    tree = small_chance()
    assert tree.to_move("D1") == "MAX"
    assert tree.to_move("E") == "MIN"
    assert tree.to_move("C") == "MIN"


@pytest.mark.parametrize(
    "probabilities, kinds, message",
    [
        ({"D": 0.5, "E": 0.4}, None, "sum"),
        ({"D": 0.0, "E": 1.0}, None, "between"),
        ({"D": 1.5, "E": -0.5}, None, "between"),
        ({"D": 1.0}, None, "probability"),
        ({"D": 0.25, "E": 0.75, "B": 1.0}, None, "chance"),
        ({"D": 0.25, "E": 0.75}, {"A": "MAX", "B": "DICE", "D": "MIN"}, "kind"),
        ({"D": 0.25, "E": 0.75}, {"A": "MAX", "B": "CHANCE"}, "kind"),
    ],
    ids=[
        "do_not_sum_to_one",
        "zero",
        "out_of_range",
        "missing",
        "not_below_a_chance_node",
        "unknown_kind",
        "inner_node_without_kind",
    ],
)
def test_chance_tree_rejects_bad_probabilities(probabilities, kinds, message):
    kinds = kinds or {"A": "MAX", "B": "CHANCE", "D": "MIN"}
    with pytest.raises(ValueError, match=message):
        ChanceTree(
            {"A": ["B", "C"], "B": ["D", "E"], "D": ["D1", "D2"]},
            {"C": 1, "D1": 2, "D2": 3, "E": 4},
            "A",
            kinds=kinds,
            probabilities=probabilities,
        )


def test_chance_tree_rejects_a_node_reached_twice():
    with pytest.raises(ValueError, match="twice"):
        ChanceTree(
            {"A": ["B", "C"], "B": ["C"]},
            {"C": 1},
            "A",
            kinds={"A": "MAX", "B": "CHANCE"},
            probabilities={"C": 1.0},
        )


def test_worked_chance_tree_shape():
    assert chance_shape(examples.worked_chance_tree()) == (
        "A",
        "MAX",
        [
            ("B", CHANCE, [
                (0.5, ("D", "MIN", [("D1", 2), ("D2", 4)])),
                (0.5, ("E", "MIN", [("E1", 7), ("E2", 3)])),
            ]),
            ("C", CHANCE, [
                (0.25, ("F", "MIN", [("F1", 1), ("F2", 6)])),
                (0.75, ("G", "MIN", [("G1", 5), ("G2", 4)])),
            ]),
        ],
    )  # fmt: skip


def test_expectimax_exercise_shape():
    assert chance_shape(examples.expectimax_exercise()) == (
        "A",
        "MAX",
        [
            ("B", CHANCE, [
                (0.5, ("E", "MIN", [("E1", 3), ("E2", 8)])),
                (0.5, ("F", "MIN", [("F1", 6), ("F2", 4)])),
            ]),
            ("C", CHANCE, [
                (0.2, ("G", "MIN", [("G1", 9), ("G2", 1)])),
                (0.8, ("H", "MIN", [("H1", 5), ("H2", 7)])),
            ]),
            ("D", CHANCE, [
                (0.7, ("I", "MIN", [("I1", 2), ("I2", 6)])),
                (0.3, ("J", "MIN", [("J1", 8), ("J2", 9)])),
            ]),
        ],
    )  # fmt: skip


def test_scale_exercise_shape_and_its_squared_leaves():
    tree = examples.scale_exercise()
    assert chance_shape(tree) == (
        "A",
        "MAX",
        [
            ("B", CHANCE, [(0.5, ("B1", 2)), (0.5, ("B2", 8))]),
            ("C", CHANCE, [(0.5, ("C1", 5)), (0.5, ("C2", 6))]),
        ],
    )
    squared = squared_leaves(tree)
    assert squared.leaves == {"B1": 4, "B2": 64, "C1": 25, "C2": 36}
    assert tree.leaves["B2"] == 8


def test_random_chance_tree_alternates_kinds_with_probabilities_in_tenths():
    tree = examples.random_chance_tree(3, 4, seed=1)
    kinds = ["MAX", CHANCE, "MIN", CHANCE]
    for node in tree.children:
        assert tree.to_move(node) == kinds[tree.depth(node)]
        assert len(tree.actions(node)) == 3
        if tree.to_move(node) == CHANCE:
            probabilities = [tree.probability(node, c) for c in tree.actions(node)]
            assert all(abs(p * 10 - round(p * 10)) < 1e-9 for p in probabilities)
    assert sorted(tree.leaves.values()) == list(range(1, 82))
    assert chance_shape(examples.random_chance_tree(3, 4, seed=1)) == chance_shape(tree)
    assert chance_shape(examples.random_chance_tree(3, 4, seed=2)) != chance_shape(tree)


def test_registry_of_chance_examples():
    assert set(CHANCE_EXAMPLES) == {"worked_chance_tree", "expectimax_exercise", "scale_exercise"}
    assert {"expectimax_exercise", "scale_exercise"} <= GAME_EXERCISES
    assert all(isinstance(make(), ChanceTree) for make in CHANCE_EXAMPLES.values())
    assert not set(CHANCE_EXAMPLES) & set(GAME_EXAMPLES)
