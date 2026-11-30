import math
import random

import pytest

from introai.games import CHANCE, SLIPPERY_TIC_TAC_TOE, AgainstRandom, SlipperyKInARow, examples
from introai.games.examples import TIC_TAC_TOE_POSITIONS, tree_evaluation
from introai.games.kinarow import TIC_TAC_TOE, KInARow
from introai.games.reference import (
    alpha_beta_search,
    expectiminimax_search,
    expectiminimax_value,
    h_alpha_beta_search,
    memoized_minimax_search,
    minimax_search,
    minimax_value,
    open_lines,
    weighted_lines,
    zero_evaluation,
)
from introai.games.trees import GameTree
from introai.testing.games import evaluated_leaves, optimal_moves, positions_visited
from introai.trace import record

INF = math.inf


class CountingGame(KInARow):
    """Tic-tac-toe that counts result calls without storing events."""

    def __init__(self):
        super().__init__(3, 3, 3)
        self.calls = 0

    def result(self, state, action):
        self.calls += 1
        return super().result(state, action)


def strict_alpha_beta(game, state):
    """Alpha-beta with the strict cutoff rule (v > beta, v < alpha)."""
    player = game.to_move(state)

    def value(s, alpha, beta, maximizing):
        if game.is_terminal(s):
            return game.utility(s, player)
        v = -INF if maximizing else INF
        for a in game.actions(s):
            w = value(game.result(s, a), alpha, beta, not maximizing)
            if maximizing:
                v = max(v, w)
                if v > beta:
                    return v
                alpha = max(alpha, v)
            else:
                v = min(v, w)
                if v < alpha:
                    return v
                beta = min(beta, v)
        return v

    return value(state, -INF, INF, True)


def pruned(tree, search=alpha_beta_search):
    with record(kinds={"utility"}) as trace:
        search(tree, tree.initial)
    seen = evaluated_leaves(trace)
    return [leaf for leaf in tree.leaves if leaf not in seen]


# --- minimax ---------------------------------------------------------------------------


def test_minimax_values_of_the_worked_tree():
    tree = examples.worked_tree()
    values = {node: minimax_value(tree, node, "MAX") for node in "ABCD"}
    assert values == {"A": 4, "B": 4, "C": 1, "D": 3}
    assert minimax_search(tree, "A") == (4, "B")


def test_minimax_values_of_the_exercise_tree():
    tree = examples.minimax_exercise()
    values = {node: minimax_value(tree, node, "MAX") for node in "ABCDEFG"}
    assert values == {"D": 7, "E": 5, "B": 5, "F": 6, "G": 9, "C": 6, "A": 6}
    assert minimax_search(tree, "A") == (6, "C")


def test_minimax_value_is_for_the_player_to_move():
    tree = examples.worked_tree()
    assert minimax_search(tree, "B") == (-4, "B1")
    assert minimax_search(tree, "B1") == (4, None)


def test_minimax_keeps_the_first_of_equal_moves():
    assert minimax_search(examples.ties_tree(), "A") == (3, "B")


def test_full_tic_tac_toe_tree():
    game = CountingGame()
    assert minimax_search(game, game.initial) == (0, (0, 0))
    assert game.calls == 549_945


def test_memoized_minimax_solves_each_position_once():
    game = CountingGame()
    assert memoized_minimax_search(game, game.initial) == (0, (0, 0))
    assert game.calls == 16_167
    for key, state in TIC_TAC_TOE_POSITIONS.items():
        assert memoized_minimax_search(TIC_TAC_TOE, state) == minimax_search(TIC_TAC_TOE, state)
    tree = examples.minimax_exercise()
    assert memoized_minimax_search(tree, "A") == minimax_search(tree, "A")


@pytest.mark.parametrize(
    "key, value, moves",
    [
        ("win_now", 1, [(0, 1), (1, 2)]),
        ("block", 0, [(0, 1)]),
        ("fork", 1, None),
        ("o_to_move", 1, None),
        ("draw", 0, None),
    ],
)
def test_test_positions(key, value, moves):
    state = TIC_TAC_TOE_POSITIONS[key]
    found, move = minimax_search(TIC_TAC_TOE, state)
    assert found == value
    best = optimal_moves(TIC_TAC_TOE, state)
    assert move in best
    if moves is not None:
        assert best == moves


def test_test_positions_have_the_pinned_rows_and_players():
    assert TIC_TAC_TOE_POSITIONS == {
        "win_now": ("X.X", "OO.", "..."),
        "block": ("X..", ".OX", ".O."),
        "fork": ("XO.", ".X.", "..O"),
        "o_to_move": (".X.", ".O.", ".X."),
        "draw": ("X..", ".O.", "..."),
    }
    assert TIC_TAC_TOE.to_move(TIC_TAC_TOE_POSITIONS["o_to_move"]) == "O"
    assert all(
        TIC_TAC_TOE.to_move(TIC_TAC_TOE_POSITIONS[key]) == "X"
        for key in ("win_now", "block", "fork", "draw")
    )


def test_fork_has_no_immediate_win():
    state = TIC_TAC_TOE_POSITIONS["fork"]
    for action in TIC_TAC_TOE.actions(state):
        assert TIC_TAC_TOE.winner(TIC_TAC_TOE.result(state, action)) is None


# --- alpha-beta ------------------------------------------------------------------------


def test_alpha_beta_on_the_worked_tree():
    tree = examples.worked_tree()
    assert alpha_beta_search(tree, "A") == (4, "B")
    assert pruned(tree) == ["C2", "C3", "D3"]
    assert pruned(tree, strict_alpha_beta) == ["C2", "C3", "D3"]


def test_alpha_beta_on_the_exercise_trees():
    assert pruned(examples.minimax_exercise()) == ["O"]
    tree = examples.alpha_beta_exercise()
    assert alpha_beta_search(tree, "A") == (6, "B")
    assert minimax_search(tree, "A") == (6, "B")
    assert pruned(tree) == ["N", "U", "V"]
    assert pruned(tree, strict_alpha_beta) == ["N", "U", "V"]


def test_the_strict_rule_prunes_less_on_ties():
    tree = examples.ties_tree()
    assert pruned(tree) == ["C2"]
    assert pruned(tree, strict_alpha_beta) == []


@pytest.mark.parametrize("seed", range(5))
def test_alpha_beta_equals_minimax_on_random_trees(seed):
    tree = examples.random_game_tree(3, 4, seed)
    assert alpha_beta_search(tree, tree.initial) == minimax_search(tree, tree.initial)
    assert pruned(tree) == pruned(tree, strict_alpha_beta)
    assert pruned(tree)


def test_reference_alpha_beta_has_a_strict_variant():
    tree = examples.ties_tree()
    assert pruned(tree, lambda g, s: alpha_beta_search(g, s, strict=True)) == []
    game = CountingGame()
    assert alpha_beta_search(game, game.initial, strict=True) == (0, (0, 0))
    assert game.calls == 146_119
    for seed in range(3):
        tree = examples.random_game_tree(3, 4, seed)
        assert alpha_beta_search(tree, "r", strict=True) == alpha_beta_search(tree, "r")


def test_alpha_beta_on_tic_tac_toe():
    game = CountingGame()
    assert alpha_beta_search(game, game.initial) == (0, (0, 0))
    assert game.calls == 18_296
    game.calls = 0
    assert strict_alpha_beta(game, game.initial) == 0
    assert game.calls == 146_119


@pytest.mark.parametrize("key", list(TIC_TAC_TOE_POSITIONS))
def test_alpha_beta_on_the_test_positions(key):
    state = TIC_TAC_TOE_POSITIONS[key]
    value, move = alpha_beta_search(TIC_TAC_TOE, state)
    assert value == minimax_search(TIC_TAC_TOE, state)[0]
    assert move in optimal_moves(TIC_TAC_TOE, state)


def test_alpha_beta_reports_its_steps():
    tree = examples.worked_tree()
    with record(kinds={"alpha-beta"}) as trace:
        alpha_beta_search(tree, "A")
    rows = [
        (d["node"], d["outcome"], d["alpha"], d["beta"], d["value"], d["skipped"])
        for d in (event.data for event in trace.events)
    ]
    assert rows == [
        ("B1", "leaf", -INF, INF, 4, []),
        ("B2", "leaf", -INF, 4, 9, []),
        ("B3", "leaf", -INF, 4, 6, []),
        ("B", "return", -INF, 4, 4, []),
        ("C1", "leaf", 4, INF, 2, []),
        ("C", "cutoff", 4, 2, 2, ["C2", "C3"]),
        ("D1", "leaf", 4, INF, 5, []),
        ("D2", "leaf", 4, 5, 3, []),
        ("D", "cutoff", 4, 3, 3, ["D3"]),
        ("A", "return", 4, INF, 4, []),
    ]
    windows = {event.data["node"]: event.data["window"] for event in trace.events}
    assert windows["C"] == (4, INF)
    assert windows["D2"] == (4, 5)


def test_terminal_state_has_no_move():
    state = TIC_TAC_TOE.from_rows(["XXX", "OO.", "..."])
    assert minimax_search(TIC_TAC_TOE, state) == (-1, None)  # O is to move and has lost
    assert alpha_beta_search(TIC_TAC_TOE, state) == (-1, None)
    assert h_alpha_beta_search(TIC_TAC_TOE, state, 0, zero_evaluation) == (-1, None)


# --- depth-limited alpha-beta ----------------------------------------------------------


def test_cutoff_tree_gives_a_different_answer_at_each_depth():
    tree = examples.cutoff_tree()
    found = [h_alpha_beta_search(tree, "A", depth, tree_evaluation) for depth in (0, 1, 2, 3)]
    assert found == [(4, None), (6, "B"), (4, "C"), (5, "B")]
    assert h_alpha_beta_search(tree, "A", 3, tree_evaluation) == minimax_search(tree, "A")


def test_evaluation_tree_misleads_a_shallow_search():
    tree = examples.evaluation_tree()
    assert h_alpha_beta_search(tree, "A", 1, tree_evaluation) == (6, "D")
    assert h_alpha_beta_search(tree, "A", 2, tree_evaluation) == (4, "B")


def test_depth_limited_search_evaluates_only_at_the_cutoff():
    tree = examples.cutoff_tree()
    calls = []

    def evaluate(game, state, player):
        calls.append((state, player))
        return tree_evaluation(game, state, player)

    with record(kinds={"utility"}) as trace:
        h_alpha_beta_search(tree, "A", 1, evaluate)
    assert calls == [("B", "MAX"), ("C", "MAX")]
    assert trace.events == []


@pytest.mark.parametrize("key", list(TIC_TAC_TOE_POSITIONS))
def test_depth_limited_search_with_full_depth_equals_minimax(key):
    state = TIC_TAC_TOE_POSITIONS[key]
    value, move = h_alpha_beta_search(TIC_TAC_TOE, state, 9, zero_evaluation)
    assert value == minimax_search(TIC_TAC_TOE, state)[0]
    assert move in optimal_moves(TIC_TAC_TOE, state)


# --- evaluation functions --------------------------------------------------------------


def test_open_lines():
    state = ("X..", ".O.", "...")
    assert open_lines(TIC_TAC_TOE, TIC_TAC_TOE.initial, "X") == 0
    assert open_lines(TIC_TAC_TOE, state, "X") == pytest.approx(-1 / 9)
    assert open_lines(TIC_TAC_TOE, state, "O") == pytest.approx(1 / 9)


def test_weighted_lines():
    state = ("X..", ".O.", "...")
    assert weighted_lines(TIC_TAC_TOE, TIC_TAC_TOE.initial, "X") == 0
    assert weighted_lines(TIC_TAC_TOE, state, "X") == pytest.approx(-0.5)
    assert weighted_lines(TIC_TAC_TOE, state, "O") == pytest.approx(0.5)
    two = ("XX.", ".O.", "...")  # X has a line with two marks
    assert weighted_lines(TIC_TAC_TOE, two, "X") > weighted_lines(TIC_TAC_TOE, state, "X")


def test_evaluations_stay_strictly_between_loss_and_win():
    game = KInARow(5, 5, 4)
    state = game.from_rows(["XXX..", "XX...", "X....", "OOO..", "OOO.."])
    for evaluate in (open_lines, weighted_lines):
        for player in game.players:
            assert -1 < evaluate(game, state, player) < 1
    assert zero_evaluation(game, state, "X") == 0


# --- testing helpers -------------------------------------------------------------------


def test_positions_visited_counts_the_start_and_every_result():
    with record(kinds={"result"}) as trace:
        TIC_TAC_TOE.result(TIC_TAC_TOE.result(TIC_TAC_TOE.initial, (0, 0)), (1, 1))
    assert positions_visited(trace) == 3


def test_optimal_moves_on_a_tree():
    assert optimal_moves(examples.ties_tree(), "A") == ["B", "C"]
    assert optimal_moves(examples.worked_tree(), "B") == ["B1"]


# --- Expectiminimax (lesson 3.7) ---------------------------------------------


@pytest.mark.parametrize(
    "make, values, best",
    [
        (
            examples.worked_chance_tree,
            {"D": 2, "E": 3, "B": 2.5, "F": 1, "G": 4, "C": 3.25, "A": 3.25},
            (3.25, "C"),
        ),
        (
            examples.expectimax_exercise,
            {
                "E": 3,
                "F": 4,
                "B": 3.5,
                "G": 1,
                "H": 5,
                "C": 4.2,
                "I": 2,
                "J": 8,
                "D": 3.8,
                "A": 4.2,
            },
            (4.2, "C"),
        ),
        (examples.scale_exercise, {"B": 5, "C": 5.5, "A": 5.5}, (5.5, "C")),
        (
            lambda: examples.squared_leaves(examples.scale_exercise()),
            {"B": 34, "C": 30.5, "A": 34},
            (34, "B"),
        ),
    ],
    ids=["worked", "exercise", "scale", "scale_squared"],
)
def test_expectiminimax_values_of_the_pinned_trees(make, values, best):
    tree = make()
    for node, value in values.items():
        assert expectiminimax_value(tree, node, "MAX") == pytest.approx(value, abs=1e-9), node
    found, move = expectiminimax_search(tree, tree.initial)
    assert (found, move) == (pytest.approx(best[0], abs=1e-9), best[1])


def test_the_exercise_separates_the_common_mistakes():
    """Chance as an opponent picks B and a plain average picks D; the right answer is C."""
    tree = examples.expectimax_exercise()
    as_min = {n: min(expectiminimax_value(tree, c, "MAX") for c in tree.actions(n)) for n in "BCD"}
    average = {
        n: sum(expectiminimax_value(tree, c, "MAX") for c in tree.actions(n)) / 2 for n in "BCD"
    }
    assert max(as_min, key=as_min.get) == "B"
    assert max(average, key=average.get) == "D"


def test_minimax_keeps_its_choice_on_the_squared_scale_tree():
    for leaves in ({"B1": 2, "B2": 8, "C1": 5, "C2": 6}, {"B1": 4, "B2": 64, "C1": 25, "C2": 36}):
        tree = GameTree({"A": ["B", "C"], "B": ["B1", "B2"], "C": ["C1", "C2"]}, leaves, "A")
        assert minimax_search(tree, "A")[1] == "C"


def test_expectiminimax_value_for_min_to_move():
    tree = examples.worked_chance_tree().subtree("D")
    assert expectiminimax_search(tree, "D") == (-2, "D1")
    assert expectiminimax_value(tree, "D", "MIN") == -2


def test_expectiminimax_on_random_chance_trees_keeps_the_first_best_move():
    for seed in range(5):
        tree = examples.random_chance_tree(3, 4, seed)
        values = [expectiminimax_value(tree, c, "MAX") for c in tree.actions("r")]
        value, move = expectiminimax_search(tree, "r")
        assert value == pytest.approx(max(values), abs=1e-9)
        assert move == tree.actions("r")[values.index(max(values))]


def reachable_tic_tac_toe():
    seen, stack = set(), [TIC_TAC_TOE.initial]
    while stack:
        state = stack.pop()
        if state not in seen:
            seen.add(state)
            if not TIC_TAC_TOE.is_terminal(state):
                stack += [TIC_TAC_TOE.result(state, a) for a in TIC_TAC_TOE.actions(state)]
    return sorted(seen)


def minimax_best_moves(state):
    """The optimal moves by memoized minimax: fast enough for boards with many empty cells."""
    values = {
        a: -memoized_minimax_search(TIC_TAC_TOE, TIC_TAC_TOE.result(state, a))[0]
        for a in TIC_TAC_TOE.actions(state)
    }
    best = max(values.values())
    return best, [a for a, v in values.items() if v == best]


def test_no_slip_equals_minimax():
    positions = reachable_tic_tac_toe()
    assert len(positions) == 5478
    game = SlipperyKInARow(p=0.0)
    for state in random.Random(0).sample(positions, 200):
        value, move = expectiminimax_search(game, state)
        if TIC_TAC_TOE.is_terminal(state):
            assert (value, move) == (TIC_TAC_TOE.utility(state, TIC_TAC_TOE.to_move(state)), None)
            continue
        best, moves = minimax_best_moves(state)
        assert value == best and move in moves, state


def test_whole_slippery_game_value():
    game = SLIPPERY_TIC_TAC_TOE
    with record(limit=90_000, kinds={"result"}, keep=False) as trace:
        value, move = expectiminimax_search(game, game.initial)
    assert round(value, 4) == 0.3347
    assert move == (1, 1)
    assert trace.count("result") == 81_918


def test_search_refuses_a_chance_state():
    with pytest.raises(ValueError, match="chance"):
        expectiminimax_search(SLIPPERY_TIC_TAC_TOE, ("X..", ".o.", "..."))


def test_search_at_a_terminal_state_returns_the_utility():
    state = ("XXX", "OO.", "...")
    assert expectiminimax_search(SLIPPERY_TIC_TAC_TOE, state) == (-1, None)


@pytest.mark.parametrize(
    "p, game_value, centre, corner, edge",
    [
        (0.1, 0.2341, 0.2341, 0.0949, 0.0460),
        (0.2, 0.3347, 0.3347, 0.1654, 0.0974),
        (0.9, 0.1892, 0.1844, 0.1869, 0.1892),
    ],
)
def test_opening_values_table(p, game_value, centre, corner, edge):
    """By symmetry the centre, one corner and one edge stand for all nine openings."""
    game = SlipperyKInARow(p=p)
    start = game.initial
    cells = [(1, 1), (0, 0), (0, 1)]
    opening = [expectiminimax_value(game, game.result(start, c), "X") for c in cells]
    assert [round(v, 4) for v in opening] == [centre, corner, edge]
    assert round(max(opening), 4) == game_value
    if p == 0.9:
        value, move = expectiminimax_search(game, start)
        assert value == pytest.approx(max(opening), abs=1e-9)
        assert move in [(0, 1), (1, 0), (1, 2), (2, 1)]


def test_expectiminimax_against_a_random_opponent():
    game = AgainstRandom(TIC_TAC_TOE, "X")
    assert game.to_move(game.initial) == CHANCE
    state = ("X..", "...", "...")
    value, move = expectiminimax_search(game, state)
    expected = {
        a: expectiminimax_value(game, game.result(state, a), "O") for a in game.actions(state)
    }
    assert value == pytest.approx(max(expected.values()), abs=1e-9)
    assert expected[move] == pytest.approx(value, abs=1e-9)
