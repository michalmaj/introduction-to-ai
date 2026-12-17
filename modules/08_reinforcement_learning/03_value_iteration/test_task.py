"""Self-check for lesson 8.3: Value iteration.

Run from the repository root:

    uv run pytest modules/08_reinforcement_learning/03_value_iteration

Part A answers are compared with the course's numbers: the action and the number of sweeps
exactly, the numbers within ±0.002. Part B is compared with the course's planning on the
slippery hall and with the lesson's table for the 4 × 3 world: one backup, the values,
the stop rule, terminal states at 0, and the expected cost of the extracted policy (any
equally good policy passes). Updating the values in place is accepted too; the number
of sweeps is compared only on halls without slip, where both ways give the same count.
"""

import math

import pytest

from introai.reinforcement.examples import bellman_exercise, bellman_worked, sweeps_exercise
from introai.reinforcement.gridworld import aima_cell, aima_world
from introai.reinforcement.hall import ACTIONS, Hall, HallMap, Outcome, load_hall
from introai.reinforcement.planning import policy_values
from introai.reinforcement.planning import value_iteration as course_value_iteration
from introai.testing.ast_checks import find_imports, find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 20_000_000  # lines executed in task.py during one call


def guarded(impl, name, thunk):
    """Run thunk() (which calls impl.<name>). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return thunk()
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except KeyError as error:
        failure = (
            f"{name} raised KeyError {error} on an ordinary case. values has an entry for "
            "every state in mdp.states; the next state of an outcome with done = True may "
            "have none, because nothing follows the end of an episode: leave out "
            "γ · values[next_state] for such an outcome."
        )
    except (IndexError, TypeError, ValueError, AttributeError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}) on an ordinary case. An MDP has "
            "states (a list), actions (a tuple), outcomes(state, action) (a list of outcomes "
            "with .probability, .next_state, .reward and .done) and is_terminal(state)."
        )
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). "
            "Does value_iteration stop after the first sweep whose largest change is below "
            "tol?"
        )
    pytest.fail(failure, pytrace=False)


def run(impl, name, *args):
    return guarded(impl, name, lambda: getattr(impl, name)(*args))


class TableMDP:
    """A small MDP given as a table {(state, action): [outcomes]}."""

    def __init__(self, table, terminal=(), actions=("N", "E", "S", "W")):
        self.table = table
        self.actions = tuple(actions)
        self.terminal = set(terminal)
        states = {s for s, _ in table} | set(terminal)
        states |= {o.next_state for outs in table.values() for o in outs if not o.done}
        self.states = sorted(states)

    def outcomes(self, state, action):
        return list(self.table.get((state, action), [Outcome(1.0, state, -1.0, False)]))

    def is_terminal(self, state):
        return state in self.terminal


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    ex, rows = bellman_exercise(), sweeps_exercise().rows()
    wrong = 0
    for name, expected in (("Q_NORTH", ex.q("N")), ("Q_EAST", ex.q("E"))):
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int | float):
            pytest.fail(f"Part A: {name} is a number such as -1.234", pytrace=False)
        wrong += abs(value - expected) > 0.002
    best = impl.BEST_ACTION
    if best is None:
        pytest.fail("Part A: fill in BEST_ACTION", pytrace=False)
    if best not in ACTIONS:
        pytest.fail('Part A: BEST_ACTION is one of "N", "E", "S", "W"', pytrace=False)
    wrong += best != ex.best()
    after = impl.AFTER_SWEEP_5
    if after is None:
        pytest.fail("Part A: fill in AFTER_SWEEP_5", pytrace=False)
    if (
        not isinstance(after, tuple | list)
        or len(after) != 4
        or any(isinstance(v, bool) or not isinstance(v, int | float) for v in after)
    ):
        pytest.fail(
            "Part A: AFTER_SWEEP_5 is a tuple of four numbers, the values of the cells from "
            "left to right, e.g. (-1.5, -2.5, -0.5, -3.5)",
            pytrace=False,
        )
    wrong += any(abs(a - b) > 0.002 for a, b in zip(after, rows[4].values, strict=True))
    sweeps = impl.SWEEPS
    if sweeps is None:
        pytest.fail("Part A: fill in SWEEPS", pytrace=False)
    if isinstance(sweeps, bool) or not isinstance(sweeps, int):
        pytest.fail("Part A: SWEEPS is a whole number", pytrace=False)
    wrong += sweeps != len(rows)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 5 answers are not right yet. Q is a sum over the "
            "outcomes of probability · (reward + γ · value of the next cell), and a slide "
            "into a puddle gives only its reward, because the episode ends there. A sweep "
            "computes every cell from the values of the previous sweep, and value iteration "
            "stops after the first sweep that changes no value: that sweep counts too.",
            pytrace=False,
        )


# --- Part B: action_value -------------------------------------------------------------------


def check_q(impl, mdp, values, state, action, gamma, expected, why):
    got = run(impl, "action_value", mdp, values, state, action, gamma)
    if isinstance(got, bool) or not isinstance(got, int | float):
        pytest.fail(f"action_value returned {got!r}: return a number", pytrace=False)
    if abs(got - expected) > 1e-9:
        pytest.fail(
            f"action_value(…, state={state!r}, action={action!r}, gamma={gamma}) returned "
            f"{round(got, 9)!r}, expected {round(expected, 9)!r}: {why}",
            pytrace=False,
        )


def test_action_value_examples(impl):
    ex = bellman_worked()
    hall = Hall(HallMap.from_text(ex.map_text), slip=ex.slip)
    values = dict.fromkeys(hall.states, 0.0)
    values.update(ex.hall_values())
    for action in ACTIONS:
        check_q(
            impl, hall, values, ex.cell, action, 1.0, ex.q(action),
            "Q(s, a) = Σ probability · (reward + γ · values[next_state]) over the outcomes "
            "of the action, slips and bumps into the wall included (the worked example of "
            "the lesson)",
        )  # fmt: skip
    deterministic = TableMDP({("a", "E"): [Outcome(1.0, "b", -2.0, False)]})
    check_q(
        impl, deterministic, {"a": -1.0, "b": -7.0}, "a", "E", 1.0, -9.0,
        "one sure outcome: its reward plus the value of the next state",
    )  # fmt: skip
    check_q(
        impl, deterministic, {"a": -1.0, "b": -7.0}, "a", "E", 0.9, -2.0 + 0.9 * -7.0,
        "γ multiplies the value of the next state, not the reward",
    )  # fmt: skip
    slippery = TableMDP({
        ("a", "N"): [Outcome(0.6, "b", -1.0, False), Outcome(0.3, "c", -1.0, False),
                     Outcome(0.1, "end", -20.0, True)],
    })  # fmt: skip
    check_q(
        impl, slippery, {"a": 0.0, "b": -3.5, "c": -10.0}, "a", "N", 0.5,
        0.6 * (-1.0 + 0.5 * -3.5) + 0.3 * (-1.0 + 0.5 * -10.0) + 0.1 * -20.0,
        "the expectation over all outcomes, each weighted by its probability; an outcome "
        "that ends the episode gives its reward only, and its next state needs no entry "
        "in values",
    )  # fmt: skip
    hall = load_hall("strip", slip=0.2)
    values, _ = course_value_iteration(hall, gamma=0.9)
    for state in ((3, 9), (2, 4), (1, 1)):
        for action in ACTIONS:
            expected = sum(
                o.probability * (o.reward + (0.0 if o.done else 0.9 * values[o.next_state]))
                for o in hall.outcomes(state, action)
            )
            check_q(
                impl, hall, values, state, action, 0.9, expected,
                "the slippery hall with slip 0.2: the intended move has probability 0.6 and "
                "each slide 0.2; a slide into a puddle ends the episode",
            )  # fmt: skip


def test_action_value_ignores_the_value_of_an_ended_episode(impl):
    mdp = TableMDP(
        {("a", "E"): [Outcome(0.5, "dock", -1.0, True), Outcome(0.5, "b", -1.0, False)]},
        terminal=["dock"],
    )
    check_q(
        impl, mdp, {"a": 0.0, "b": -3.0, "dock": 5.0}, "a", "E", 1.0,
        0.5 * -1.0 + 0.5 * (-1.0 + -3.0),
        "the outcome into the dock ends the episode, so it gives its reward only, whatever "
        "values stores for the dock",
    )  # fmt: skip


# --- Part B: value_iteration ----------------------------------------------------------------


def iterate(impl, mdp, gamma, tol, call):
    got = run(impl, "value_iteration", mdp, gamma, tol)
    if not isinstance(got, tuple | list) or len(got) != 2 or not isinstance(got[0], dict):
        pytest.fail(f"{call} returned {got!r:.80}: return (values, sweeps)", pytrace=False)
    values, sweeps = got
    if set(values) != set(mdp.states):
        pytest.fail(
            f"{call} returned values for {len(values)} states; the MDP has "
            f"{len(mdp.states)}: give every state in mdp.states a value, terminal states 0.0",
            pytrace=False,
        )
    if isinstance(sweeps, bool) or not isinstance(sweeps, int) or sweeps < 1:
        pytest.fail(f"{call} returned {sweeps!r} sweeps: a whole number ≥ 1", pytrace=False)
    for s in mdp.states:
        if mdp.is_terminal(s) and values[s] != 0.0:
            pytest.fail(
                f"{call} gave the terminal state {s} the value {values[s]}: a terminal "
                "state keeps the value 0.0, because nothing follows it",
                pytrace=False,
            )
    return values, sweeps


def test_value_iteration_examples(impl):
    test_action_value_examples(impl)
    hall = Hall(HallMap.from_text("#######\n#D...R#\n#######\n"))
    call = "value_iteration(a corridor with the dock on the left)"
    values, sweeps = iterate(impl, hall, 1.0, 1e-9, call)
    expected = {(1, 1): 0.0, (1, 2): -1.0, (1, 3): -2.0, (1, 4): -3.0, (1, 5): -4.0}
    if any(abs(values[s] - v) > 1e-9 for s, v in expected.items()):
        pytest.fail(
            f"{call} gave {values}, expected {expected}: each cell is worth minus the "
            "number of moves to the dock. Keep sweeping until a sweep changes no value.",
            pytrace=False,
        )
    if sweeps != 5:
        pytest.fail(
            f"{call} returned {sweeps} sweeps, expected 5: from all zeros the values move "
            "one cell per sweep, and the sweep that changes nothing counts too",
            pytrace=False,
        )
    for slip in (0.0, 0.2):
        hall = load_hall("strip", slip=slip)
        for gamma in (1.0, 0.9):
            call = f"value_iteration(strip hall, slip {slip}, gamma={gamma})"
            values, _ = iterate(impl, hall, gamma, 1e-9, call)
            course, _ = course_value_iteration(hall, gamma=gamma)
            worst = max(hall.states, key=lambda s: abs(values[s] - course[s]))
            if abs(values[worst] - course[worst]) > 1e-6:
                pytest.fail(
                    f"{call} gave the cell {worst} the value {values[worst]:.6f}; the "
                    f"course's planning gives {course[worst]:.6f}. Each sweep gives every "
                    "non-terminal state the largest action_value over mdp.actions.",
                    pytrace=False,
                )
    world = aima_world()
    values, _ = iterate(impl, world, 1.0, 1e-9, "value_iteration(the 4 × 3 world)")
    for (x, y), table in (((1, 1), 0.705), ((3, 3), 0.918), ((1, 3), 0.812), ((4, 1), 0.388)):
        if abs(values[aima_cell(x, y)] - table) > 0.001:
            pytest.fail(
                f"value_iteration(the 4 × 3 world) gave the cell ({x}, {y}) the value "
                f"{values[aima_cell(x, y)]:.3f}; the lesson's table has {table}",
                pytrace=False,
            )


def test_value_iteration_stops_at_tol(impl):
    test_action_value_examples(impl)
    twins = TableMDP(
        {(s, "N"): [Outcome(0.5, s, -1.0, False), Outcome(0.5, "end", -1.0, True)]
         for s in ("a", "b")},
        terminal=["end"],
        actions=("N",),
    )  # fmt: skip
    call = "value_iteration(two states that each change by 1, 1/2, 1/4, … per sweep, tol=0.01)"
    _, sweeps = iterate(impl, twins, 1.0, 0.01, call)
    if sweeps != 8:
        pytest.fail(
            f"{call} made {sweeps} sweeps, expected 8: stop after the first sweep in which "
            "the largest change of one value (the maximum over the states, not the sum) is "
            "below tol",
            pytrace=False,
        )
    hall = load_hall("strip", slip=0.2)
    for gamma in (1.0, 0.9):
        call = f"value_iteration(strip hall, slip 0.2, gamma={gamma}, tol=0.5)"
        rough, rough_sweeps = iterate(impl, hall, gamma, 0.5, call)
        _, fine_sweeps = iterate(impl, hall, gamma, 1e-9, call.replace("0.5", "1e-9"))
        if rough_sweeps >= fine_sweeps:
            pytest.fail(
                f"{call} made {rough_sweeps} sweep(s), and with tol=1e-9 {fine_sweeps}: a "
                "larger tol must stop earlier. Stop after the first sweep whose largest "
                "change is below tol.",
                pytrace=False,
            )
        values = dict.fromkeys(hall.states, 0.0)
        values.update(rough)
        one_more = {
            s: max(
                sum(o.probability * (o.reward + (0.0 if o.done else gamma * values[o.next_state]))
                    for o in hall.outcomes(s, a))
                for a in hall.actions
            )
            for s in hall.states
            if not hall.is_terminal(s)
        }  # fmt: skip
        change = max(abs(one_more[s] - values[s]) for s in one_more)
        if change >= 0.5:
            pytest.fail(
                f"{call} returned values that one more sweep still changes by "
                f"{change:.3f}: stop only after a sweep whose largest change is below tol, "
                "and return the values of that sweep",
                pytrace=False,
            )


# --- Part B: extract_policy -----------------------------------------------------------------


def extract(impl, mdp, values, gamma, call):
    policy = run(impl, "extract_policy", mdp, values, gamma)
    if not isinstance(policy, dict):
        pytest.fail(f"{call} returned {policy!r:.80}: return a dict", pytrace=False)
    inner = {s for s in mdp.states if not mdp.is_terminal(s)}
    if set(policy) != inner:
        pytest.fail(
            f"{call} returned actions for {len(policy)} states; expected one for each of "
            f"the {len(inner)} non-terminal states, and none for terminal states",
            pytrace=False,
        )
    if any(a not in mdp.actions for a in policy.values()):
        pytest.fail(f"{call} returned actions not in mdp.actions", pytrace=False)
    return policy


def test_extract_policy_examples(impl):
    test_action_value_examples(impl)
    for slip in (0.1, 0.2):
        hall = load_hall("strip", slip=slip)
        values, _ = course_value_iteration(hall)
        call = f"extract_policy(strip hall, slip {slip}, the best values)"
        policy = extract(impl, hall, values, 1.0, call)
        cost = policy_values(hall, policy)
        worst = max(hall.states, key=lambda s: abs(cost[s] - values[s]))
        if not math.isclose(cost[worst], values[worst], abs_tol=1e-6):
            pytest.fail(
                f"{call}: from the cell {worst} the policy costs {-cost[worst]:.2f} on "
                f"average, the best possible is {-values[worst]:.2f}. Choose the action with "
                "the largest action_value, which counts the slips, not the action that "
                "points at the best neighbour.",
                pytrace=False,
            )
    for step, expected in ((-0.04, ["EEE·", "N#N·", "NWWW"]), (-2.0, ["EEE·", "N#E·", "EEEN"])):
        world = aima_world(step_reward=step)
        values, _ = course_value_iteration(world)
        call = f"extract_policy(the 4 × 3 world, step reward {step})"
        policy = extract(impl, world, values, 1.0, call)
        rows = [
            "".join("#" if (r, c) not in world.states else policy.get((r, c), "·")
                    for c in range(4))
            for r in range(3)
        ]  # fmt: skip
        if rows != expected:
            pytest.fail(
                f"{call} gave the rows {rows} (from the top), expected {expected}",
                pytrace=False,
            )
    hall = load_hall("strip", slip=0.1)
    values, _ = course_value_iteration(hall, gamma=0.9)
    policy = extract(impl, hall, values, 0.9, "extract_policy(strip hall, gamma=0.9)")
    cost = policy_values(hall, policy, gamma=0.9)
    if any(abs(cost[s] - values[s]) > 1e-6 for s in hall.states):
        pytest.fail(
            "extract_policy(strip hall, slip 0.1, gamma=0.9) gives a policy worse than the "
            "best one: pass gamma on to action_value",
            pytrace=False,
        )
    flip = TableMDP(
        {
            ("s", "N"): [Outcome(1.0, "x", -1.0, False)],
            ("s", "E"): [Outcome(1.0, "end", -6.0, True)],
        },
        terminal=["end"],
        actions=("N", "E"),
    )
    for gamma, expected in ((1.0, "E"), (0.5, "N")):
        policy = extract(impl, flip, {"s": 0.0, "x": -8.0, "end": 0.0}, gamma,
                         f"extract_policy(a two-action MDP, gamma={gamma})")  # fmt: skip
        if policy["s"] != expected:
            pytest.fail(
                f"with gamma={gamma}, N (reward −1, then a state worth −8) against E (reward "
                f"−6, the end), extract_policy chose {policy['s']!r}, expected {expected!r}: "
                "pass gamma on to action_value, which discounts the value of the next state",
                pytrace=False,
            )


def test_extract_policy_breaks_ties_by_order(impl):
    test_action_value_examples(impl)
    sure = lambda value: [Outcome(1.0, value, -1.0, False)]  # noqa: E731
    table = {("s", "N"): sure("far"), ("s", "E"): sure("x"), ("s", "S"): sure("y"),
             ("s", "W"): sure("far")}  # fmt: skip
    values = {"s": 0.0, "far": -9.0, "x": -2.0, "y": -2.0}
    why = "a tie goes to the first of the tied actions in the order of mdp.actions"
    for order, expected in ((("N", "E", "S", "W"), "E"), (("W", "S", "E", "N"), "S")):
        mdp = TableMDP(table, actions=order)
        policy = extract(impl, mdp, values, 1.0, f"extract_policy(actions {order})")
        if policy["s"] != expected:
            pytest.fail(
                f"with actions {order}, E and S equally good, extract_policy chose "
                f"{policy['s']!r}, expected {expected!r}: {why}",
                pytrace=False,
            )
    near = dict(values, x=-2.0 + 1e-12)
    mdp = TableMDP(table, actions=("W", "S", "E", "N"))
    policy = extract(impl, mdp, near, 1.0, "extract_policy(values closer than TIE)")
    if policy["s"] != "S":
        pytest.fail(
            "when E is better than S by 1e-12 and S comes first in mdp.actions, "
            f"extract_policy chose {policy['s']!r}, expected 'S': values closer than TIE "
            "count as equal (sums of slips can differ by rounding alone)",
            pytrace=False,
        )


def test_inputs_unchanged(impl):
    hall = load_hall("strip", slip=0.1)
    values, _ = course_value_iteration(hall)
    copy = dict(values)
    run(impl, "action_value", hall, values, (2, 3), "E", 1.0)
    run(impl, "extract_policy", hall, values, 1.0)
    if values != copy:
        pytest.fail(
            "a function changed the values it was given: read them, do not add or change entries",
            pytrace=False,
        )


def test_task_does_not_import_the_course_planning(impl_path):
    found = find_reference_imports(impl_path) + find_imports(
        impl_path, ["introai.reinforcement.planning"]
    )
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's planning"
    )
