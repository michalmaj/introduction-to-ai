import random

import pytest

from introai.logic.hall import HALLS_DIR, FloodedHall
from introai.logic.reference import describe_cell, dpll_entails, explore
from introai.probability.hall import (
    cautious_explore,
    damp_name,
    frontier,
    hall_evidence,
    hall_network,
    random_flooded_hall,
    water_name,
    water_probabilities,
)
from introai.probability.reference import enumeration_ask

WORKED = FloodedHall.from_text("R..\n..W\n...\n")
WORKED_VISITED = [(1, 1), (1, 2), (1, 3), (2, 2)]


def test_names_and_the_frontier():
    assert water_name((2, 3)) == "W23" and damp_name((1, 4)) == "D14"
    assert frontier(WORKED, WORKED_VISITED) == [(2, 1), (2, 3), (3, 2)]
    assert frontier(WORKED, [(1, 1)]) == [(1, 2), (2, 1)]


def test_hall_network_has_water_then_damp_nodes():
    net = hall_network(WORKED, WORKED_VISITED, 0.2)
    cells = sorted(WORKED_VISITED + frontier(WORKED, WORKED_VISITED))
    damp = [damp_name(c) for c in WORKED_VISITED]
    assert net.variables == [water_name(c) for c in cells] + damp
    assert net["W21"].parents == () and net["W21"].cpt == {(): 0.2}
    node = net["D22"]
    assert node.parents == ("W12", "W21", "W23", "W32")
    assert node.cpt[(False, False, False, False)] == 0
    assert all(p == 1 for row, p in node.cpt.items() if any(row))


def test_hall_evidence():
    assert hall_evidence(WORKED, WORKED_VISITED) == {
        "W11": False,
        "W12": False,
        "W13": False,
        "W22": False,
        "D11": False,
        "D12": False,
        "D13": True,
        "D22": True,
    }


def test_water_probabilities_by_hand():
    assert water_probabilities(FloodedHall.from_text("RW\n"), [(1, 1)], 0.2) == {(1, 2): 1.0}
    assert water_probabilities(FloodedHall.from_text("R.\n"), [(1, 1)], 0.2) == {(1, 2): 0.0}
    probs = water_probabilities(FloodedHall.from_text("RW\n..\n"), [(1, 1)], 0.2)
    assert probs == pytest.approx({(1, 2): 0.2 / 0.36, (2, 1): 0.2 / 0.36})


def test_water_probabilities_match_enumeration_on_the_network():
    rng = random.Random(0)
    for _ in range(15):
        hall = random_flooded_hall(4, 4, 0.2, rng)
        run = cautious_explore(hall, 0.2, 1.0)
        visited = [c for c in run.visited if c not in hall.water]
        for prior in (0.1, 0.3):
            probs = water_probabilities(hall, visited, prior)
            net = hall_network(hall, visited, prior)
            evidence = hall_evidence(hall, visited)
            assert list(probs) == frontier(hall, visited)
            for cell, p in probs.items():
                assert p == pytest.approx(enumeration_ask(net, water_name(cell), evidence)[True])


def test_with_threshold_zero_the_robot_goes_where_logic_proves_it_safe():
    for name in ("flooded_4x4", "flooded_5x5"):
        hall = FloodedHall.from_file(HALLS_DIR / f"{name}.txt")
        run = cautious_explore(hall, 0.2, 0.0)
        logical = explore(hall, describe_cell, dpll_entails)
        assert run.visited == logical.visited
        assert run.risks == [0.0] * (len(run.visited) - 1)
        assert run.outcome in ("done", "too risky")


def test_cautious_explore_takes_the_least_risky_cell_and_can_drown():
    hall = FloodedHall.from_file(HALLS_DIR / "flooded_4x4.txt")
    run = cautious_explore(hall, 0.2, 1.0)
    assert run.outcome in ("done", "drowned")
    assert len(run.risks) == len(run.visited) - 1
    assert (run.visited[-1] in hall.water) == (run.outcome == "drowned")
    rng = random.Random(4)
    outcomes = {cautious_explore(random_flooded_hall(5, 5, 0.2, rng), 0.2, 1.0).outcome
                for _ in range(40)}  # fmt: skip
    assert outcomes == {"done", "drowned"}


def test_the_robot_never_enters_certain_water():
    run = cautious_explore(FloodedHall.from_text("RW\n"), 0.2, 1.0)
    assert (run.visited, run.outcome) == ([(1, 1)], "done")
    run = cautious_explore(FloodedHall.from_text("R.W\n...\n"), 0.2, 1.0)
    assert run.outcome == "done" and (1, 3) not in run.visited


def test_the_threshold_is_inclusive_and_probabilities_can_be_swapped():
    hall = FloodedHall.from_text("RW\n..\n")
    p = 0.2 / 0.36
    assert cautious_explore(hall, 0.2, p).visited[:2] == [(1, 1), (1, 2)]
    assert cautious_explore(hall, 0.2, p - 1e-9).outcome == "too risky"
    seen = []

    def spy(hall, visited, prior):
        seen.append(list(visited))
        return water_probabilities(hall, visited, prior)

    cautious_explore(hall, 0.2, 0.0, probabilities=spy)
    assert seen == [[(1, 1)]]


def test_random_flooded_halls():
    rng = random.Random(7)
    halls = [random_flooded_hall(5, 6, 0.25, rng) for _ in range(300)]
    for hall in halls:
        assert (hall.rows, hall.cols, hall.start) == (5, 6, (1, 1))
        assert not hall.water & {(1, 1), (1, 2), (2, 1)}
    share = sum(len(h.water) for h in halls) / (300 * 27)
    assert 0.22 < share < 0.28
    again = random_flooded_hall(5, 6, 0.25, random.Random(7))
    assert again.text() == halls[0].text()


def test_a_risk_equal_to_the_threshold_up_to_rounding_is_taken():
    hall = FloodedHall.from_text("R.\n")

    def just_above(hall, visited, prior):
        return {} if (1, 2) in visited else {(1, 2): 0.2 + 1e-15}

    run = cautious_explore(hall, 0.2, 0.2, probabilities=just_above)
    assert run.visited == [(1, 1), (1, 2)]
