"""Self-check for lesson 3.7: expectimax, games with chance.

Run from the repository root:

    uv run pytest modules/03_games_and_csp/07_expectimax

The tests check what every correct expectiminimax does (the values of MAX, MIN and
chance nodes, the perspective of the player to move, a best move, the end of the
game), not one way of writing it: three functions as in the textbook, one function
with a dictionary, or functools.cache all pass. Values are sums of products, so
they are compared within 1e-9, and any move within 1e-9 of the best one is accepted.
"""

import math
import numbers

import pytest

from introai.games import SLIPPERY_TIC_TAC_TOE, AgainstRandom, SlipperyKInARow
from introai.games.examples import (
    TIC_TAC_TOE_POSITIONS,
    expectimax_exercise,
    random_chance_tree,
    scale_exercise,
    squared_leaves,
    worked_chance_tree,
)
from introai.games.kinarow import TIC_TAC_TOE
from introai.games.reference import expectiminimax_value, memoized_minimax_search
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget
from introai.testing.games import optimal_moves
from introai.trace import TraceLimitExceeded, record

LIMIT = 200_000  # calls of game.result during one search
STEP_BUDGET = 30_000_000  # lines executed in task.py during one search
TOLERANCE = 1e-9
PART_A_TOLERANCE = 0.005

TREES = {
    "worked_chance_tree": worked_chance_tree,
    "expectimax_exercise": expectimax_exercise,
    "scale_exercise": scale_exercise,
    "random_tree": lambda: random_chance_tree(3, 4, seed=0),
    "random_deep_tree": lambda: random_chance_tree(2, 6, seed=1),
}
SLIPPERY_POSITIONS = {
    "x_to_move_1": (".O.", "X.X", ".O."),
    "x_to_move_2": ("X.O", "X..", "..O"),
    "x_to_move_3": ("OX.", ".O.", ".X."),
    "o_to_move_1": ("XO.", ".X.", "OX."),
    "o_to_move_2": (".X.", "XOO", "..X"),
    "o_to_move_3": ("XO.", "X..", "OX."),
}
CONVENTION = (
    "the value is for the player to move at `state` (game.to_move(state)); a leaf is "
    "scored with game.utility(leaf, that player); a chance node is worth the sum of "
    "game.probability(s, r) times the value of each outcome r"
)
STALE_HINT = (
    "If many tests fail at once, check also for a table kept from an earlier call "
    "(see test_table_is_new_for_every_call)."
)
TABLE_HINT = (
    "add a transposition table: a dictionary of the positions already solved, made inside "
    "expectiminimax_search (lesson 3.1, Properties, 'Positions repeat')"
)


def search(impl, game, state, limit=LIMIT, hint=None):
    """Call impl.expectiminimax_search(game, state); turn endless runs into hints."""
    failure = None
    try:
        with record(limit=limit, kinds={"result"}), step_budget(impl.__file__, STEP_BUDGET):
            found = impl.expectiminimax_search(game, state)
    except NotImplementedError:
        failure = "expectiminimax_search is not written yet"
    except TraceLimitExceeded:
        failure = hint or (
            f"expectiminimax_search called game.result more than {limit:,} times on a small "
            "position — does every branch stop at a terminal state?"
        )
    except RecursionError:
        failure = "expectiminimax_search recursed too deeply — does it stop at terminal states?"
    except StepBudgetExceeded:
        failure = hint or "expectiminimax_search ran for too long — is there an endless loop?"
    if failure:
        pytest.fail(failure, pytrace=False)
    if not isinstance(found, tuple) or len(found) != 2:
        pytest.fail(
            f"expectiminimax_search must return a pair (value, move), got {found!r}",
            pytrace=False,
        )
    value, _ = found
    if not isinstance(value, numbers.Real) or isinstance(value, bool):
        pytest.fail(f"the value must be a number, got {value!r}", pytrace=False)
    return found


def move_values(game, state):
    """The expected value of every move in ``state`` for the player to move there."""
    player = game.to_move(state)
    return {
        a: expectiminimax_value(game, game.result(state, a), player) for a in game.actions(state)
    }


def check_position(impl, game, state, label):
    """Search one position; fail with a hint when the value or the move is wrong."""
    value, move = search(impl, game, state)
    expected = expectiminimax_value(game, state, game.to_move(state))
    if not math.isclose(value, expected, abs_tol=TOLERANCE):
        pytest.fail(
            f"{label}: expectiminimax_search returned the value {value!r}, which is not right. "
            f"Remember: {CONVENTION}. {STALE_HINT}",
            pytrace=False,
        )
    options = move_values(game, state)
    if move not in options or options[move] < max(options.values()) - TOLERANCE:
        pytest.fail(
            f"{label}: the move {move!r} is not one of the best moves. Return the move whose "
            "value is the one you return.",
            pytrace=False,
        )


def board(state):
    return " / ".join(state)


# --- Part A: expectiminimax by hand ----------------------------------------------------


def test_part_a_values(impl):
    # pytrace=False: no traceback, so pytest cannot print `expected`. Never reveal it.
    tree = expectimax_exercise()
    expected = {node: expectiminimax_value(tree, node, "MAX") for node in tree.children}
    values = impl.EXPECTIMINIMAX_VALUES
    if not isinstance(values, dict):
        pytest.fail("Part A: EXPECTIMINIMAX_VALUES must be a dictionary", pytrace=False)
    missing = sorted(node for node in expected if values.get(node) is None)
    if missing:
        pytest.fail(
            f"Part A: fill in EXPECTIMINIMAX_VALUES for {', '.join(missing)}", pytrace=False
        )
    if not all(
        isinstance(values[node], numbers.Real) and not isinstance(values[node], bool)
        for node in expected
    ):
        pytest.fail("Part A: every value in EXPECTIMINIMAX_VALUES must be a number", pytrace=False)
    wrong = sum(abs(values[node] - expected[node]) > PART_A_TOLERANCE for node in expected)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the {len(expected)} values in EXPECTIMINIMAX_VALUES are not "
            "right yet. Work up from the leaves: a MIN node takes the smallest value of its "
            "children, a chance node the sum of probability times value, and MAX the largest.",
            pytrace=False,
        )


def test_part_a_best_move(impl):
    tree = expectimax_exercise()
    move = impl.BEST_MOVE
    if move is None:
        pytest.fail("Part A: fill in BEST_MOVE in task.py", pytrace=False)
    if move not in tree.actions("A"):
        pytest.fail(f"Part A: BEST_MOVE must be one of {tree.actions('A')}", pytrace=False)
    best = max(tree.actions("A"), key=lambda child: expectiminimax_value(tree, child, "MAX"))
    if move != best:
        pytest.fail(
            "Part A: BEST_MOVE is not right yet — MAX moves to the chance node with the "
            "largest expected value.",
            pytrace=False,
        )


def test_part_a_squared_best_move(impl):
    tree = squared_leaves(scale_exercise())
    move = impl.SQUARED_BEST_MOVE
    if move is None:
        pytest.fail("Part A: fill in SQUARED_BEST_MOVE in task.py", pytrace=False)
    if move not in tree.actions("A"):
        pytest.fail(f"Part A: SQUARED_BEST_MOVE must be one of {tree.actions('A')}", pytrace=False)
    best = max(tree.actions("A"), key=lambda child: expectiminimax_value(tree, child, "MAX"))
    if move != best:
        pytest.fail(
            "Part A: SQUARED_BEST_MOVE is not right yet — square every leaf first, then "
            "compute both chance nodes again.",
            pytrace=False,
        )


# --- Part B: trees with chance nodes ---------------------------------------------------


@pytest.mark.parametrize("name", TREES)
def test_values_on_chance_trees(impl, name):
    tree = TREES[name]()
    decision_nodes = [n for n in tree.children if tree.to_move(n) in ("MAX", "MIN")]
    wrong_values, wrong_moves = [], []
    for node in decision_nodes:
        value, move = search(impl, tree, node)
        expected = expectiminimax_value(tree, node, tree.to_move(node))
        if not math.isclose(value, expected, abs_tol=TOLERANCE):
            wrong_values.append((node, value))
        options = move_values(tree, node)
        if move not in options or options[move] < max(options.values()) - TOLERANCE:
            wrong_moves.append((node, move))
    if wrong_values:
        node, value = wrong_values[0]
        pytest.fail(
            f"expectiminimax_search returned a wrong value at {len(wrong_values)} of the "
            f"{len(decision_nodes)} MAX and MIN nodes of {name}, for example {value!r} at "
            f"{node!r} (a {tree.to_move(node)} node). Remember: {CONVENTION}. Chance is not "
            "an opponent: it does not pick the worst outcome, and its outcomes are not "
            f"equally likely unless the probabilities say so. {STALE_HINT}",
            pytrace=False,
        )
    if wrong_moves:
        node, move = wrong_moves[0]
        pytest.fail(
            f"at {len(wrong_moves)} nodes of {name} the move is not a best one, for example "
            f"{move!r} at {node!r}. Return the move whose value is the one you return.",
            pytrace=False,
        )


def test_min_to_move_subtree(impl):
    tree = worked_chance_tree().subtree("E")
    value, move = search(impl, tree, "E")
    if not math.isclose(value, -3, abs_tol=TOLERANCE):
        pytest.fail(
            f"started at the MIN node E of the worked tree, expectiminimax_search returned "
            f"{value!r}. MIN moves there, so {CONVENTION}: for MIN a leaf worth 3 to MAX is "
            "worth −3.",
            pytrace=False,
        )
    assert move == "E2", f"at E, MIN's best move is E2 (worth 3 to MAX), not {move!r}"


# --- Part B: slippery tic-tac-toe ------------------------------------------------------


@pytest.mark.parametrize("key", SLIPPERY_POSITIONS)
def test_slippery_positions(impl, key):
    state = SLIPPERY_POSITIONS[key]
    game = SLIPPERY_TIC_TAC_TOE
    check_position(impl, game, state, f"in {board(state)} ({game.to_move(state)} to move, p = 0.2)")


@pytest.mark.parametrize("key", sorted(TIC_TAC_TOE_POSITIONS))
def test_no_slip_is_minimax(impl, key):
    state = TIC_TAC_TOE_POSITIONS[key]
    game = SlipperyKInARow(p=0.0)
    value, move = search(impl, game, state)
    minimax, _ = memoized_minimax_search(TIC_TAC_TOE, state)
    if not math.isclose(value, minimax, abs_tol=TOLERANCE):
        pytest.fail(
            f"with p = 0 no mark slips, so expectiminimax is minimax: in {board(state)} the "
            f"value is {minimax}, not {value!r}",
            pytrace=False,
        )
    if move not in optimal_moves(TIC_TAC_TOE, state):
        pytest.fail(
            f"with p = 0 in {board(state)}, {move!r} is not one of minimax's best moves",
            pytrace=False,
        )


@pytest.mark.parametrize(
    "state, random_side",
    [
        (("X..", "...", "..."), "X"),
        (TIC_TAC_TOE_POSITIONS["o_to_move"], "X"),
        (TIC_TAC_TOE_POSITIONS["block"], "O"),
    ],
    ids=["after_x_in_a_corner", "o_to_move", "block"],
)
def test_random_opponent_positions(impl, state, random_side):
    game = AgainstRandom(TIC_TAC_TOE, random_side)
    check_position(impl, game, state, f"in {board(state)} against a random {random_side}")


def test_whole_game(impl):
    game = SLIPPERY_TIC_TAC_TOE
    hint = (
        f"the whole slippery game needs more than {LIMIT:,} calls of game.result without a "
        f"table: {TABLE_HINT}"
    )
    value, move = search(impl, game, game.initial, hint=hint)
    expected = expectiminimax_value(game, game.initial, "X")
    if not math.isclose(value, expected, abs_tol=TOLERANCE):
        pytest.fail(
            f"the value of the empty board for X is about {expected:.4f}, not {value!r}",
            pytrace=False,
        )
    options = move_values(game, game.initial)
    if options.get(move, -math.inf) < max(options.values()) - TOLERANCE:
        pytest.fail(f"on the empty board {move!r} is not a best opening", pytrace=False)


def test_table_is_new_for_every_call(impl):
    stale = (
        "a dictionary kept between calls (at module level, or as a default argument) "
        "returns values from another game or for the other player: make the table inside "
        "expectiminimax_search, so that every call starts with an empty one"
    )
    state = SLIPPERY_POSITIONS["o_to_move_1"]
    for p in (0.2, 0.5):
        game = SlipperyKInARow(p=p)
        value, _ = search(impl, game, state)
        if not math.isclose(value, expectiminimax_value(game, state, "O"), abs_tol=TOLERANCE):
            pytest.fail(f"searched with p = {p} after another search: {stale}", pytrace=False)
    game = SlipperyKInARow(p=0.2)
    first = SLIPPERY_POSITIONS["x_to_move_2"]
    after = game.result(game.result(first, (1, 1)), (1, 1))
    for state in (first, after):
        value, _ = search(impl, game, state)
        player = game.to_move(state)
        if not math.isclose(value, expectiminimax_value(game, state, player), abs_tol=TOLERANCE):
            pytest.fail(f"{board(state)} with {player} to move: {stale}", pytrace=False)


# --- Part B: the end of the game -------------------------------------------------------


@pytest.mark.parametrize(
    "rows, value",
    [(["XXX", "OO.", "..."], -1), (["XOX", "XOO", "OXX"], 0)],
    ids=["x_has_won", "full_board"],
)
def test_terminal_state(impl, rows, value):
    state = SLIPPERY_TIC_TAC_TOE.from_rows(rows)
    found = search(impl, SLIPPERY_TIC_TAC_TOE, state)
    assert found == (value, None), (
        f"the game is over in {board(state)}: return ({value}, None) — the utility for the "
        f"player to move ({SLIPPERY_TIC_TAC_TOE.to_move(state)}) and no move. Got {found!r}"
    )


def test_task_does_not_import_reference_search(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the search yourself instead of importing the "
        "course's reference version"
    )
