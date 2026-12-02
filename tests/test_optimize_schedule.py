import random

import pytest

from introai.csp import reference as csp_reference
from introai.csp.schedule import DAYS_DIR, DeliveryDay
from introai.optimize.exact import min_waiting
from introai.optimize.examples import OPTIMIZE_EXAMPLES, OPTIMIZE_EXERCISES
from introai.optimize.reference import (
    conflicts,
    mutate_schedule,
    placements,
    random_schedule,
    schedule_cost,
    schedule_ga,
    uniform_crossover,
    waiting,
)


def day(name):
    return DeliveryDay.from_file(DAYS_DIR / f"{name}.toml")


def test_placements_keep_hours_cold_and_arrival():
    rush = day("rush")
    d1, d7 = rush.delivery("D1"), rush.delivery("D7")
    assert placements(rush, d1) == [("R1", s) for s in range(8, 15)]
    assert placements(rush, d7)[:3] == [("R1", 12), ("R1", 13), ("R1", 14)]
    assert placements(rush, d7)[-1] == ("R3", 14)
    assert len(placements(rush, d7)) == 9


def test_random_schedule_uses_placements():
    rush = day("rush")
    for seed in range(20):
        schedule = random_schedule(rush, random.Random(seed))
        assert list(schedule) == [d.name for d in rush.deliveries]
        for d in rush.deliveries:
            assert schedule[d.name] in placements(rush, d)


def test_conflicts_count_broken_pairs_like_the_csp_checker():
    rush = day("rush")
    for seed in range(50):
        schedule = random_schedule(rush, random.Random(seed))
        binary = [v for v in csp_reference.schedule_violations(rush, schedule)
                  if v[0] in ("ramp", "forklift", "order")]  # fmt: skip
        assert conflicts(rush, schedule) == len(binary)


def test_examples_part_a_numbers():
    worked = OPTIMIZE_EXAMPLES["schedule_worked"]()
    assert (conflicts(worked.day, worked.schedule), waiting(worked.day, worked.schedule)) == (3, 1)
    assert schedule_cost(worked.day, worked.schedule, worked.weight) == 31
    ex = OPTIMIZE_EXAMPLES["schedule_exercise"]()
    assert (conflicts(ex.day, ex.schedule), waiting(ex.day, ex.schedule)) == (1, 3)
    assert schedule_cost(ex.day, ex.schedule, ex.weight) == 13
    cross = OPTIMIZE_EXAMPLES["crossover_exercise"]()
    draws = iter(cross.draws)
    child = {name: (cross.p[name] if next(draws) < 0.5 else cross.q[name]) for name in cross.p}
    assert child == {"A": ("R1", 8), "B": ("R2", 9), "C": ("R1", 10)}
    assert schedule_cost(cross.day, child, cross.weight) == 2
    assert {"pso_exercise", "schedule_exercise", "crossover_exercise"} <= OPTIMIZE_EXERCISES


def test_cost_uses_the_weight():
    ex = OPTIMIZE_EXAMPLES["schedule_worked"]()
    assert [schedule_cost(ex.day, ex.schedule, w) for w in (0, 1, 10)] == [1, 4, 31]


def test_crossover_and_mutation_make_new_dicts():
    rush = day("rush")
    a, b = random_schedule(rush, random.Random(1)), random_schedule(rush, random.Random(2))
    a0, b0 = dict(a), dict(b)
    child = uniform_crossover(a, b, random.Random(3))
    assert a == a0 and b == b0
    assert all(child[n] in (a[n], b[n]) for n in a)
    same = mutate_schedule(rush, a, random.Random(4), 0.0)
    assert same == a and same is not a
    changed = mutate_schedule(rush, a, random.Random(4), 1.0)
    assert a == a0
    assert all(changed[d.name] in placements(rush, d) for d in rush.deliveries)


def test_backtracking_optimum_and_ga_on_the_rush_day():
    rush = day("rush")
    csp = csp_reference.delivery_csp(rush)
    first = csp_reference.backtracking_search(
        csp, csp_reference.mrv, inference=csp_reference.forward_check
    )
    assert waiting(rush, first) == 21
    best, schedule = min_waiting(rush)
    assert best == 9 and waiting(rush, schedule) == 9
    assert csp_reference.schedule_violations(rush, schedule) == []
    results = []
    for seed in range(10):
        plan, history = schedule_ga(rush, random.Random(seed))
        assert len(history) == 201 and all(b <= a for a, b in zip(history, history[1:]))
        results.append((conflicts(rush, plan), waiting(rush, plan)))
    assert all(c == 0 and w <= 12 for c, w in results)


@pytest.mark.parametrize("name, valid", [("small", True), ("overbooked", False)])
def test_ga_on_feasibility_only(name, valid):
    d = day(name)
    plan, _ = schedule_ga(d, random.Random(0), weight=1000)
    assert (conflicts(d, plan) == 0) is valid
