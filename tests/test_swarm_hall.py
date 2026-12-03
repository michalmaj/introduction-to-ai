import math
import random

import pytest

from introai.swarm import FLEET_SIZE, Hall, Robot, Rules, random_fleet


def approx_pair(value, expected):
    assert value == pytest.approx(expected, abs=1e-9)


def test_offset_inside_the_hall_is_the_plain_difference():
    hall = Hall()
    approx_pair(hall.offset((5.0, 5.0), (7.0, 4.0)), (2.0, -1.0))


@pytest.mark.parametrize(
    ("p", "q", "expected"),
    [
        ((19.0, 6.0), (1.0, 6.0), (2.0, 0.0)),  # east edge
        ((1.0, 6.0), (19.0, 6.0), (-2.0, 0.0)),  # west edge
        ((5.0, 11.5), (5.0, 0.5), (0.0, 1.0)),  # north edge
        ((5.0, 0.5), (5.0, 11.5), (0.0, -1.0)),  # south edge
        ((19.0, 11.0), (1.0, 1.0), (2.0, 2.0)),  # a corner
    ],
)
def test_offset_on_the_loop_takes_the_short_way(p, q, expected):
    approx_pair(Hall().offset(p, q), expected)


def test_offset_of_exactly_half_the_hall_is_not_shifted():
    hall = Hall()
    approx_pair(hall.offset((0.0, 0.0), (10.0, 6.0)), (10.0, 6.0))
    approx_pair(hall.offset((10.0, 6.0), (0.0, 0.0)), (-10.0, -6.0))


def test_offset_with_walls_is_the_plain_difference():
    approx_pair(Hall(loop=False).offset((19.0, 6.0), (1.0, 6.0)), (-18.0, 0.0))


def test_distance_is_the_length_of_the_offset():
    assert Hall().distance((19.0, 11.0), (1.0, 1.0)) == pytest.approx(math.hypot(2, 2))
    assert Hall(loop=False).distance((0.0, 0.0), (3.0, 4.0)) == pytest.approx(5.0)


def test_move_inside_the_hall_adds_the_velocity():
    robot = Hall().move((5.0, 5.0), (0.3, -0.4))
    assert isinstance(robot, Robot)
    approx_pair(robot.position, (5.3, 4.6))
    approx_pair(robot.velocity, (0.3, -0.4))


def test_move_on_the_loop_wraps_around():
    hall = Hall()
    approx_pair(hall.move((19.9, 6.0), (0.3, 0.0)).position, (0.2, 6.0))
    approx_pair(hall.move((0.1, 0.1), (-0.3, -0.2)).position, (19.8, 11.9))
    x, y = hall.move((0.0, 0.0), (-1e-17, 0.0)).position
    assert 0.0 <= x < hall.width and 0.0 <= y < hall.height


def test_move_with_walls_reflects():
    robot = Hall(loop=False).move((19.9, 6.0), (0.3, 0.1))
    approx_pair(robot.position, (19.8, 6.1))
    approx_pair(robot.velocity, (-0.3, 0.1))
    robot = Hall(loop=False).move((1.0, 0.1), (0.0, -0.3))
    approx_pair(robot.position, (1.0, 0.2))
    approx_pair(robot.velocity, (0.0, 0.3))


def test_rules_defaults():
    rules = Rules()
    assert (rules.radius, rules.personal_space) == (3.0, 1.0)
    assert (rules.separation, rules.alignment, rules.cohesion) == (0.05, 0.1, 0.01)
    assert (rules.min_speed, rules.max_speed) == (0.1, 0.4)


def test_random_fleet_is_reproducible_and_on_the_hall():
    hall = Hall()
    fleet = random_fleet(FLEET_SIZE, hall, random.Random(3))
    assert fleet == random_fleet(FLEET_SIZE, hall, random.Random(3))
    assert len(fleet) == FLEET_SIZE == 40
    for robot in fleet:
        x, y = robot.position
        assert 0 <= x <= hall.width and 0 <= y <= hall.height
        assert math.hypot(*robot.velocity) == pytest.approx(0.3)
