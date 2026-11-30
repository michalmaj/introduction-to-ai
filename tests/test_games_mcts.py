import math
import random

import pytest

from introai.games.examples import (
    GAME_EXERCISES,
    MCTS_EXAMPLES,
    MCTS_POSITIONS,
    TIC_TAC_TOE_POSITIONS,
)
from introai.games.kinarow import TIC_TAC_TOE, KInARow
from introai.games.mcts import Node, tree_from_stats
from introai.games.players import mcts_player, play, random_player
from introai.games.reference import (
    backpropagate,
    expand,
    mcts_search,
    select,
    simulate,
    ucb1,
)
from introai.games.trees import GameTree
from introai.testing.games import optimal_moves
from introai.trace import record

FIVE = KInARow(5, 5, 4)
WIN_IN_ONE = (".....", ".O...", ".XXX.", "..O..", "...O.")


def child(node, move):
    return next(c for c in node.children if c.move == move)


def stats(node):
    return (node.total, node.visits)


def walk(node):
    yield node
    for c in node.children:
        yield from walk(c)


def test_a_new_node_has_every_move_untried():
    node = Node(TIC_TAC_TOE, TIC_TAC_TOE.initial)
    assert node.state == TIC_TAC_TOE.initial and node.parent is None and node.move is None
    assert node.untried == TIC_TAC_TOE.actions(TIC_TAC_TOE.initial)
    assert node.children == [] and node.visits == 0 and node.total == 0.0
    assert repr(node) == "Node(None, 0/0)"
    over = Node(TIC_TAC_TOE, ("XXX", "OO.", "..."), parent=node, move=(0, 2))
    assert over.untried == [] and over.parent is node and over.move == (0, 2)


def test_tree_from_stats_matches_the_pinned_trees():
    game, root = MCTS_EXAMPLES["mcts_worked"]()
    assert isinstance(game, GameTree)
    assert root.state == "A" and root.visits == 10 and root.untried == []
    assert [(c.move, stats(c)) for c in root.children] == [
        ("B", (3, 4)),
        ("C", (1, 3)),
        ("D", (1, 3)),
    ]
    b = child(root, "B")
    assert [(c.move, stats(c)) for c in b.children] == [("E", (0, 1)), ("F", (0, 2))]
    e, f = b.children
    assert e.untried == ["K", "L"] and e.children == []
    assert [(c.move, stats(c)) for c in f.children] == [("M", (1, 1))] and f.untried == ["N"]
    assert [stats(c) for c in child(root, "C").children] == [(1, 1), (1, 1)]
    assert [stats(c) for c in child(root, "D").children] == [(1, 1), (0, 1)]
    assert game.leaves["K"] == 0

    game, root = MCTS_EXAMPLES["mcts_exercise"]()
    assert root.visits == 16
    assert [(c.move, stats(c)) for c in root.children] == [
        ("B", (6, 8)),
        ("C", (2, 5)),
        ("D", (1, 3)),
    ]
    d = child(root, "D")
    assert [(c.move, stats(c)) for c in d.children] == [("I", (1, 1)), ("J", (0, 1))]
    assert child(d, "I").untried == ["S", "T"]
    assert game.leaves["S"] == 1
    assert "mcts_exercise" in GAME_EXERCISES and "mcts_worked" not in GAME_EXERCISES


def test_tree_from_stats_links_parents_and_moves():
    game = TIC_TAC_TOE
    after = game.result(game.initial, (1, 1))
    root = tree_from_stats(game, 3, {after: (1.5, 2)})
    assert root.visits == 3 and root.untried == [
        a for a in game.actions(game.initial) if a != (1, 1)
    ]
    (only,) = root.children
    assert only.parent is root and only.move == (1, 1) and only.state == after
    assert stats(only) == (1.5, 2)


@pytest.mark.parametrize(
    "example, node, expected",
    [
        ("mcts_worked", [], [1.823, 1.572, 1.572]),
        ("mcts_worked", ["B"], [1.665, 1.177]),
        ("mcts_exercise", [], [1.583, 1.453, 1.693]),
        ("mcts_exercise", ["D"], [2.482, 1.482]),
    ],
)
def test_ucb1_matches_the_formula(example, node, expected):
    _, n = MCTS_EXAMPLES[example]()
    for move in node:
        n = child(n, move)
    assert [round(ucb1(c), 3) for c in n.children] == expected
    assert [ucb1(c, 0) for c in n.children] == [c.total / c.visits for c in n.children]
    c = n.children[0]
    assert ucb1(c, 3) == pytest.approx(
        c.total / c.visits + 3 * math.sqrt(math.log(n.visits) / c.visits)
    )


def test_select_on_the_worked_tree():
    _, root = MCTS_EXAMPLES["mcts_worked"]()
    node = select(root)
    path = []
    while node is not None:
        path.append(node.state)
        node = node.parent
    assert path[::-1] == ["A", "B", "E"]
    _, root = MCTS_EXAMPLES["mcts_exercise"]()
    assert select(root).state == "I"
    assert select(root, 0).state == "B"


def test_select_stops_at_untried_and_at_terminal():
    root = Node(TIC_TAC_TOE, TIC_TAC_TOE.initial)
    assert select(root) is root
    over = Node(TIC_TAC_TOE, ("XXX", "OO.", "..."))
    assert select(over) is over
    one_left = ("XOX", "OXO", "OX.")
    top = Node(TIC_TAC_TOE, one_left)
    end = expand(TIC_TAC_TOE, top)
    backpropagate(TIC_TAC_TOE, end, end.state)
    assert top.untried == [] and select(top) is end


def test_expand_adds_one_child_and_removes_it_from_untried():
    game = TIC_TAC_TOE
    node = Node(game, game.initial)
    new = expand(game, node)
    assert new.move == (0, 0) and new.parent is node and node.children == [new]
    assert new.state == game.result(game.initial, (0, 0))
    assert (0, 0) not in node.untried and len(node.untried) == 8
    assert new.visits == 0 and new.total == 0
    over = Node(game, ("XXX", "OO.", "..."))
    assert expand(game, over) is over and over.children == []


def test_simulate_is_reproducible_and_ends_terminal():
    game = TIC_TAC_TOE
    ends = [simulate(game, game.initial, random.Random(seed)) for seed in range(20)]
    assert all(game.is_terminal(end) for end in ends)
    assert ends == [simulate(game, game.initial, random.Random(seed)) for seed in range(20)]
    assert len(set(ends)) > 1
    over = ("XXX", "OO.", "...")
    assert simulate(game, over, random.Random(0)) == over


@pytest.mark.parametrize(
    "end, grandchild, child_total",
    [
        (("XXX", "OO.", "..."), 0.0, 1.0),
        (("XOX", "XOO", "OXX"), 0.5, 0.5),
        (("XX.", "OOO", "X.."), 1.0, 0.0),
    ],
    ids=["x_wins", "draw", "o_wins"],
)
def test_backpropagate_alternates_the_perspective(end, grandchild, child_total):
    game = TIC_TAC_TOE
    root = Node(game, game.initial)
    x_moved = expand(game, root)
    o_moved = expand(game, x_moved)
    backpropagate(game, o_moved, end)
    assert stats(o_moved) == (grandchild, 1)
    assert stats(x_moved) == (child_total, 1)
    assert root.visits == 1


@pytest.mark.parametrize("example", ["mcts_worked", "mcts_exercise"])
def test_one_iteration_by_hand_gives_the_pinned_after_numbers(example):
    game, root = MCTS_EXAMPLES[example]()
    leaf = select(root)
    new = expand(game, leaf)
    end = simulate(game, new.state, random.Random(0))
    backpropagate(game, new, end)
    if example == "mcts_worked":
        b = child(root, "B")
        e = child(b, "E")
        assert (new.state, stats(new), stats(e), stats(b), root.visits) == (
            "K",
            (0.5, 1),
            (0.5, 2),
            (3.5, 5),
            11,
        )
    else:
        d = child(root, "D")
        i = child(d, "I")
        assert (new.state, stats(new), stats(i), stats(d), root.visits) == (
            "S",
            (1, 1),
            (1, 2),
            (2, 4),
            17,
        )


def test_mcts_invariants():
    game = TIC_TAC_TOE
    move, root = mcts_search(game, game.initial, 200, seed=0)
    assert root.visits == 200 == sum(c.visits for c in root.children)
    assert move == max(root.children, key=lambda c: c.visits).move
    for node in walk(root):
        moves = [c.move for c in node.children] + node.untried
        expected = [] if game.is_terminal(node.state) else game.actions(node.state)
        assert sorted(moves) == sorted(expected)
        if node is not root and not game.is_terminal(node.state):
            assert node.visits == 1 + sum(c.visits for c in node.children)


def test_mcts_at_a_terminal_state_has_no_move():
    move, root = mcts_search(TIC_TAC_TOE, ("XXX", "OO.", "..."), 5, seed=0)
    assert move is None and root.visits == 5


def test_mcts_is_reproducible():
    game = TIC_TAC_TOE
    first = mcts_search(game, game.initial, 300, seed=4)
    again = mcts_search(game, game.initial, 300, seed=4)
    other = mcts_search(game, game.initial, 300, seed=5)
    assert first[0] == again[0]
    assert [stats(c) for c in first[1].children] == [stats(c) for c in again[1].children]
    assert [stats(c) for c in first[1].children] != [stats(c) for c in other[1].children]


def test_mcts_positions_have_one_move_that_does_not_lose():
    assert set(MCTS_POSITIONS) == {"o_stops_a_fork", "o_blocks_a_row", "x_blocks_a_row", "block"}
    assert MCTS_POSITIONS["block"] == TIC_TAC_TOE_POSITIONS["block"]
    expected = {
        "o_stops_a_fork": [(2, 0)],
        "o_blocks_a_row": [(1, 0)],
        "x_blocks_a_row": [(1, 2)],
        "block": [(0, 1)],
    }
    for name, state in MCTS_POSITIONS.items():
        assert optimal_moves(TIC_TAC_TOE, state) == expected[name]


@pytest.mark.parametrize("name", sorted(MCTS_POSITIONS))
def test_mcts_finds_the_pinned_moves(name):
    state = MCTS_POSITIONS[name]
    (best,) = optimal_moves(TIC_TAC_TOE, state)
    with record(kinds={"result"}, keep=False) as trace:
        found = [mcts_search(TIC_TAC_TOE, state, 1000, seed)[0] for seed in range(10)]
    assert found.count(best) == 10
    assert trace.count("result") <= 10 * 1000 * 9


def test_mcts_takes_a_win_on_five_by_five():
    assert FIVE.to_move(WIN_IN_ONE) == "X"
    wins = {(2, 0), (2, 4)}
    assert all(FIVE.winner(FIVE.result(WIN_IN_ONE, m)) == "X" for m in wins)
    found = [mcts_search(FIVE, WIN_IN_ONE, 1000, seed)[0] for seed in range(10)]
    assert sum(m in wins for m in found) == 10


def test_mcts_player_is_reproducible():
    game = TIC_TAC_TOE
    player = mcts_player(100, seed=7)
    state = game.initial
    assert player(game, state) == mcts_search(game, state, 100, 7)[0]
    assert player(game, state) == mcts_search(game, state, 100, 8)[0]
    first = play(game, {"X": mcts_player(50, 3), "O": random_player(1)})
    again = play(game, {"X": mcts_player(50, 3), "O": random_player(1)})
    assert first == again


def test_the_exercise_numbers_need_the_exploration_term():
    _, root = MCTS_EXAMPLES["mcts_exercise"]()
    best_average = max(root.children, key=lambda c: c.total / c.visits)
    assert best_average.move == "B"
    assert max(root.children, key=ucb1).move == "D"
    assert TIC_TAC_TOE_POSITIONS["block"] in MCTS_POSITIONS.values()
