import random

import pytest

from introai.optimize import (
    SMALL_ORDER_OPTIMUM,
    DistanceTable,
    PickingProblem,
    exponential_schedule,
    large_order,
    pick_cells,
    picking_order,
    picking_warehouse,
    small_order,
)
from introai.optimize.examples import OPTIMIZE_EXAMPLES
from introai.trace import record

WORKED_ROWS = [
    [0, 15, 8, 12, 7],
    [15, 0, 13, 11, 8],
    [8, 13, 0, 6, 13],
    [12, 11, 6, 0, 11],
    [7, 8, 13, 11, 0],
]


def table(problem):
    return [[problem.distance(a, b) for b in range(problem.n + 1)] for a in range(problem.n + 1)]


def test_picking_map_shape_and_dock():
    warehouse = picking_warehouse()
    assert (warehouse.rows, warehouse.cols) == (18, 42)
    assert warehouse.dock == (16, 1)
    assert warehouse.start == (16, 2)


def test_picking_map_has_168_pick_cells_in_row_major_order():
    cells = pick_cells(picking_warehouse())
    assert len(cells) == 168
    assert cells == sorted(cells)
    assert (16, 1) not in cells and (1, 5) not in cells


def test_picking_problem_distances_of_the_worked_example():
    problem = PickingProblem(picking_warehouse(), [(10, 10), (8, 1), (7, 4), (15, 7)])
    assert problem.n == 4
    assert problem.dock == (16, 1)
    assert problem.cells[0] == (16, 1)
    assert table(problem) == WORKED_ROWS


def test_tour_length_sums_the_closed_tour():
    problem = PickingProblem(picking_warehouse(), [(10, 10), (8, 1), (7, 4), (15, 7)])
    assert problem.tour_length([1, 2, 3, 4]) == 52
    assert problem.tour_length((2, 3, 1, 4)) == 40


def test_tour_length_emits_evaluate_events_only_when_recorded():
    problem = DistanceTable(WORKED_ROWS)
    problem.tour_length([1, 2, 3, 4])
    with record(kinds={"evaluate"}) as trace:
        problem.tour_length([1, 2, 3, 4])
        problem.tour_length([2, 3, 1, 4])
    assert [(e.data["tour"], e.data["length"]) for e in trace.of_kind("evaluate")] == [
        ((1, 2, 3, 4), 52),
        ((2, 3, 1, 4), 40),
    ]


@pytest.mark.parametrize(
    "tour, words",
    [
        ([1, 2, 3], "every stop"),
        ([1, 2, 2, 4], "every stop"),
        ([1, 2, 3, 5], "every stop"),
        ([0, 1, 2, 3, 4], "dock"),
        (["a", 2, 3, 4], "stop numbers"),
    ],
)
def test_tour_length_rejects_invalid_tours(tour, words):
    with pytest.raises(ValueError, match=words):
        DistanceTable(WORKED_ROWS).tour_length(tour)


def test_random_tour_is_a_reproducible_permutation():
    problem = small_order()
    first = problem.random_tour(random.Random(3))
    assert sorted(first) == list(range(1, 13))
    assert problem.random_tour(random.Random(3)) == first
    assert problem.random_tour(random.Random(4)) != first


def test_route_joins_the_dock_and_every_stop_through_free_cells():
    problem = PickingProblem(picking_warehouse(), [(10, 10), (8, 1), (7, 4), (15, 7)])
    cells = problem.route([2, 3, 1, 4])
    assert cells[0] == cells[-1] == problem.dock
    assert len(cells) == 40 + 1
    for a, b in zip(cells, cells[1:]):
        assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
        assert problem.warehouse.is_free(b)
    for stop in problem.cells[1:]:
        assert stop in cells


def test_picking_problem_rejects_bad_cells():
    warehouse = picking_warehouse()
    with pytest.raises(ValueError, match="obstacle"):
        PickingProblem(warehouse, [(2, 2)])
    with pytest.raises(ValueError, match="dock"):
        PickingProblem(warehouse, [(16, 1)])
    with pytest.raises(ValueError, match="twice"):
        PickingProblem(warehouse, [(7, 4), (7, 4)])


def test_picking_order_is_a_seeded_sample_of_pick_cells():
    cells = pick_cells(picking_warehouse())
    problem = picking_order(12, 0)
    assert list(problem.cells[1:]) == random.Random(0).sample(cells, 12)
    assert picking_order(12, 0).cells == problem.cells
    assert small_order().cells == problem.cells
    assert SMALL_ORDER_OPTIMUM == 124
    assert large_order().cells == picking_order(40, 1).cells


@pytest.mark.parametrize(
    "rows, words",
    [
        ([[0, 1], [2, 0]], "symmetric"),
        ([[0, 1, 2], [1, 0, 3]], "square"),
        ([[1, 1], [1, 0]], "diagonal"),
        ([[0, 0], [0, 0]], "positive"),
        ([[0, 1.5], [1.5, 0]], "whole"),
        ([[0]], "at least one stop"),
    ],
)
def test_distance_table_validation(rows, words):
    with pytest.raises(ValueError, match=words):
        DistanceTable(rows)


def test_distance_table_interface():
    problem = DistanceTable(WORKED_ROWS)
    assert problem.n == 4
    assert problem.distance(2, 3) == 6
    assert table(problem) == WORKED_ROWS


def test_exponential_schedule_follows_aima():
    schedule = exponential_schedule(10, 0.5, 4)
    assert schedule(1) == pytest.approx(10 * 2.718281828459045**-0.5)
    assert schedule(3) > 0
    assert schedule(4) == 0
    assert schedule(100) == 0
    assert exponential_schedule(5, 0, 3)(2) == 5


@pytest.mark.parametrize("args", [(0, 0.1, 10), (5, -0.1, 10), (5, 0.1, 0)])
def test_exponential_schedule_validation(args):
    with pytest.raises(ValueError):
        exponential_schedule(*args)


def test_map_examples_have_the_pinned_tables():
    worked = OPTIMIZE_EXAMPLES["two_opt_worked"]()
    exercise = OPTIMIZE_EXAMPLES["two_opt_exercise"]()
    assert table(worked.problem) == WORKED_ROWS
    assert table(exercise.problem) == [
        [0, 16, 7, 10, 16],
        [16, 0, 11, 12, 6],
        [7, 11, 0, 9, 9],
        [10, 12, 9, 0, 10],
        [16, 6, 9, 10, 0],
    ]
    assert worked.start == exercise.start == [1, 2, 3, 4]


def test_tour_length_accepts_numpy_integers_and_rejects_floats():
    import numpy as np

    problem = DistanceTable(WORKED_ROWS)
    assert problem.tour_length([np.int64(s) for s in (2, 3, 1, 4)]) == 40
    with pytest.raises(ValueError, match="stop numbers"):
        problem.tour_length([1.0, 2.0, 3.0, 4.0])
    with pytest.raises(ValueError, match="stop numbers"):
        problem.tour_length([True, 2, 3, 4])
