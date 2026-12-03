import math
import random
import statistics

import pytest

from introai.swarm import Hall, Robot, Rules, random_fleet
from introai.swarm.examples import (
    SWARM_EXAMPLES,
    SWARM_EXERCISES,
    boids_exercise,
    boids_worked,
    polarization_exercise,
)
from introai.swarm.reference import (
    alignment,
    closest_distance,
    cohesion,
    groups,
    neighbours,
    new_velocity,
    polarization,
    separation,
    simulate,
    step,
    with_heading_noise,
)


def approx(value, expected, tol=1e-9):
    assert value == pytest.approx(expected, abs=tol)


def others(example):
    near = neighbours(example.hall, example.fleet, 0, example.rules.radius)
    return near, [example.fleet[j] for j in near]


def test_part_a_numbers_of_lesson_4_6():
    ex = boids_exercise()
    near, seen = others(ex)
    me = ex.fleet[0]
    assert near == [1, 2, 3]
    approx(separation(ex.hall, me, seen, ex.rules.personal_space), (0.0, -2.0))
    approx(alignment(me, seen), (0.1, -0.1))
    approx(cohesion(ex.hall, me, seen), (0.0, -0.5))
    approx(new_velocity(ex.hall, ex.fleet, 0, ex.rules), (0.3 / math.sqrt(2), -0.3 / math.sqrt(2)))
    assert polarization(polarization_exercise()) == pytest.approx(0.5)


def test_worked_example_of_lesson_4_6():
    ex = boids_worked()
    near, seen = others(ex)
    me = ex.fleet[0]
    assert ex.rules == Rules()
    assert near == [1, 2, 3]
    approx(separation(ex.hall, me, seen, ex.rules.personal_space), (-1.2, -1.6))
    approx(alignment(me, seen), (-0.1, 0.0))
    approx(cohesion(ex.hall, me, seen), (1.0, -0.4))
    approx(new_velocity(ex.hall, ex.fleet, 0, ex.rules), (0.24, -0.084))


def test_examples_registry():
    assert set(SWARM_EXERCISES) <= set(SWARM_EXAMPLES)
    assert SWARM_EXERCISES == {"boids_exercise", "polarization_exercise"}
    assert SWARM_EXAMPLES["boids_worked"]().names[0] == "M"


def test_neighbours_are_strictly_inside_the_radius_and_exclude_the_robot():
    hall = Hall()
    fleet = [
        Robot((5.0, 5.0), (0.1, 0.0)),
        Robot((8.0, 5.0), (0.1, 0.0)),  # exactly 3 away: not seen
        Robot((7.9, 5.0), (0.1, 0.0)),
        Robot((5.0, 5.0), (0.1, 0.0)),  # same spot: seen
    ]
    assert neighbours(hall, fleet, 0, 3.0) == [2, 3]


def test_an_isolated_robot_gets_no_steering():
    hall = Hall()
    me = Robot((5.0, 5.0), (0.2, 0.1))
    assert separation(hall, me, [], 1.0) == (0.0, 0.0)
    assert alignment(me, []) == (0.0, 0.0)
    assert cohesion(hall, me, []) == (0.0, 0.0)
    assert new_velocity(hall, [me], 0, Rules()) == pytest.approx((0.2, 0.1))


def test_a_head_on_pair_keeps_its_velocity_when_steering_cancels_it():
    hall = Hall()
    fleet = [Robot((5.0, 5.0), (0.2, 0.0)), Robot((7.0, 5.0), (-0.2, 0.0))]
    rules = Rules(separation=0.0, alignment=0.5, cohesion=0.0)
    assert new_velocity(hall, fleet, 0, rules) == (0.2, 0.0)
    assert new_velocity(hall, fleet, 1, rules) == (-0.2, 0.0)


def test_speed_is_scaled_up_to_the_minimum():
    hall = Hall()
    fleet = [Robot((5.0, 5.0), (0.03, 0.04))]
    approx(new_velocity(hall, fleet, 0, Rules()), (0.06, 0.08))


def test_step_is_synchronous():
    hall = Hall()
    fleet = [
        Robot((5.0, 5.0), (0.2, 0.0)),
        Robot((6.0, 5.0), (0.0, 0.2)),
        Robot((5.0, 7.0), (-0.2, 0.1)),
    ]
    rules = Rules(separation=0.1, alignment=0.5, cohesion=0.2)
    expected = [Robot(r.position, new_velocity(hall, fleet, i, rules)) for i, r in enumerate(fleet)]
    expected = [hall.move(r.position, r.velocity) for r in expected]
    result = step(hall, fleet, rules)
    for got, want in zip(result, expected, strict=True):
        approx(got.position, want.position)
        approx(got.velocity, want.velocity)
    # robot 0 by hand: neighbours 1 (offset (1, 0), not closer than 1) and 2 (offset (0, 2));
    # alignment (−0.3, 0.15), cohesion (0.5, 1); (0.2, 0) + 0.5·A + 0.2·C = (0.15, 0.275)
    approx(result[0].velocity, (0.15, 0.275))


def test_step_does_not_change_its_input():
    hall = Hall()
    fleet = random_fleet(10, hall, random.Random(1))
    copy = list(fleet)
    step(hall, fleet, Rules())
    assert fleet == copy


def test_polarization_uses_headings_not_speeds():
    assert polarization([Robot((0, 0), (0.1, 0.0)), Robot((1, 1), (0.4, 0.0))]) == pytest.approx(1)
    assert polarization([Robot((0, 0), (0.1, 0.0)), Robot((1, 1), (-0.4, 0.0))]) == pytest.approx(
        0, abs=1e-12
    )


def test_simulate_records_polarization_after_every_step():
    hall = Hall()
    fleet = random_fleet(10, hall, random.Random(2))
    final, history = simulate(hall, fleet, Rules(), 5)
    assert len(history) == 6
    assert history[0] == pytest.approx(polarization(fleet))
    assert history[-1] == pytest.approx(polarization(final))


def phi_after(rules, seed, steps=300):
    hall = Hall()
    _, history = simulate(hall, random_fleet(40, hall, random.Random(seed)), rules, steps)
    return history[-1]


def test_alignment_orders_the_fleet():
    ordered = [phi_after(Rules(alignment=0.3), seed) for seed in range(10)]
    disordered = [phi_after(Rules(alignment=0.0), seed) for seed in range(10)]
    assert sum(phi >= 0.9 for phi in ordered) >= 8, ordered
    assert sum(phi <= 0.5 for phi in disordered) >= 8, disordered
    assert statistics.median(ordered) > 0.95


def test_without_separation_robots_pile_up():
    hall = Hall()
    piled = 0
    for seed in range(5):
        fleet, _ = simulate(
            hall, random_fleet(40, hall, random.Random(seed)), Rules(separation=0.0), 300
        )
        piled += closest_distance(hall, fleet) < 0.3
    assert piled >= 4
    fleet, _ = simulate(hall, random_fleet(40, hall, random.Random(0)), Rules(), 300)
    assert closest_distance(hall, fleet) > 0.3


def test_groups_counts_robots_that_see_each_other_through_others():
    hall = Hall()
    fleet = [
        Robot((1.0, 1.0), (0.1, 0)),
        Robot((3.0, 1.0), (0.1, 0)),
        Robot((5.0, 1.0), (0.1, 0)),
        Robot((12.0, 6.0), (0.1, 0)),
    ]
    assert groups(hall, fleet, 3.0) == 2
    assert groups(hall, fleet, 1.0) == 4


def test_heading_noise_keeps_speeds_and_positions():
    fleet = random_fleet(10, Hall(), random.Random(4))
    noisy = with_heading_noise(fleet, random.Random(5), 1.0)
    for before, after in zip(fleet, noisy, strict=True):
        assert after.position == before.position
        assert math.hypot(*after.velocity) == pytest.approx(math.hypot(*before.velocity))
        turn = math.atan2(after.velocity[1], after.velocity[0]) - math.atan2(
            before.velocity[1], before.velocity[0]
        )
        turn = (turn + math.pi) % (2 * math.pi) - math.pi
        assert abs(turn) <= 0.5 + 1e-9
    assert with_heading_noise(fleet, random.Random(5), 0.0) == fleet
