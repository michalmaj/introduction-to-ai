"""Self-check for lesson 3.8: Monte Carlo tree search.

Run from the repository root:

    uv run pytest modules/03_games_and_csp/08_mcts

Each of the four phases is checked on its own, on small trees whose statistics are
known exactly. The whole search is random, so it is checked with fixed seeds: the
same seed must give the same tree, and in positions with one good move the search
must find it in at least 9 of 10 seeds (the course's version finds it in all 10).
"""

import math
import numbers
import random

import pytest

from introai.games.examples import MCTS_EXAMPLES, MCTS_POSITIONS
from introai.games.kinarow import TIC_TAC_TOE, KInARow
from introai.games.mcts import Node
from introai.games.reference import backpropagate as reference_backpropagate
from introai.games.reference import expand as reference_expand
from introai.games.reference import mcts_search as reference_mcts_search
from introai.games.reference import select as reference_select
from introai.games.reference import simulate as reference_simulate
from introai.games.reference import ucb1 as reference_ucb1
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget
from introai.testing.games import optimal_moves
from introai.trace import TraceLimitExceeded, record

LIMIT = 100_000  # calls of game.result during one call
STEP_BUDGET = 5_000_000  # lines executed in task.py during one call
SQRT2 = math.sqrt(2)
PART_A_TOLERANCE = 0.005
FIVE = KInARow(5, 5, 4)
WIN_IN_ONE = (".....", ".O...", ".XXX.", "..O..", "...O.")
ONE_LEFT = ("XOX", "OXO", "OX.")  # X to move; the last move wins


def innermost_function(error):
    """The name of the function in which error was raised."""
    tb = error.__traceback__
    while tb.tb_next is not None:
        tb = tb.tb_next
    return tb.tb_frame.f_code.co_name


def call(impl, name, *args, limit=LIMIT):
    """Call impl.<name>(*args); turn a missing, endless or crashing function into a hint."""
    failure = None
    try:
        with record(limit=limit, kinds={"result"}), step_budget(impl.__file__, STEP_BUDGET):
            return getattr(impl, name)(*args)
    except NotImplementedError:
        failure = f"{name} is not written yet"
    except TraceLimitExceeded:
        failure = (
            f"{name} called game.result more than {limit:,} times — does every playout stop "
            "at a terminal state, and does the loop run only `iterations` times?"
        )
    except RecursionError:
        failure = f"{name} recursed too deeply — does it stop?"
    except ValueError as error:
        failure = f"{name} raised ValueError: {error}"
        if str(error).startswith(("max()", "min()")):
            where = innermost_function(error)
            failure = f"{where} called max() or min() on an empty list."
            if where == "select":
                failure += (
                    " A terminal node has no children to choose from: SELECT must stop at a "
                    "node with untried moves or with no children."
                )
            elif where == "mcts_search":
                failure += (
                    " When the root itself is terminal there are no moves to choose from: "
                    "return (None, root)."
                )
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long — is there a loop that never ends? SELECT must stop at "
            "a node with untried moves or with no children (a terminal node)."
        )
    pytest.fail(failure, pytrace=False)


def child(node, move):
    return next(c for c in node.children if c.move == move)


def stats(node):
    return (node.total, node.visits)


def nodes(root):
    stack = [root]
    while stack:
        node = stack.pop()
        yield node
        stack += node.children


def fresh(state=None):
    return Node(TIC_TAC_TOE, TIC_TAC_TOE.initial if state is None else state)


def path_names(node):
    names = []
    while node is not None:
        names.append(node.state)
        node = node.parent
    return names[::-1]


# --- Part A: one iteration by hand -----------------------------------------------------


def expected_path():
    _, root = MCTS_EXAMPLES["mcts_exercise"]()
    return path_names(reference_select(root))


def test_part_a_ucb(impl):
    # pytrace=False: no traceback, so pytest cannot print `expected`. Never reveal it.
    _, root = MCTS_EXAMPLES["mcts_exercise"]()
    expected = {c.state: reference_ucb1(c) for c in root.children}
    given = impl.UCB_AT_ROOT
    if not isinstance(given, dict):
        pytest.fail("Part A: UCB_AT_ROOT must be a dictionary", pytrace=False)
    missing = sorted(name for name in expected if given.get(name) is None)
    if missing:
        pytest.fail(f"Part A: fill in UCB_AT_ROOT for {', '.join(missing)}", pytrace=False)
    if not all(
        isinstance(given[n], numbers.Real) and not isinstance(given[n], bool) for n in expected
    ):
        pytest.fail("Part A: every value in UCB_AT_ROOT must be a number", pytrace=False)
    wrong = sum(abs(given[n] - expected[n]) > PART_A_TOLERANCE for n in expected)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 3 values in UCB_AT_ROOT are not right yet. UCB1 is the "
            "node's total divided by its visits, plus √2 times the square root of ln(the "
            "root's visits) divided by the node's visits.",
            pytrace=False,
        )


def test_part_a_path(impl):
    path = impl.SELECTED_PATH
    if path is None:
        pytest.fail("Part A: fill in SELECTED_PATH in task.py", pytrace=False)
    if not isinstance(path, list | tuple) or not all(isinstance(n, str) for n in path):
        pytest.fail(
            'Part A: SELECTED_PATH must be a list of node names, like ["A", "B"]', pytrace=False
        )
    if list(path) != expected_path():
        pytest.fail(
            "Part A: SELECTED_PATH is not right yet. Start at the root A; while the node has "
            "no untried moves, move to the child with the largest UCB1, and stop at the first "
            "node that has untried moves.",
            pytrace=False,
        )


def test_part_a_stats_after(impl):
    game, root = MCTS_EXAMPLES["mcts_exercise"]()
    leaf = reference_select(root)
    new = reference_expand(game, leaf)
    reference_backpropagate(game, new, reference_simulate(game, new.state, random.Random(0)))
    expected = {n.state: stats(n) for n in nodes(root) if n is not root}
    drawn = sorted(name for name in expected if name != new.state)
    given = impl.STATS_AFTER
    if given is None:
        pytest.fail("Part A: fill in STATS_AFTER in task.py", pytrace=False)
    if not isinstance(given, dict):
        pytest.fail("Part A: STATS_AFTER must be a dictionary", pytrace=False)
    path = impl.SELECTED_PATH
    if path is None or list(path) != expected_path():
        pytest.fail(
            "Part A: fix SELECTED_PATH first: an iteration changes statistics only along "
            "the path SELECT takes and in the node EXPAND adds.",
            pytrace=False,
        )
    missing = [name for name in drawn if name not in given]
    if missing:
        pytest.fail(f"Part A: add STATS_AFTER entries for {', '.join(missing)}", pytrace=False)
    if set(given) != set(expected):
        pytest.fail(
            f"Part A: STATS_AFTER needs an entry for each of the {len(drawn)} drawn nodes "
            "below the root and one for the node EXPAND adds: the first untried move of the "
            "node where SELECT stops. Its entry is not there yet, or there are extra entries.",
            pytrace=False,
        )
    if not all(
        isinstance(given[n], list | tuple)
        and len(given[n]) == 2
        and all(isinstance(x, numbers.Real) and not isinstance(x, bool) for x in given[n])
        for n in expected
    ):
        pytest.fail(
            "Part A: every entry of STATS_AFTER must be a pair (total, visits)", pytrace=False
        )
    wrong = sum(
        abs(given[n][0] - expected[n][0]) > PART_A_TOLERANCE or given[n][1] != expected[n][1]
        for n in expected
    )
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the {len(expected)} entries in STATS_AFTER are not right yet. "
            "Every node from the new one up to the root gets one more visit, and its total "
            "gets the reward of the player who chose the move into it: the player to move at "
            "its parent. A win is worth 1, a draw 0.5 and a loss 0. Nodes off the path keep "
            "their statistics.",
            pytrace=False,
        )


# --- Part B: ucb1 ----------------------------------------------------------------------


def stats_node(total, visits, parent_visits):
    parent = fresh()
    parent.visits = parent_visits
    node = Node(TIC_TAC_TOE, TIC_TAC_TOE.result(parent.state, (1, 1)), parent=parent, move=(1, 1))
    node.total, node.visits = total, visits
    parent.children.append(node)
    return node


@pytest.mark.parametrize(
    "total, visits, parent_visits, c",
    [(3, 4, 10, SQRT2), (0, 1, 4, SQRT2), (2.5, 5, 17, 0.5), (1, 3, 3, 0.0), (7, 9, 100, 2.0)],
)
def test_ucb1_formula(impl, total, visits, parent_visits, c):
    node = stats_node(total, visits, parent_visits)
    expected = total / visits + c * math.sqrt(math.log(parent_visits) / visits)
    found = call(impl, "ucb1", node, c)
    if not isinstance(found, numbers.Real) or not math.isclose(found, expected, abs_tol=1e-9):
        pytest.fail(
            f"ucb1 of a node with total {total} and {visits} visits, whose parent has "
            f"{parent_visits} visits, with c = {c:.3f}, should be {expected:.4f}, not {found!r}. "
            "UCB1 = U/N + c·√(ln N(parent) / N): the average reward plus the exploration term.",
            pytrace=False,
        )


def test_ucb1_uses_the_parents_visits(impl):
    few, many = stats_node(2, 4, 10), stats_node(2, 4, 1000)
    a, b = call(impl, "ucb1", few, SQRT2), call(impl, "ucb1", many, SQRT2)
    if not math.isclose(
        b - a, SQRT2 * (math.sqrt(math.log(1000) / 4) - math.sqrt(math.log(10) / 4)), abs_tol=1e-9
    ):
        pytest.fail(
            "two nodes with the same statistics, whose parents have 10 and 1000 visits, must "
            "differ in the exploration term: the logarithm is of the parent's visits, "
            "node.parent.visits, not of the node's own.",
            pytrace=False,
        )


# --- Part B: select --------------------------------------------------------------------


def ucb1_is_wrong(impl):
    node = stats_node(3, 4, 10)
    try:
        found = impl.ucb1(node, SQRT2)
    except Exception:  # the student's code may fail in any way
        return True
    expected = 0.75 + SQRT2 * math.sqrt(math.log(10) / 4)
    return not isinstance(found, numbers.Real) or not math.isclose(found, expected, abs_tol=1e-9)


def select_problem(root, chosen, c):
    """What is wrong with ``chosen`` as SELECT's answer from ``root``, or None."""
    if not isinstance(chosen, Node):
        return f"select must return a Node, got {chosen!r}"
    path = []
    node = chosen
    while node is not root:
        if node is None:
            return "select returned a node that is not below the node it was given"
        path.append(node)
        node = node.parent
    for node in reversed(path):
        parent = node.parent
        if parent.untried:
            return f"select went below a node that still has untried moves ({parent!r})"
        best = max(reference_ucb1(c2, c) for c2 in parent.children)
        if reference_ucb1(node, c) < best - 1e-12:
            return (
                f"at {parent!r} select went to {node!r}, which is not the child with the "
                "largest UCB1"
            )
    if not chosen.untried and chosen.children:
        return f"select stopped at {chosen!r}, which has no untried moves but has children"
    return None


def grown_trees():
    for iterations, seed in [(20, 0), (60, 1), (150, 2), (400, 3)]:
        yield (
            f"{iterations} iterations, seed {seed}",
            reference_mcts_search(TIC_TAC_TOE, TIC_TAC_TOE.initial, iterations, seed)[1],
        )


def test_select_follows_the_largest_ucb(impl):
    _, root = MCTS_EXAMPLES["mcts_worked"]()
    cases = [("the worked example", root, SQRT2)]
    cases += [(name, tree, SQRT2) for name, tree in grown_trees()]
    cases += [(name + ", c = 0.5", tree, 0.5) for name, tree in grown_trees()]
    for name, tree, c in cases:
        chosen = call(impl, "select", tree, c)
        problem = select_problem(tree, chosen, c)
        if problem:
            if ucb1_is_wrong(impl):
                problem = "select chooses children by UCB1: make test_ucb1_formula pass first"
            pytest.fail(f"in {name}: {problem}", pytrace=False)
    chosen = call(impl, "select", root, SQRT2)
    if path_names(chosen) != ["A", "B", "E"]:
        pytest.fail(
            f"in the worked example select should stop at E (path A → B → E), not at "
            f"{chosen.state!r}: below the root it keeps going while the node has no untried moves",
            pytrace=False,
        )


def test_select_stops_at_a_node_with_untried_moves(impl):
    root = fresh()
    if call(impl, "select", root, SQRT2) is not root:
        pytest.fail(
            "a new root has untried moves, so select must return the root itself", pytrace=False
        )
    _, root = reference_mcts_search(TIC_TAC_TOE, TIC_TAC_TOE.initial, 9, 0)
    chosen = call(impl, "select", root, SQRT2)
    if not isinstance(chosen, Node) or chosen.parent is not root:
        pytest.fail(
            "after 9 iterations every child of the root has been added once and each still has "
            "untried moves, so select must stop at one of the root's children",
            pytrace=False,
        )


def test_select_stops_at_a_terminal_node(impl):
    top = fresh(ONE_LEFT)
    end = reference_expand(TIC_TAC_TOE, top)
    reference_backpropagate(TIC_TAC_TOE, end, end.state)
    chosen = call(impl, "select", top, SQRT2)
    if chosen is not end:
        pytest.fail(
            "below a node whose only child ends the game, select must stop at that terminal "
            f"child (no untried moves, no children); got {chosen!r}",
            pytrace=False,
        )


# --- Part B: expand --------------------------------------------------------------------


def test_expand_adds_one_untried_child(impl):
    node = fresh(("X..", ".O.", "..."))
    for round_ in (1, 2):
        before = list(node.untried)
        new = call(impl, "expand", TIC_TAC_TOE, node)
        if not isinstance(new, Node):
            pytest.fail(f"expand must return the new Node, got {new!r}", pytrace=False)
        problems = []
        if new.move not in before:
            problems.append(f"its move {new.move!r} was not one of the untried moves")
        if new.move in node.untried or len(node.untried) != len(before) - 1:
            problems.append("its move must be removed from the parent's untried list")
        if len(node.children) != round_ or not any(c is new for c in node.children):
            problems.append("it must be added to the parent's children")
        if new.parent is not node:
            problems.append("its parent must be the node being expanded")
        if new.move in before and new.state != TIC_TAC_TOE.result(node.state, new.move):
            problems.append("its state must be game.result(parent state, move)")
        if new.visits != 0 or new.total != 0:
            problems.append("it starts with 0 visits and a total of 0")
        if problems:
            pytest.fail("the node expand returned is wrong: " + "; ".join(problems), pytrace=False)


def test_expand_returns_a_terminal_node_unchanged(impl):
    over = fresh(("XXX", "OO.", "..."))
    found = call(impl, "expand", TIC_TAC_TOE, over)
    if found is not over or over.children:
        pytest.fail(
            "a terminal node has no untried moves: expand must return the node itself and add "
            "no children",
            pytrace=False,
        )


# --- Part B: simulate ------------------------------------------------------------------


def test_simulate_ends_in_a_terminal_state(impl):
    for seed in range(10):
        end = call(impl, "simulate", TIC_TAC_TOE, TIC_TAC_TOE.initial, random.Random(seed))
        if end not in TIC_TAC_TOE_STATES or not TIC_TAC_TOE.is_terminal(end):
            pytest.fail(
                f"simulate must return the terminal state where the game ended, got {end!r}",
                pytrace=False,
            )
    over = ("XXX", "OO.", "...")
    if call(impl, "simulate", TIC_TAC_TOE, over, random.Random(0)) != over:
        pytest.fail("from a terminal state simulate must return that state", pytrace=False)


def test_simulate_uses_only_the_given_rng(impl):
    random.seed(1)
    first = call(impl, "simulate", TIC_TAC_TOE, TIC_TAC_TOE.initial, random.Random(5))
    random.seed(2)
    again = call(impl, "simulate", TIC_TAC_TOE, TIC_TAC_TOE.initial, random.Random(5))
    if first != again:
        pytest.fail(
            "two playouts with random.Random(5) ended differently: simulate must choose every "
            "move with the rng it is given, not with the random module",
            pytrace=False,
        )
    ends = {
        call(impl, "simulate", TIC_TAC_TOE, TIC_TAC_TOE.initial, random.Random(seed))
        for seed in range(20)
    }
    if len(ends) == 1:
        pytest.fail(
            "20 playouts with different seeds all ended the same way: are the moves random?",
            pytrace=False,
        )


def test_simulate_picks_moves_uniformly(impl):
    state = TIC_TAC_TOE.from_rows(["XOX", "OXX", "O.."])  # O to move: (2, 1) or (2, 2)
    blocked = 0
    for seed in range(2000):
        end = call(impl, "simulate", TIC_TAC_TOE, state, random.Random(seed))
        blocked += end[2][2] == "O"
    share = blocked / 2000
    if abs(share - 0.5) > 0.05:
        pytest.fail(
            f"with two moves to choose from, the first move of a playout should be each of them "
            f"about half the time; one of them came {share:.0%} of the time. Choose uniformly, "
            "for example with rng.choice(game.actions(state)).",
            pytrace=False,
        )


# --- Part B: backpropagate -------------------------------------------------------------


def four_node_path():
    """root (X to move) → X moved → O moved → X moved, built without the student's code."""
    root = fresh()
    nodes_ = [root]
    for move in [(1, 1), (0, 0), (2, 2)]:
        parent = nodes_[-1]
        parent.untried.remove(move)
        new = Node(TIC_TAC_TOE, TIC_TAC_TOE.result(parent.state, move), parent=parent, move=move)
        parent.children.append(new)
        nodes_.append(new)
    return nodes_


@pytest.mark.parametrize(
    "end, x_reward, o_reward",
    [
        (("OOX", "OX.", "X.X"), 1.0, 0.0),
        (("OXO", "OXX", "XOX"), 0.5, 0.5),
        (("OOO", ".X.", "X.X"), 0.0, 1.0),
    ],
    ids=["x_wins", "draw", "o_wins"],
)
def test_backpropagate_win_draw_loss(impl, end, x_reward, o_reward):
    root, x1, o1, x2 = four_node_path()
    call(impl, "backpropagate", TIC_TAC_TOE, x2, end)
    expected = {
        "X's move": (x_reward, 1),
        "O's reply": (o_reward, 1),
        "X's second move": (x_reward, 1),
    }
    found = {"X's move": stats(x1), "O's reply": stats(o1), "X's second move": stats(x2)}
    wrong = [name for name in expected if found[name] != expected[name]]
    if wrong:
        name = wrong[0]
        pytest.fail(
            f"after one playout that ended in {' / '.join(end)}, the node of {name} should be "
            f"{expected[name][0]}/{expected[name][1]} (total/visits), not "
            f"{found[name][0]}/{found[name][1]}. A node's total is the reward of the player who "
            "made the move into it: 1 for a win, 0.5 for a draw, 0 for a loss.",
            pytrace=False,
        )
    if root.visits != 1:
        pytest.fail(
            f"the root must get one visit per playout too, not {root.visits}", pytrace=False
        )


def test_backpropagate_counts_the_root(impl):
    root = fresh(("XXX", "OO.", "..."))
    for _ in range(3):
        call(impl, "backpropagate", TIC_TAC_TOE, root, root.state)
    if root.visits != 3:
        pytest.fail(
            f"three playouts counted at a root that is terminal should give it 3 visits, not "
            f"{root.visits}: the walk to the root includes the node it starts from",
            pytrace=False,
        )


# --- Part B: mcts_search ---------------------------------------------------------------


def search(impl, game, state, iterations, seed):
    found = call(impl, "mcts_search", game, state, iterations, seed)
    if not isinstance(found, tuple) or len(found) != 2 or not isinstance(found[1], Node):
        pytest.fail(
            f"mcts_search must return a pair (move, root Node), got {found!r}", pytrace=False
        )
    return found


def test_mcts_invariants(impl):
    move, root = search(impl, TIC_TAC_TOE, TIC_TAC_TOE.initial, 200, 0)
    if root.visits != 200 or sum(c.visits for c in root.children) != 200:
        pytest.fail(
            f"after 200 iterations the root should have 200 visits and its children 200 in "
            f"total; got {root.visits} and {sum(c.visits for c in root.children)}",
            pytrace=False,
        )
    for node in nodes(root):
        moves = sorted([c.move for c in node.children] + list(node.untried))
        legal = (
            [] if TIC_TAC_TOE.is_terminal(node.state) else sorted(TIC_TAC_TOE.actions(node.state))
        )
        if moves != legal:
            pytest.fail(
                f"in {node!r} the children and untried moves are not the legal moves", pytrace=False
            )
        if node is not root and not TIC_TAC_TOE.is_terminal(node.state):
            if node.visits != 1 + sum(c.visits for c in node.children):
                pytest.fail(
                    f"{node!r} has {node.visits} visits, but its children have "
                    f"{sum(c.visits for c in node.children)}: every iteration through a node "
                    "either adds one of its children or goes on to one of them, except its "
                    "own first playout",
                    pytrace=False,
                )
    most = max(c.visits for c in root.children)
    average = max(c.total / c.visits for c in root.children)
    chosen = next((c for c in root.children if c.move == move), None)
    if chosen is None or (chosen.visits != most and chosen.total / chosen.visits < average - 1e-12):
        pytest.fail(
            "mcts_search must return the move of the root's most visited child", pytrace=False
        )


def test_mcts_is_reproducible(impl):
    first = search(impl, TIC_TAC_TOE, TIC_TAC_TOE.initial, 300, 4)
    again = search(impl, TIC_TAC_TOE, TIC_TAC_TOE.initial, 300, 4)
    if first[0] != again[0] or [stats(c) for c in first[1].children] != [
        stats(c) for c in again[1].children
    ]:
        pytest.fail(
            "two searches with seed 4 grew different trees: make random.Random(seed) once in "
            "mcts_search, pass it to simulate, and use no other source of randomness",
            pytrace=False,
        )


def test_mcts_uses_the_exploration_constant(impl):
    _, greedy = search_with_c(impl, 0.0)
    _, curious = search_with_c(impl, 3.0)
    if [stats(c) for c in greedy.children] == [stats(c) for c in curious.children]:
        pytest.fail(
            "mcts_search with c = 0 and with c = 3 grew the same tree: pass c on to select "
            "(and from select to ucb1), so that the exploration constant has an effect",
            pytrace=False,
        )


def search_with_c(impl, c):
    found = call(impl, "mcts_search", TIC_TAC_TOE, TIC_TAC_TOE.initial, 200, 0, c)
    if not isinstance(found, tuple) or len(found) != 2 or not isinstance(found[1], Node):
        pytest.fail(
            f"mcts_search must return a pair (move, root Node), got {found!r}", pytrace=False
        )
    return found


@pytest.mark.parametrize("name", sorted(MCTS_POSITIONS))
def test_mcts_finds_the_only_good_move(impl, name):
    state = MCTS_POSITIONS[name]
    (best,) = optimal_moves(TIC_TAC_TOE, state)
    found = [search(impl, TIC_TAC_TOE, state, 1000, seed)[0] for seed in range(10)]
    hits = found.count(best)
    if hits < 9:
        board = " / ".join(state)
        pytest.fail(
            f"in {board} ({TIC_TAC_TOE.to_move(state)} to move) only {best} does not lose, and "
            f"with 1000 iterations mcts_search found it in {hits} of 10 seeds (at least 9 are "
            "needed). Check the perspective: a node's total counts the rewards of the player "
            "who moved into it, not of the player at the root.",
            pytrace=False,
        )


def test_mcts_takes_a_win_on_five_by_five(impl):
    wins = {(2, 0), (2, 4)}
    found = [search(impl, FIVE, WIN_IN_ONE, 1000, seed)[0] for seed in range(10)]
    hits = sum(move in wins for move in found)
    if hits < 9:
        pytest.fail(
            f"on the 5 × 5 board X wins at once with (2, 0) or (2, 4); with 1000 iterations "
            f"mcts_search found such a move in {hits} of 10 seeds (at least 9 are needed)",
            pytrace=False,
        )


def test_mcts_at_the_end_of_the_game(impl):
    move, root = search(impl, TIC_TAC_TOE, ("XXX", "OO.", "..."), 5, 0)
    if move is not None:
        pytest.fail(f"the game is over, so there is no move to return: got {move!r}", pytrace=False)


def test_task_does_not_import_reference_search(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the search yourself instead of importing the "
        "course's reference version"
    )


def reachable_states():
    seen, stack = set(), [TIC_TAC_TOE.initial]
    while stack:
        state = stack.pop()
        if state not in seen:
            seen.add(state)
            if not TIC_TAC_TOE.is_terminal(state):
                stack += [TIC_TAC_TOE.result(state, a) for a in TIC_TAC_TOE.actions(state)]
    return frozenset(seen)


TIC_TAC_TOE_STATES = reachable_states()
