from introai.optimize import PickingProblem, picking_warehouse
from introai.optimize.plot import plot_tour


def test_plot_tour_draws_the_route_and_numbers_the_stops():
    problem = PickingProblem(picking_warehouse(), [(10, 10), (8, 1), (7, 4), (15, 7)])
    ax = plot_tour(problem, [2, 3, 1, 4], title="tour")
    assert ax.get_title() == "tour"
    labels = sorted(t.get_text() for t in ax.texts)
    assert labels == ["1", "2", "3", "4", "D"]
    assert ax.images[0].get_array().shape == (18, 42)
