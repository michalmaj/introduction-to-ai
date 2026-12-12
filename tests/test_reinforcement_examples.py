import math

import pytest

from introai.reinforcement.examples import (
    REINFORCEMENT_EXAMPLES,
    REINFORCEMENT_EXERCISES,
    bellman_exercise,
    bellman_worked,
    designs_exercise,
    designs_worked,
    epsilon_exercise,
    epsilon_worked,
    estimate_exercise,
    estimate_worked,
    greedy_worked,
    loop_exercise,
    loop_worked,
    policy_exercise,
    policy_worked,
    q_update_exercise,
    q_update_worked,
    regret_exercise,
    regret_worked,
    return_exercise,
    return_worked,
    sweeps_exercise,
    sweeps_worked,
    ucb_exercise,
    ucb_worked,
)
from introai.reinforcement.hall import ACTIONS, Hall, HallMap
from introai.reinforcement.planning import value_iteration
from introai.reinforcement.reference import greedy_action, q_update, ucb1, update_estimate


def r3(values):
    return [round(v, 3) for v in values]


def test_estimates():
    ex = estimate_worked()
    assert ex.rewards == (0, 1, 1, 0) and ex.alpha == 0.5
    assert r3(ex.means()) == [0, 0.5, 0.667, 0.5]
    assert r3(ex.constant_step()) == [0, 0.5, 0.75, 0.375]
    ex = estimate_exercise()
    assert ex.rewards == (1, 0, 0, 1, 1)
    assert round(ex.means()[-1], 3) == 0.6
    assert ex.constant_step() == pytest.approx([0.5, 0.25, 0.125, 0.5625, 0.78125])
    estimate = 0.0
    for n, r in enumerate(ex.rewards, 1):
        estimate = update_estimate(estimate, n, r)
    assert estimate == pytest.approx(ex.means()[-1])


def test_epsilon_examples():
    ex = epsilon_worked()
    assert ex.greedy() == 1
    assert r3(ex.probabilities()) == [0.033, 0.933, 0.033]
    ex = epsilon_exercise()
    assert ex.estimates == (0.50, 0.70, 0.70, 0.40, 0.65) and ex.epsilon == 0.2
    assert ex.greedy() == 1
    assert r3(ex.probabilities()) == [0.04, 0.84, 0.04, 0.04, 0.04]
    assert sum(ex.probabilities()) == pytest.approx(1.0)


def test_ucb_examples():
    ex = ucb_worked()
    assert ex.t == 10 and round(ex.log_t, 3) == 2.303
    assert r3(ex.scores(math.sqrt(2))) == [1.560, 1.906, 2.017]
    assert r3(ex.scores(0.5)) == [0.939, 1.105, 1.036]
    assert (ex.choice(math.sqrt(2)), ex.choice(0.5)) == (2, 1)
    ex = ucb_exercise()
    assert ex.t == 20 and round(ex.log_t, 3) == 2.996
    assert r3(ex.scores(math.sqrt(2))) == [1.490, 1.499, 2.231, 1.974]
    assert r3(ex.scores(0.5)) == [0.931, 0.853, 1.112, 1.183]
    assert (ex.choice(math.sqrt(2)), ex.choice(0.5)) == (2, 3)
    for example in (ucb_worked(), ucb_exercise()):
        for c in example.cs:
            assert ucb1(list(example.estimates), list(example.counts), c) == example.choice(c)


def test_regret_examples():
    assert r3(regret_worked().cumulative()) == [0.3, 0.3, 0.4, 0.4, 0.4]
    ex = regret_exercise()
    assert ex.probabilities == (0.5, 0.8, 0.6)
    assert ex.choices == (0, 1, 2, 2, 1, 2, 2, 2)
    assert round(ex.cumulative()[-1], 3) == 1.3


def test_greedy_trace():
    ex = greedy_worked()
    rows = ex.rows()
    assert [row.choice for row in rows] == [0, 1, 2, 0, 2, 2, 2, 0]
    assert [row.unvisited for row in rows] == [True, True, True] + [False] * 5
    assert [row.reward for row in rows] == [1, 0, 1, 0, 1, 0, 0, 1]
    assert r3(rows[-1].estimates_after) == [0.667, 0, 0.5]
    assert ex.probabilities == (0.5, 0.8, 0.55)


def test_return_examples():
    ex = return_worked()
    assert ex.total(1.0) == -6
    assert round(ex.total(0.9), 3) == -5.059
    ex = return_exercise()
    assert ex.rewards == (-1, -3, -1, -1, -50)
    assert ex.total(1.0) == -56
    assert round(ex.total(0.9), 3) == -38.044
    assert r3(ex.discounted(0.9)) == [-1, -2.7, -0.81, -0.729, -32.805]


def test_q_update_examples():
    ex = q_update_worked()
    assert (ex.target(0), ex.new_value(0)) == (-3.5, -3.75)
    assert (ex.target(1), ex.new_value(1)) == (-50, -27.0)
    ex = q_update_exercise()
    assert ex.action == "E" and ex.value == -6.0
    assert (ex.target(0), ex.new_value(0)) == (-5.5, -5.75)
    assert (ex.target(1), ex.new_value(1)) == (-50, -28.0)
    # the maximum of the next state is not at the action taken
    assert max(ex.next_values) != ex.next_values[ACTIONS.index(ex.action)]
    for example in (q_update_worked(), q_update_exercise()):
        q = {("s", example.action): example.value}
        q.update({("t", a): v for a, v in zip(ACTIONS, example.next_values, strict=True)})
        for i, (reward, done) in enumerate(example.transitions):
            got = q_update(q, "s", example.action, reward, "t", done, example.alpha,
                           example.gamma, ACTIONS)  # fmt: skip
            assert got == pytest.approx(example.new_value(i))


def test_policy_examples():
    assert policy_worked().greedy() == {(1, 1): "E", (1, 2): "S", (2, 1): "E"}
    ex = policy_exercise()
    assert ex.greedy() == {(1, 1): "E", (1, 2): "E", (1, 3): "S", (2, 1): "N"}
    assert ex.hall_map().puddles == frozenset({(2, 2)})
    for example in (policy_worked(), policy_exercise()):
        q = {(cell, a): v for cell, values in example.q for a, v in zip(ACTIONS, values)}
        hall = Hall(example.hall_map())
        assert {cell for cell, _ in example.q} == {
            s for s in hall.states if not hall.is_terminal(s)
        }
        for cell, _ in example.q:
            assert greedy_action(q, cell, ACTIONS) == example.greedy()[cell]


def test_registries():
    assert set(REINFORCEMENT_EXERCISES) <= set(REINFORCEMENT_EXAMPLES)
    assert REINFORCEMENT_EXERCISES == {
        "estimate_exercise",
        "epsilon_exercise",
        "ucb_exercise",
        "regret_exercise",
        "return_exercise",
        "q_update_exercise",
        "policy_exercise",
        "bellman_exercise",
        "sweeps_exercise",
        "loop_exercise",
        "designs_exercise",
    }
    for name, make in REINFORCEMENT_EXAMPLES.items():
        assert make() == make(), name


def test_bellman_examples():
    ex = bellman_worked()
    assert r3(ex.q(a) for a in ACTIONS) == [-6.0, -4.5, -6.8, -7.7]
    assert ex.best() == "E"
    ex = bellman_exercise()
    assert r3(ex.q(a) for a in ACTIONS) == [-5.0, -7.9, -41.0, -11.1]
    assert ex.best() == "N"
    # east is the shortest way, but its slip goes into the puddle
    assert max(ex.neighbour_values()) == ex.neighbour_values()[ACTIONS.index("E")]
    for example in (bellman_worked(), bellman_exercise()):
        for a in ACTIONS:
            rows = example.outcomes(a)
            assert sum(row.probability for row in rows) == pytest.approx(1.0)
            assert sum(row.term for row in rows) == pytest.approx(example.q(a))


def test_bellman_example_matches_a_hall():
    """The exercise is a real cell: the same Q from the hall's model."""
    ex = bellman_exercise()
    hall = Hall(HallMap.from_text(ex.map_text), slip=ex.slip)
    values = dict.fromkeys(hall.states, 0.0)
    values.update(ex.hall_values())
    for a in ACTIONS:
        q = sum(o.probability * (o.reward + (0.0 if o.done else values[o.next_state]))
                for o in hall.outcomes(ex.cell, a))  # fmt: skip
        assert q == pytest.approx(ex.q(a)), a


def test_sweeps_examples():
    ex = sweeps_worked()
    rows = ex.rows()
    assert [row.values for row in rows] == [
        (-1, -1, -1),
        (-2, -2, -1),
        (-3, -3, -1),
        (-4, -4, -1),
        (-5, -4, -1),
        (-5, -4, -1),
    ]
    assert [row.change for row in rows] == [1, 1, 1, 1, 1, 0]
    ex = sweeps_exercise()
    rows = ex.rows()
    assert rows[4].values == (-5.0, -5.0, -4.0, -1.0)
    assert len(rows) == 7
    # the answer is not a row of the worked table
    assert all(row.values != rows[4].values for row in sweeps_worked().rows())
    for example in (sweeps_worked(), sweeps_exercise()):
        hall = Hall(HallMap.from_text(example.map_text))
        values, sweeps = value_iteration(hall, gamma=example.gamma)
        assert sweeps == len(example.rows())
        assert example.rows()[-1].values == tuple(values[c] for c in example.cells())


def test_loop_examples():
    ex = loop_worked()
    assert ex.naive_total() == 0.0
    assert ex.potential_total() == -2.0
    ex = loop_exercise()
    assert ex.gamma == 0.9
    assert round(ex.naive_total(), 9) == 1.1
    assert round(ex.potential_total(), 9) == -0.19
    assert [round(row.shaping, 9) for row in ex.rows()] == [1.8, -0.1]
    # with γ < 1 the shaping terms of a loop add up to (1 − γ²) · d, not 0
    shaping = ex.rows()[0].shaping + ex.gamma * ex.rows()[1].shaping
    assert shaping == pytest.approx((1 - ex.gamma**2) * ex.distance)


def test_design_examples():
    ex = designs_exercise()
    assert ex.dock_moves() == 15 and ex.puddle_moves() == 2
    assert {d.name: ex.outcome(d.name) for d in ex.designs} == {
        "A": "puddle",
        "B": "never",
        "C": "never",
        "D": "dock",
    }
    assert ex.puddle_return("A") == -12 and ex.dock_return("A") == -15
    assert ex.dock_return("C") == 100 and ex.stay_return("C") == 0
    assert ex.stay_return("B") == math.inf and ex.stay_return("D") == -math.inf
    ex = designs_worked()
    assert sorted(ex.outcome(d.name) for d in ex.designs) == ["dock", "never", "puddle"]
