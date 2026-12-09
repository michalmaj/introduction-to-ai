import math
import random

import pytest

from introai.learning.stations import (
    BUSY_ZONES,
    PICKS_DIR,
    mean_straight,
    mean_walk,
    nearest_free_cell,
    pick_spots,
    picking_map,
    picks,
    read_picks,
    sample_picks,
    walking_distances,
    walking_medoids,
    write_picks,
)
from introai.world.reference import manhattan
from introai.world.warehouse import WarehouseMap

HALL = WarehouseMap.from_text("#######\n#R....#\n#.....#\n#....D#\n#######\n")
AISLE = WarehouseMap.from_text("#######\n#R....#\n#.###.#\n#....D#\n#######\n")


def test_pick_spots_are_free_cells_next_to_a_shelf():
    warehouse = picking_map()
    spots = pick_spots(warehouse)
    assert len(spots) == 272
    assert spots == sorted(spots)
    inner = {
        c
        for c in warehouse.walls
        if 0 < c[0] < warehouse.rows - 1 and 0 < c[1] < warehouse.cols - 1
    }
    for r, c in spots:
        assert warehouse.is_free((r, c))
        assert any((r + dr, c + dc) in inner for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0)))
    assert pick_spots(AISLE) == [(1, 2), (1, 3), (1, 4), (2, 1), (2, 5), (3, 2), (3, 3), (3, 4)]


def test_sample_picks_and_the_file(tmp_path):
    warehouse = picking_map()
    rows = sample_picks(warehouse, 600, random.Random(81))
    assert rows == picks()
    assert rows == sample_picks(warehouse, 600, random.Random(81))
    assert all(isinstance(v, float) for p in rows for v in p)
    spots = set(pick_spots(warehouse))
    assert all((int(r), int(c)) in spots for r, c in rows)
    path = tmp_path / "picks.csv"
    write_picks(path, rows)
    assert path.read_text(encoding="utf-8") == (PICKS_DIR / "picks.csv").read_text(encoding="utf-8")
    assert read_picks(path) == rows


def test_busy_zones_are_busier():
    rows = picks()

    def near(point, zone):
        return math.dist(point, zone) <= 4

    busy = sum(any(near(p, z) for z in BUSY_ZONES) for p in rows)
    spots = pick_spots(picking_map())
    busy_spots = sum(any(near(s, z) for z in BUSY_ZONES) for s in spots)
    assert busy / len(rows) > 2 * busy_spots / len(spots)


@pytest.mark.parametrize(
    "text, message",
    [
        ("", "line 1"),
        ("x,y\n1,2\n", "line 1"),
        ("row,col\n1,2\n3\n", "line 3"),
        ("row,col\n1,two\n", "line 2"),
    ],
)
def test_read_picks_errors(tmp_path, text, message):
    path = tmp_path / "bad.csv"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        read_picks(path)


def test_walking_distances():
    dist = walking_distances(HALL, [(1, 1)])
    for r in range(1, 4):
        for c in range(1, 6):
            assert dist[(r, c)] == manhattan((r, c), (1, 1))
    around = walking_distances(AISLE, [(2, 1)])
    assert around[(2, 5)] == 6  # around the shelf, not 4 across it
    assert (2, 3) not in around  # shelves are never reached
    both = walking_distances(AISLE, [(2, 1), (2, 5)])
    assert both[(1, 3)] == 3 and both[(2, 5)] == 0


def test_nearest_free_cell():
    assert nearest_free_cell(AISLE, (2.0, 3.0)) == (1, 3)  # four at distance 1: row first
    assert nearest_free_cell(AISLE, (2.2, 2.4)) == (3, 2)
    assert nearest_free_cell(AISLE, (1.0, 4.0)) == (1, 4)
    assert nearest_free_cell(HALL, (2.5, 2.5)) == (2, 2)


def test_mean_straight_and_walk():
    points = [(1.0, 1.0), (3.0, 5.0)]
    assert mean_straight(points, [(1.0, 1.0)]) == pytest.approx((0 + math.dist((3, 5), (1, 1))) / 2)
    assert mean_walk(AISLE, [(2.0, 1.0), (2.0, 5.0)], [(2, 1)]) == pytest.approx(3.0)
    assert mean_walk(AISLE, [(2.0, 5.0)], [(2, 1), (3, 5)]) == pytest.approx(1.0)


def test_walking_medoids():
    points = [(2.0, 1.0), (1.0, 2.0), (2.0, 5.0), (3.0, 4.0)]
    medoids = walking_medoids(AISLE, points, [0, 0, 1, 1], 2)
    assert all(AISLE.is_free(c) for c in medoids)
    walk = walking_distances(AISLE, [medoids[0]])
    assert walk[(2, 1)] + walk[(1, 2)] == 2  # the best a single cell can do for cluster 0
    assert medoids[0] == (1, 1)  # ties: (1, 1), (1, 2), (2, 1) all sum to 2; row, then column
    warehouse = picking_map()
    rows = picks()[:60]
    for cell in walking_medoids(warehouse, rows, [i % 3 for i in range(60)], 3):
        assert warehouse.is_free(cell)
