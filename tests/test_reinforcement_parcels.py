import random

import pytest

from introai.agents.world import ACTIONS
from introai.reinforcement.parcels import ParcelTask, parcel_optimum, run_greedy
from introai.world.warehouse import WarehouseMap

MAPS = "data/maps/"


def parcels_map():
    return WarehouseMap.from_file(MAPS + "parcels.txt")


def test_the_optimum_of_the_parcels_map():
    assert parcel_optimum(parcels_map()) == 19
    assert parcel_optimum(WarehouseMap.from_file(MAPS + "small.txt")) == 0


def test_full_and_cell_states_on_the_same_trajectory():
    w = parcels_map()
    full, cell = ParcelTask(w), ParcelTask(w, state="cell")
    assert full.actions == cell.actions == ACTIONS
    assert full.reset() == ((1, 1), frozenset(w.parcels))
    assert cell.reset() == (1, 1)
    rng = random.Random(0)
    for action, reward in (("E", -1), ("E", -1), ("PICK", 9), ("PICK", -1), ("WAIT", -1)):
        s_full, r_full, d_full = full.step(action, rng)
        s_cell, r_cell, d_cell = cell.step(action, rng)
        assert r_full == r_cell == reward
        assert d_full is d_cell is False
        assert s_cell == s_full[0]
    assert s_cell == (1, 3)
    assert s_full[1] == frozenset(w.parcels) - {(1, 3)}


def test_the_episode_ends_when_every_parcel_is_collected():
    w = WarehouseMap.from_text("#####\n#RPD#\n#####\n")
    env = ParcelTask(w)
    rng = random.Random(0)
    env.reset()
    env.step("E", rng)
    assert env.step("PICK", rng) == (((1, 2), frozenset()), 9, True)
    with pytest.raises(RuntimeError, match="reset"):
        env.step("E", rng)


def test_step_needs_a_reset_and_a_known_state_kind():
    with pytest.raises(RuntimeError, match="reset"):
        ParcelTask(parcels_map()).step("E", random.Random(0))
    with pytest.raises(ValueError, match="state"):
        ParcelTask(parcels_map(), state="parcels")


def test_run_greedy_scores_a_policy():
    w = WarehouseMap.from_text("#####\n#RPD#\n#####\n")
    plan = iter(["E", "PICK"])
    assert run_greedy(ParcelTask(w), lambda state: next(plan), 10) == (8, 1)
    assert run_greedy(ParcelTask(w), lambda state: "WAIT", 10) == (-10, 0)
