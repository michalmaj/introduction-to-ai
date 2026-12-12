import random
from dataclasses import replace

import pytest

from introai.reinforcement.hall import SPLASH, Hall, HallMap, load_hall
from introai.reinforcement.planning import greedy_from_values, value_iteration
from introai.reinforcement.rewards import (
    RewardedHall,
    Shaped,
    best_policy,
    ending,
    fastest_times,
    follow,
    manhattan_potential,
    naive_bonus,
    route_time,
)
from introai.search.reference import ucs
from introai.world.warehouse import RouteProblem

SLOW = """\
#########
#R~~~~~D#
#.#####.#
#.......#
#########
"""

ROOM = """\
######
#R.~.#
#.W..#
#...D#
######
"""


def times(hall, state, next_state):
    """Module 2 times as rewards, with puddles as in the hall."""
    if next_state in hall.map.puddles:
        return -SPLASH
    if next_state == state:
        return -1
    return -hall.map.warehouse.cost(next_state)


def test_rewarded_hall_keeps_next_states_and_done():
    hall = Hall(HallMap.from_text(ROOM), slip=0.1)
    rewarded = RewardedHall(hall, lambda s, t: 7.0 if t == s else -2.0)
    assert rewarded.states == hall.states
    assert rewarded.actions == hall.actions
    assert rewarded.dock == hall.dock and rewarded.start == hall.start
    assert rewarded.map is hall.map
    for s in hall.states:
        assert rewarded.is_terminal(s) == hall.is_terminal(s)
        for a in hall.actions:
            inner = hall.outcomes(s, a)
            outer = rewarded.outcomes(s, a)
            assert [(o.probability, o.next_state, o.done) for o in outer] == [
                (o.probability, o.next_state, o.done) for o in inner
            ]
            assert [o.reward for o in outer] == [7.0 if o.next_state == s else -2.0
                                                 for o in inner]  # fmt: skip


def test_rewarded_hall_with_the_hall_rewards_plans_the_same():
    hall = Hall(HallMap.from_text(ROOM), slip=0.1)
    rewarded = RewardedHall(hall, lambda s, t: times(hall, s, t))
    assert value_iteration(rewarded)[0] == pytest.approx(value_iteration(hall)[0])


def test_rewarded_hall_as_an_environment():
    hall = Hall(HallMap.from_text(ROOM), slip=0.2)
    rewarded = RewardedHall(hall, lambda s, t: 10 * s[0] + t[1])
    rng = random.Random(3)
    state = rewarded.reset()
    assert state == hall.start
    for action in "ESSEN" * 4:
        next_state, reward, done = rewarded.step(action, rng)
        assert reward == 10 * state[0] + next_state[1]
        assert next_state in {o.next_state for o in hall.outcomes(state, action)}
        state = next_state
        if done:
            break


def test_shaped_adds_the_shaping_to_every_outcome():
    hall = Hall(HallMap.from_text(ROOM), slip=0.1)
    shaping = lambda s, t, done: 100.0 if done else float(t[1] - s[1])  # noqa: E731
    shaped = Shaped(hall, shaping)
    assert shaped.states == hall.states and shaped.dock == hall.dock
    for s in hall.states:
        for a in hall.actions:
            pairs = zip(hall.outcomes(s, a), shaped.outcomes(s, a), strict=True)
            for inner, outer in pairs:
                assert outer.next_state == inner.next_state and outer.done == inner.done
                assert outer.probability == inner.probability
                assert outer.reward == inner.reward + shaping(s, inner.next_state, inner.done)


def test_shaped_as_an_environment_matches_the_model():
    hall = Hall(HallMap.from_text(ROOM), slip=0.2)
    potential = manhattan_potential(hall)
    shaping = lambda s, t, done: 0.9 * (0.0 if done else potential(t)) - potential(s)  # noqa: E731
    shaped = Shaped(hall, shaping)
    rng = random.Random(5)
    for _ in range(30):
        state = shaped.reset()
        for _ in range(40):
            action = rng.choice(shaped.actions)
            next_state, reward, done = shaped.step(action, rng)
            possible = {(o.next_state, o.reward, o.done) for o in shaped.outcomes(state, action)}
            assert (next_state, reward, done) in possible
            state = next_state
            if done:
                break


def test_shaped_works_on_a_model_without_an_environment():
    from introai.reinforcement.gridworld import aima_world

    shaped = Shaped(aima_world(), lambda s, t, done: 1.0)
    assert all(o.reward == pytest.approx(-0.04 + 1.0) or o.done
               for o in shaped.outcomes((2, 0), "N"))  # fmt: skip
    with pytest.raises(AttributeError):
        shaped.reset()


def test_potentials_and_naive_bonus():
    hall = Hall(HallMap.from_text(ROOM))
    phi = manhattan_potential(hall)
    assert phi(hall.dock) == 0
    assert phi(hall.start) == -5
    bonus = naive_bonus(hall, 3.0)
    assert bonus((1, 1), (1, 2), False) == 3.0
    assert bonus((1, 2), (1, 1), False) == 0.0
    assert bonus((1, 1), (1, 1), False) == 0.0


def test_fastest_times_against_uniform_cost_search():
    hall = Hall(HallMap.from_text(SLOW))
    fastest = fastest_times(hall)
    assert fastest[hall.dock] == 0
    for cell in hall.states:
        node = ucs(RouteProblem(replace(hall.map.without_puddles(), start=cell)))
        assert fastest[cell] == node.path_cost, cell
    assert fastest[hall.start] == 10  # around, not 16 straight through the slow zone


def test_fastest_times_treat_puddles_as_walls():
    hall = Hall(HallMap.from_text(ROOM))
    fastest = fastest_times(hall)
    assert (2, 2) not in fastest
    assert fastest[(2, 1)] == 4  # down and right, not through the puddle
    assert fastest[hall.start] == 5


def test_follow_and_route_time():
    hall = Hall(HallMap.from_text(SLOW))
    values, _ = value_iteration(RewardedHall(hall, lambda s, t: times(hall, s, t)))
    policy = greedy_from_values(RewardedHall(hall, lambda s, t: times(hall, s, t)), values)
    route = follow(hall, policy, hall.start, max_steps=50)
    assert route[0] == hall.start and route[-1] == hall.dock
    assert route_time(hall, route) == 10
    # straight through the slow zone, and a bump into the wall
    assert route_time(hall, [(1, 1), (1, 2), (1, 3)]) == 6
    assert route_time(hall, [(1, 1), (1, 1), (2, 1)]) == 2
    # the limit, and a policy that bumps forever
    stuck = {s: "N" for s in hall.states}
    route = follow(hall, stuck, hall.start, max_steps=5)
    assert route == [hall.start] * 6
    # a terminal start, and a puddle that ends the route
    assert follow(hall, policy, hall.dock, max_steps=5) == [hall.dock]
    room = Hall(HallMap.from_text(ROOM))
    assert follow(room, {(1, 2): "S"}, (1, 2), max_steps=5) == [(1, 2), (2, 2)]


def test_follow_takes_the_intended_move_when_the_floor_is_slippery():
    hall = load_hall("strip", slip=0.2)
    policy = {s: "E" for s in hall.states}
    route = follow(hall, policy, hall.start, max_steps=20)
    assert route[-1] == hall.dock and len(route) == 10


def module2_reward(hall, penalty):
    def reward(state, next_state):
        if next_state in hall.map.puddles:
            return -penalty
        return -1 if next_state == state else -hall.map.warehouse.cost(next_state)

    return reward


def test_depot_puddles_map():
    hall = load_hall("depot_puddles")
    assert hall.map.puddles == frozenset({(4, 1), (4, 2)})
    depot = load_hall("depot")
    assert set(hall.states) == set(depot.states) - {(4, 1), (4, 2)}
    assert hall.start == depot.start and hall.dock == depot.dock


@pytest.mark.parametrize(("penalty", "count"), [(10, 58), (20, 35), (30, 10), (50, 0), (60, 0)])
def test_a_too_cheap_penalty(penalty, count):
    hall = load_hall("depot_puddles")
    model = RewardedHall(hall, module2_reward(hall, penalty))
    policy = best_policy(model)
    cells = [s for s in hall.states if not hall.is_terminal(s)]
    endings = [ending(hall, follow(model, policy, s, max_steps=500)) for s in cells]
    assert endings.count("puddle") == count
    assert endings.count("never") == 0


def test_a_bump_pays_with_the_potential_at_gamma_0_9():
    hall = load_hall("depot")
    phi = manhattan_potential(hall)
    shaped = Shaped(hall, lambda s, t, done: 0.9 * (0.0 if done else phi(t)) - phi(s))
    [bump] = shaped.outcomes(hall.start, "N")
    assert bump.next_state == hall.start
    assert bump.reward == pytest.approx(2.2)  # −1 + 0.1 · 32
    shaped = Shaped(hall, lambda s, t, done: 0.99 * (0.0 if done else phi(t)) - phi(s))
    [bump] = shaped.outcomes(hall.start, "N")
    assert bump.reward < 0


def test_best_policy_reports_values_that_do_not_settle():
    hall = Hall(HallMap.from_text(ROOM))
    model = RewardedHall(hall, lambda s, t: 1.0)
    with pytest.raises(RuntimeError, match="converge"):
        best_policy(model, max_iterations=50)


def test_ending():
    hall = Hall(HallMap.from_text(ROOM))
    assert ending(hall, [(1, 1), (1, 2), (2, 2)]) == "puddle"
    assert ending(hall, [(3, 3), (3, 4)]) == "dock"
    assert ending(hall, [(1, 1), (1, 1)]) == "never"
