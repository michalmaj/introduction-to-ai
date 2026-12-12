import pytest

from introai.reinforcement.gridworld import GridWorld, aima_cell, aima_world
from introai.reinforcement.planning import greedy_from_values, policy_values, value_iteration


def test_aima_cell_turns_the_book_coordinates_into_rows_and_columns():
    assert aima_cell(1, 1) == (2, 0)
    assert aima_cell(4, 3) == (0, 3)
    assert aima_cell(4, 2) == (1, 3)
    assert aima_cell(2, 2) == (1, 1)


def test_the_aima_world_layout():
    world = aima_world()
    assert len(world.states) == 11
    assert aima_cell(2, 2) not in world.states
    assert world.is_terminal(aima_cell(4, 3)) and world.is_terminal(aima_cell(4, 2))
    assert not world.is_terminal(aima_cell(1, 1))
    assert world.actions == ("N", "E", "S", "W")
    assert world.start is None


@pytest.mark.parametrize("slip", [0.0, 0.1, 0.25])
def test_outcomes_sum_to_one(slip):
    world = aima_world(slip=slip)
    for s in world.states:
        for a in world.actions:
            assert sum(o.probability for o in world.outcomes(s, a)) == pytest.approx(1.0)


def test_moves_slips_walls_and_exits():
    world = aima_world()
    # from (3, 2) east is the -1 exit; the slips go north and south
    got = {(o.next_state, o.done): (round(o.probability, 9), round(o.reward, 9))
           for o in world.outcomes(aima_cell(3, 2), "E")}  # fmt: skip
    assert got == {
        (aima_cell(4, 2), True): (0.8, -1.04),
        (aima_cell(3, 3), False): (0.1, -0.04),
        (aima_cell(3, 1), False): (0.1, -0.04),
    }
    # from (1, 1) north goes up; west and the slip south hit the edge and stay
    got = {o.next_state: round(o.probability, 9) for o in world.outcomes(aima_cell(1, 1), "W")}
    assert got == {aima_cell(1, 1): 0.9, aima_cell(1, 2): 0.1}
    # the wall at (2, 2): moving east from (1, 2) stays in place
    got = {o.next_state: round(o.probability, 9) for o in world.outcomes(aima_cell(1, 2), "E")}
    assert got == {aima_cell(1, 2): 0.8, aima_cell(1, 3): 0.1, aima_cell(1, 1): 0.1}


def test_the_book_values_and_policy():
    world = aima_world()
    values, sweeps = value_iteration(world)
    assert round(values[aima_cell(1, 1)], 3) == 0.705
    assert round(values[aima_cell(3, 3)], 3) == 0.918
    assert round(values[aima_cell(1, 3)], 3) == 0.812
    assert values[aima_cell(4, 3)] == 0.0
    assert sweeps == 37
    policy = greedy_from_values(world, values)
    rows = [
        "".join(policy.get((r, c), "·") if (r, c) in world.states else "#" for c in range(4))
        for r in range(3)
    ]
    assert rows == ["EEE·", "N#N·", "NWWW"]


def test_the_step_reward_changes_the_policy():
    world = aima_world(step_reward=-0.4)
    values, _ = value_iteration(world)
    assert round(values[aima_cell(1, 1)], 3) == -1.6
    world = aima_world(step_reward=-2.0)
    values, _ = value_iteration(world)
    policy = greedy_from_values(world, values)
    assert policy[aima_cell(3, 2)] == "E"  # straight into the -1 exit
    assert policy_values(world, policy)[aima_cell(3, 2)] == pytest.approx(values[aima_cell(3, 2)])


def test_a_custom_grid():
    world = GridWorld(rows=1, cols=3, walls=(), exits={(0, 2): 5.0}, step_reward=-1.0, slip=0.0)
    values, _ = value_iteration(world)
    assert values == pytest.approx({(0, 0): 3.0, (0, 1): 4.0, (0, 2): 0.0})


def test_invalid_grids_are_refused():
    with pytest.raises(ValueError, match="slip"):
        GridWorld(rows=1, cols=3, walls=(), exits={(0, 2): 1.0}, step_reward=-1.0, slip=0.6)
    with pytest.raises(ValueError, match="exit"):
        GridWorld(rows=1, cols=3, walls=(), exits={(0, 5): 1.0}, step_reward=-1.0, slip=0.0)
    with pytest.raises(ValueError, match="exit"):
        GridWorld(rows=1, cols=3, walls=[(0, 2)], exits={(0, 2): 1.0}, step_reward=-1.0,
                  slip=0.0)  # fmt: skip
