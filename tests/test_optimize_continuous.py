import math
import random

import pytest

from introai.optimize.continuous import (
    HALL,
    STATIONS_BEST,
    WORK_STATIONS,
    random_position,
    rastrigin,
    rastrigin_problem,
    stations_problem,
)
from introai.optimize.examples import OPTIMIZE_EXAMPLES
from introai.optimize.reference import move, pso, random_search, update_velocity
from introai.trace import record


def test_rastrigin_has_its_minimum_at_zero():
    assert rastrigin([0.0, 0.0]) == 0
    assert rastrigin([1.0, 0.0]) == pytest.approx(1.0)
    assert rastrigin([0.5, 0.5]) == pytest.approx(40.5)
    problem = rastrigin_problem(3)
    assert problem.bounds == [(-5.12, 5.12)] * 3
    assert problem.dim == 3


def test_cost_emits_evaluate_events_and_checks_the_length():
    problem = rastrigin_problem(2)
    with record(kinds={"evaluate"}) as trace:
        value = problem.cost([1.0, 0.0])
    assert [(e.data["x"], e.data["value"]) for e in trace.of_kind("evaluate")] == [
        ((1.0, 0.0), value)
    ]
    with pytest.raises(ValueError, match="2 numbers"):
        problem.cost([1.0])
    with pytest.raises(ValueError, match="numbers"):
        problem.cost(["a", 1.0])


def test_work_stations_lie_in_the_hall_in_four_clusters():
    assert len(WORK_STATIONS) == 60
    assert HALL == (20.0, 12.0)
    assert all(0 <= x <= 20 and 0 <= y <= 12 for x, y in WORK_STATIONS)
    rng = random.Random(0)
    first = (rng.gauss(4, 1.2), rng.gauss(3, 1.2))
    assert WORK_STATIONS[0] == pytest.approx((min(20, max(0, first[0])), min(12, max(0, first[1]))))
    centres = [(4, 3), (4, 9), (15, 6), (10, 9)]
    for k, (cx, cy) in enumerate(centres):
        xs = [x for x, _ in WORK_STATIONS[15 * k : 15 * k + 15]]
        ys = [y for _, y in WORK_STATIONS[15 * k : 15 * k + 15]]
        assert abs(sum(xs) / 15 - cx) < 1 and abs(sum(ys) / 15 - cy) < 1


def test_stations_cost_is_the_mean_distance_to_the_nearest_station():
    problem = stations_problem(1)
    assert problem.bounds == [(0, 20.0), (0, 12.0)]
    x = [10.0, 6.0]
    expected = sum(math.hypot(px - 10, py - 6) for px, py in WORK_STATIONS) / 60
    assert problem.cost(x) == pytest.approx(expected)
    three = stations_problem()
    assert three.dim == 6
    assert three.cost([4, 3, 4, 9, 12, 7]) > STATIONS_BEST


def test_random_position_is_in_the_bounds_and_reproducible():
    problem = stations_problem()
    x = random_position(problem, random.Random(1))
    assert len(x) == 6 and x == random_position(problem, random.Random(1))
    assert all(lo <= v <= hi for v, (lo, hi) in zip(x, problem.bounds))


def test_update_velocity_and_move_on_the_examples():
    for name in ("pso_worked", "pso_exercise"):
        ex = OPTIMIZE_EXAMPLES[name]()
        v = update_velocity(ex.v, ex.x, ex.p, ex.g, ex.r1, ex.r2, ex.w, ex.c1, ex.c2)
        x = move(ex.x, v, ex.bounds)
        if name == "pso_worked":
            assert v == pytest.approx([1.45, 0.65]) and x == pytest.approx([4.45, 5.65])
        else:
            assert v == pytest.approx([2.3, 2.65]) and x == pytest.approx([6.3, 12.0])


def test_move_clips_both_ends():
    assert move([1.0, 5.0], [-3.0, 10.0], [(0, 4), (0, 12)]) == [0, 12]


def test_pso_history_and_bounds():
    problem = stations_problem()
    with record(kinds={"evaluate"}) as trace:
        best, history = pso(problem, 10, 20, random.Random(0))
    assert len(history) == 21
    assert all(b <= a for a, b in zip(history, history[1:]))
    values = [e.data["value"] for e in trace.of_kind("evaluate")]
    assert len(values) == 10 * 21
    assert history[-1] == min(values) == problem.cost(best)
    for event in trace.of_kind("evaluate"):
        assert all(lo <= v <= hi for v, (lo, hi) in zip(event.data["x"], problem.bounds))
    assert pso(problem, 10, 20, random.Random(0)) == (best, history)


def test_pso_quality_on_the_pinned_problems():
    stations = [pso(stations_problem(), 30, 200, random.Random(s))[1][-1] for s in range(10)]
    assert sum(v <= STATIONS_BEST + 0.005 for v in stations) >= 8
    plane = [pso(rastrigin_problem(2), 30, 200, random.Random(s))[1][-1] for s in range(10)]
    assert all(v <= 0.01 for v in plane)
    wide = [random_search(rastrigin_problem(10), random.Random(s), 6030) for s in range(3)]
    deep = [pso(rastrigin_problem(10), 30, 200, random.Random(s))[1][-1] for s in range(3)]
    assert max(deep) < min(wide)
