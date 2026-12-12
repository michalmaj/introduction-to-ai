import math
import random

import pytest

from introai.reinforcement.hall import Hall, HallMap, load_hall
from introai.reinforcement.planning import (
    a_star_route,
    greedy_from_values,
    policy_values,
    replanning_policy,
    value_iteration,
)

CORRIDOR = """\
#####
#R.D#
#####
"""


@pytest.mark.parametrize(
    ("slip", "a_star_robot", "optimum"),
    [(0.0, 9.00, 9.00), (0.05, 23.96, 13.03), (0.1, 32.06, 15.32), (0.2, 41.85, 22.19)],
)
def test_the_strip_hall_numbers(slip, a_star_robot, optimum):
    hall = load_hall("strip", slip=slip)
    values, iterations = value_iteration(hall)
    assert -values[hall.start] == pytest.approx(optimum, abs=0.005)
    assert iterations > 1
    robot = policy_values(hall, replanning_policy(hall))
    assert -robot[hall.start] == pytest.approx(a_star_robot, abs=0.005)
    best = policy_values(hall, greedy_from_values(hall, values))
    assert -best[hall.start] == pytest.approx(optimum, abs=0.005)


def test_value_iteration_on_a_corridor():
    hall = Hall(HallMap.from_text(CORRIDOR))
    values, _ = value_iteration(hall)
    assert values == pytest.approx({(1, 1): -2.0, (1, 2): -1.0, (1, 3): 0.0})
    values, _ = value_iteration(hall, gamma=0.5)
    assert values[(1, 1)] == pytest.approx(-1.5)
    assert greedy_from_values(hall, values, gamma=0.5) == {(1, 1): "E", (1, 2): "E"}


def test_greedy_from_values_breaks_ties_in_compass_order():
    hall = Hall(HallMap.from_text("####\n#R.#\n#.D#\n####\n"))
    values, _ = value_iteration(hall)
    policy = greedy_from_values(hall, values)
    assert hall.dock not in policy
    # from the start both E and S begin a shortest route; E comes first in N, E, S, W
    assert policy[hall.start] == "E"
    assert policy[(2, 1)] == "E"
    assert policy[(1, 2)] == "S"


def test_value_iteration_with_discount_is_bellman_consistent():
    hall = load_hall("strip", slip=0.1)
    values, _ = value_iteration(hall, gamma=0.9)
    for s in hall.states:
        if hall.is_terminal(s):
            assert values[s] == 0.0
            continue
        best = max(
            sum(o.probability * (o.reward + (0 if o.done else 0.9 * values[o.next_state]))
                for o in hall.outcomes(s, a))
            for a in hall.actions
        )  # fmt: skip
        assert values[s] == pytest.approx(best, abs=1e-6)


def test_policy_values_of_a_looping_policy_are_minus_infinity():
    hall = load_hall("strip", slip=0.1)
    policy = {s: "N" for s in hall.states if not hall.is_terminal(s)}
    values = policy_values(hall, policy)
    assert values[hall.start] == -math.inf
    assert values[hall.dock] == 0.0


def test_policy_values_when_some_cells_loop():
    hall = Hall(HallMap.from_text(CORRIDOR))
    assert policy_values(hall, {(1, 1): "W", (1, 2): "E"}) == {
        (1, 1): -math.inf,
        (1, 2): -1.0,
        (1, 3): 0.0,
    }
    # with slip, a cell that can slide into a trap is lost too, though it can reach the dock
    slippery = Hall(HallMap.from_text("######\n#.#..#\n#R..D#\n######\n"), slip=0.1)
    policy = {(1, 1): "N", (2, 1): "E", (2, 2): "E", (2, 3): "E", (1, 3): "E", (1, 4): "S"}
    values = policy_values(slippery, policy)
    assert values[(1, 1)] == -math.inf  # N, W and E all bump: a trap
    assert values[(2, 1)] == -math.inf  # E slides N into the trap with probability 0.1
    for cell in ((2, 2), (2, 3), (1, 3), (1, 4)):
        assert -100 < values[cell] < 0


def test_policy_values_with_discount_are_finite_for_loops():
    hall = Hall(HallMap.from_text(CORRIDOR))
    values = policy_values(hall, {(1, 1): "W", (1, 2): "E"}, gamma=0.9)
    assert values[(1, 1)] == pytest.approx(-10.0)


def test_a_star_route():
    for name, cost in (("small", 6), ("depot", 38)):
        route_cost, actions, expanded = a_star_route(load_hall(name))
        assert route_cost == cost
        assert expanded > 0
        hall = load_hall(name)
        state = hall.reset()
        rng = random.Random(0)
        total = 0
        for a in actions:
            state, reward, done = hall.step(a, rng)
            total -= reward
        assert done and total == cost


def test_a_star_route_treats_puddles_as_walls():
    cost, actions, _ = a_star_route(load_hall("strip"))
    assert cost == 9 and actions == ["E"] * 9
    hall = Hall(HallMap.from_text("#####\n#R.W#\n#.#D#\n#####\n"))
    with pytest.raises(ValueError, match="no route"):
        a_star_route(hall)


def test_replanning_policy_follows_a_star_from_every_cell():
    hall = load_hall("strip", slip=0.1)
    policy = replanning_policy(hall)
    assert set(policy) == {s for s in hall.states if not hall.is_terminal(s)}
    assert policy[(3, 1)] == "E"
    assert policy[(1, 10)] == "S"


@pytest.mark.parametrize(
    ("assumed", "promised", "real"),
    [(0.0, 9.00, 41.85), (0.02, 11.77, 25.23), (0.05, 13.03, 22.19), (0.1, 15.32, 22.19),
     (0.2, 22.19, 22.19)],
)  # fmt: skip
def test_planning_with_a_wrong_slip_model(assumed, promised, real):
    model = load_hall("strip", slip=assumed)
    values, _ = value_iteration(model)
    policy = greedy_from_values(model, values)
    truth = policy_values(load_hall("strip", slip=0.2), policy)
    assert -values[model.start] == pytest.approx(promised, abs=0.005)
    assert -truth[model.start] == pytest.approx(real, abs=0.005)


def test_value_iteration_sweeps_on_the_strip_hall():
    sweeps = [value_iteration(load_hall("strip", slip=p))[1] for p in (0, 0.05, 0.1, 0.2)]
    assert sweeps == [12, 40, 57, 116]
    sweeps = [value_iteration(load_hall("strip", slip=p), gamma=0.9)[1]
              for p in (0, 0.05, 0.1, 0.2)]  # fmt: skip
    assert sweeps == [12, 36, 48, 79]


def test_value_iteration_reports_its_last_sweeps_when_it_does_not_settle():
    from introai.reinforcement.planning import NotConverged
    from introai.reinforcement.rewards import RewardedHall

    hall = Hall(HallMap.from_text(CORRIDOR))
    growing = RewardedHall(hall, lambda s, t: 1.0)
    with pytest.raises(NotConverged) as caught:
        value_iteration(growing, max_iterations=20)
    assert isinstance(caught.value, RuntimeError)
    error = caught.value
    assert any(error.values[s] > error.previous[s] for s in hall.states)
    slow = RewardedHall(hall, lambda s, t: -1e-4 if s == t else -1.0)
    with pytest.raises(NotConverged) as caught:
        value_iteration(slow, max_iterations=20)
    error = caught.value
    assert all(error.values[s] <= error.previous[s] for s in hall.states)
