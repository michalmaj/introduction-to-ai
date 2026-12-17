from introai.optimize import PickingProblem, picking_warehouse
from introai.optimize.plot import plot_tour


def test_plot_tour_draws_the_route_and_numbers_the_stops():
    problem = PickingProblem(picking_warehouse(), [(10, 10), (8, 1), (7, 4), (15, 7)])
    ax = plot_tour(problem, [2, 3, 1, 4], title="tour")
    assert ax.get_title() == "tour"
    labels = sorted(t.get_text() for t in ax.texts)
    assert labels == ["1", "2", "3", "4", "D"]
    assert ax.get_xlim() == (-0.5, 41.5) and ax.get_ylim() == (17.5, -0.5)  # 18 × 42 cells


def test_plot_stations_draws_the_hall_and_the_stations():
    from introai.optimize.continuous import WORK_STATIONS, stations_problem
    from introai.optimize.plot import plot_stations

    ax = plot_stations(stations_problem(), [4, 3, 4, 9, 13, 7], title="three stations")
    assert ax.get_title() == "three stations"
    assert len(ax.collections[0].get_offsets()) == len(WORK_STATIONS)
    assert len(ax.collections[1].get_offsets()) == 3


def test_plot_swarm_draws_a_contour_and_the_particles():
    from introai.optimize.continuous import rastrigin_problem
    from introai.optimize.plot import plot_swarm

    ax = plot_swarm(rastrigin_problem(2), [[0.5, 1.0], [-2.0, 3.0], [4.0, -4.0]])
    assert len(ax.collections[-1].get_offsets()) == 3
