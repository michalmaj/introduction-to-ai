import math
import random

import pytest

from introai.reinforcement.bandits import ChargingStations, stations
from introai.reinforcement.hall import Hall, HallMap, load_hall
from introai.reinforcement.parcels import ParcelTask, run_greedy
from introai.reinforcement.planning import policy_values, replanning_policy
from introai.reinforcement.reference import (
    epsilon_greedy,
    greedy_action,
    q_learning,
    q_update,
    run_bandit,
    ucb1,
    update_estimate,
)
from introai.world.warehouse import WarehouseMap

# --- lesson 8.1 -------------------------------------------------------------------------


def running(rewards, alpha=None):
    estimate, out = 0.0, []
    for n, r in enumerate(rewards, 1):
        estimate = update_estimate(estimate, n, r, alpha)
        out.append(estimate)
    return out


def test_update_estimate_gives_the_mean_and_the_constant_step():
    assert running([0, 1, 1, 0]) == pytest.approx([0, 0.5, 2 / 3, 0.5])
    assert running([0, 1, 1, 0], 0.5) == pytest.approx([0, 0.5, 0.75, 0.375])
    assert running([1, 0, 0, 1, 1]) == pytest.approx([1, 0.5, 1 / 3, 0.5, 0.6])
    assert running([1, 0, 0, 1, 1], 0.5)[-1] == pytest.approx(0.78125)
    assert update_estimate(0.3, 1, 1) == 1.0


def test_update_estimate_rejects_a_count_below_one():
    with pytest.raises(ValueError, match="count"):
        update_estimate(0.0, 0, 1)
    with pytest.raises(ValueError, match="count"):
        update_estimate(0.0, 0, 1, 0.1)


def test_epsilon_greedy_tries_unvisited_stations_first():
    assert epsilon_greedy([0.9, 0.0, 0.0], [3, 0, 0], 1.0, random.Random(0)) == 1
    assert epsilon_greedy([0.0, 0.0], [0, 0], 0.0, random.Random(0)) == 0


def test_epsilon_greedy_without_exploration():
    rng = random.Random(0)
    assert epsilon_greedy([0.5, 0.7, 0.7, 0.4], [1, 1, 1, 1], 0.0, rng) == 1
    assert epsilon_greedy([0.5, 0.2], [4, 4], 0.0, rng) == 0


def test_epsilon_greedy_frequencies():
    rng = random.Random(1)
    est, cnt = [0.50, 0.70, 0.70, 0.40, 0.65], [2, 3, 3, 1, 4]
    picks = [epsilon_greedy(est, cnt, 0.2, rng) for _ in range(20_000)]
    shares = [picks.count(i) / 20_000 for i in range(5)]
    assert shares[1] == pytest.approx(0.84, abs=0.02)
    for i in (0, 2, 3, 4):
        assert shares[i] == pytest.approx(0.04, abs=0.01)


def test_ucb1_values():
    assert ucb1([0.6, 2 / 3, 0.5], [5, 3, 2]) == 2
    assert ucb1([0.6, 2 / 3, 0.5], [5, 3, 2], 0.5) == 1
    assert ucb1([0.625, 0.5, 0.5, 0.75], [8, 6, 2, 4]) == 2
    assert ucb1([0.625, 0.5, 0.5, 0.75], [8, 6, 2, 4], 0.5) == 3


def test_ucb1_rules():
    assert ucb1([0.9, 0.1, 0.5], [4, 0, 0]) == 1
    assert ucb1([0.2, 0.8, 0.5], [9, 1, 1], 0.0) == 1
    assert ucb1([0.9, 0.1], [1000, 1], 10.0) == 1
    assert ucb1([0.5, 0.5], [3, 3]) == 0
    # t is the sum of the counts: with ln 4 station 0 wins, with ln 5 station 1 would
    assert ucb1([0.86, 0.13], [3, 1]) == 0
    c = math.sqrt(2)
    assert 0.86 + c * math.sqrt(math.log(5) / 3) < 0.13 + c * math.sqrt(math.log(5))


class ScriptedStations:
    """Each station returns its own fixed sequence of outcomes; it ignores the rng."""

    def __init__(self, outcomes):
        self.outcomes = [list(o) for o in outcomes]
        self.calls = []

    def __len__(self):
        return len(self.outcomes)

    def charge(self, station, rng):
        self.calls.append((station, rng))
        return self.outcomes[station].pop(0)


def spy(choices, seen):
    script = iter(choices)

    def choose(estimates, counts, rng):
        seen.append((list(estimates), list(counts), rng))
        return next(script)

    return choose


def test_run_bandit_bookkeeping():
    rng = random.Random(0)
    script = [0, 1, 0, 0, 1]
    seen = []
    s = ScriptedStations([[1, 0, 1], [0, 1]])
    choices, rewards = run_bandit(s, spy(script, seen), 5, rng)
    assert choices == script
    assert rewards == [1, 0, 0, 1, 1]
    flat = [x for e, _, _ in seen for x in e]
    assert flat == pytest.approx([0, 0, 1, 0, 1, 0, 0.5, 0, 2 / 3, 0])
    assert [c for _, c, _ in seen] == [[0, 0], [1, 0], [1, 1], [2, 1], [3, 1]]
    assert all(r is rng for _, _, r in seen)
    assert all(r is rng for _, r in s.calls)


def test_run_bandit_with_a_constant_step():
    seen = []
    s = ScriptedStations([[1, 1, 0]])
    run_bandit(s, spy([0, 0, 0, 0], seen), 3, random.Random(0), alpha=0.5)
    assert [e[0] for e, _, _ in seen] == pytest.approx([0.0, 0.5, 0.75])


def test_run_bandit_finds_the_best_station():
    found = 0
    for seed in range(20):
        choices, _ = run_bandit(
            stations(), lambda e, n, r: ucb1(e, n, 0.5), 1000, random.Random(seed)
        )
        last = choices[-200:]
        found += max(range(5), key=last.count) == 2
    assert found >= 16


def test_greedy_robots_sometimes_get_stuck():
    stuck = 0
    for seed in range(100):
        choices, _ = run_bandit(
            stations(), lambda e, n, r: epsilon_greedy(e, n, 0.0, r), 300, random.Random(seed)
        )
        stuck += max(range(5), key=choices[-100:].count) != 2
    assert 20 <= stuck <= 70


def test_run_bandit_reproducible():
    def run(seed):
        return run_bandit(
            ChargingStations((0.3, 0.6)),
            lambda e, n, r: epsilon_greedy(e, n, 0.1, r),
            50,
            random.Random(seed),
        )

    assert run(1) == run(1)
    assert run(1) != run(2)


# --- lesson 8.2 -------------------------------------------------------------------------

CORRIDOR = "#####\n#R.D#\n#####\n"


def test_greedy_action():
    q = {("s", "N"): -2.0, ("s", "E"): -1.0, ("s", "S"): -1.0}
    assert greedy_action(q, "s", ("N", "E", "S", "W")) == "W"  # missing counts as 0
    assert greedy_action(q, "s", ("N", "E", "S")) == "E"
    assert greedy_action(q, "s", ("S", "E", "N")) == "S"
    assert greedy_action({}, "t", ("S", "W", "N", "E")) == "S"


def test_q_update():
    nxt = {("b", "N"): -3.0, ("b", "E"): -2.5, ("b", "S"): -5.0, ("b", "W"): -4.0}
    q = {("a", "N"): -4.0, **nxt}
    acts = ("N", "E", "S", "W")
    assert q_update(q, "a", "N", -1, "b", False, 0.5, 1.0, acts) == pytest.approx(-3.75)
    assert q_update(q, "a", "N", -50, "b", True, 0.5, 1.0, acts) == pytest.approx(-27.0)
    nxt = {("b", "N"): -4.5, ("b", "E"): -5.0, ("b", "S"): -7.0, ("b", "W"): -6.5}
    q = {("a", "E"): -6.0, **nxt}
    assert q_update(q, "a", "E", -1, "b", False, 0.5, 1.0, acts) == pytest.approx(-5.75)
    assert q_update(q, "a", "E", -50, "b", True, 0.5, 1.0, acts) == pytest.approx(-28.0)
    assert q_update({}, "a", "E", -1, "b", False, 1.0, 0.9, acts) == -1.0
    assert q_update({("b", "S"): -10.0}, "a", "E", -1, "b", False, 1.0, 0.9, acts) == -1.0
    assert q_update({("b", "S"): -10.0}, "a", "E", -1, "b", False, 1.0, 0.9, ("S",)) == -10.0
    assert len(q) == 5  # the table is not changed


def test_q_learning_first_episode_by_hand():
    hall = Hall(HallMap.from_text(CORRIDOR))
    q, totals = q_learning(hall, 1, 1.0, 1.0, 0.0, random.Random(0), 100)
    # N bumps (Q = -1), E moves; at (1, 2) N bumps, E reaches the dock
    assert q == {((1, 1), "N"): -1.0, ((1, 1), "E"): -1.0, ((1, 2), "N"): -1.0,
                 ((1, 2), "E"): -1.0}  # fmt: skip
    assert totals == [-4.0]


def test_q_learning_stops_at_max_steps():
    hall = Hall(HallMap.from_text("#####\n#R.D#\n#####\n"))
    q, totals = q_learning(hall, 3, 0.5, 1.0, 0.0, random.Random(0), 1)
    assert totals == [-1.0, -1.0, -1.0]


def test_q_learning_learns_the_route():
    hall = load_hall("small")
    for seed in range(5):
        q, _ = q_learning(hall, 400, 1.0, 1.0, 0.1, random.Random(seed), 2000)
        state, cost, rng = hall.reset(), 0, random.Random(0)
        for _ in range(50):
            state, reward, done = hall.step(greedy_action(q, state, hall.actions), rng)
            cost -= reward
            if done:
                break
        assert done and cost == 6


def test_q_learning_avoids_the_puddles():
    hall = load_hall("strip", slip=0.1)
    a_star_robot = -policy_values(hall, replanning_policy(hall))[hall.start]
    assert a_star_robot == pytest.approx(32.06, abs=0.005)
    for seed in range(3):
        q, totals = q_learning(hall, 1000, 0.1, 1.0, 0.1, random.Random(seed), 2000)
        policy = {s: greedy_action(q, s, hall.actions) for s in hall.states}
        assert -policy_values(hall, policy)[hall.start] <= 20
        assert len(totals) == 1000


def test_q_learning_needs_the_full_state_in_the_parcel_world():
    w = WarehouseMap.from_file("data/maps/parcels.txt")
    for seed in range(3):
        env = ParcelTask(w)
        q, _ = q_learning(env, 200, 0.5, 1.0, 0.1, random.Random(seed), 200)
        assert run_greedy(env, lambda s: greedy_action(q, s, env.actions), 200) == (19, 3)
        env = ParcelTask(w, state="cell")
        q, _ = q_learning(env, 200, 0.5, 1.0, 0.1, random.Random(seed), 200)
        assert run_greedy(env, lambda s: greedy_action(q, s, env.actions), 200)[1] < 3


# --- lesson 8.3 -------------------------------------------------------------------------


def test_reference_action_value_matches_the_worked_example():
    from introai.reinforcement.examples import bellman_exercise, bellman_worked
    from introai.reinforcement.hall import ACTIONS
    from introai.reinforcement.reference import action_value

    for ex in (bellman_worked(), bellman_exercise()):
        hall = Hall(HallMap.from_text(ex.map_text), slip=ex.slip)
        values = dict.fromkeys(hall.states, 0.0)
        values.update(ex.hall_values())
        for a in ACTIONS:
            assert action_value(hall, values, ex.cell, a, 1.0) == pytest.approx(ex.q(a))


def test_reference_value_iteration_and_policy():
    from introai.reinforcement.gridworld import aima_cell, aima_world
    from introai.reinforcement.reference import extract_policy, value_iteration

    values, sweeps = value_iteration(aima_world())
    assert round(values[aima_cell(1, 1)], 3) == 0.705 and sweeps == 37
    policy = extract_policy(aima_world(), values)
    assert policy[aima_cell(3, 1)] == "W"
    hall = load_hall("strip", slip=0.2)
    values, _ = value_iteration(hall, 0.9, 1e-9)
    policy = extract_policy(hall, values, 0.9)
    assert policy_values(hall, policy, gamma=0.9) == pytest.approx(values, abs=1e-6)


# --- lesson 8.4 -------------------------------------------------------------------------


def test_reference_reward_meets_the_goal_on_depot_puddles():
    from introai.reinforcement.reference import reward
    from introai.reinforcement.rewards import (
        RewardedHall,
        best_policy,
        ending,
        fastest_times,
        follow,
        route_time,
    )

    hall = load_hall("depot_puddles")
    model = RewardedHall(hall, lambda s, t: reward(hall, s, t))
    policy = best_policy(model)
    fastest = fastest_times(hall)
    for s in policy:
        route = follow(model, policy, s, len(hall.states))
        assert ending(hall, route) == "dock"
        assert route_time(hall, route) == fastest[s]


def test_reference_potential_shaping():
    from introai.reinforcement.reference import potential_shaping

    phi = {"a": -6.0, "b": -2.0, "end": 9.0}.__getitem__
    assert potential_shaping(phi, "a", "b", False, 0.9) == pytest.approx(0.9 * -2.0 + 6.0)
    assert potential_shaping(phi, "a", "end", True, 0.9) == pytest.approx(6.0)
