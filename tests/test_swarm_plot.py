import random

from introai.swarm import Hall, random_fleet
from introai.swarm.plot import plot_fleet, plot_polarization


def test_plot_fleet_draws_every_robot_as_an_arrow():
    hall = Hall()
    fleet = random_fleet(12, hall, random.Random(0))
    ax = plot_fleet(hall, fleet, title="step 0")
    assert ax.get_title() == "step 0"
    quiver = ax.collections[-1]
    assert len(quiver.get_offsets()) == 12
    assert ax.get_xlim()[1] >= hall.width


def test_plot_polarization_draws_one_line_per_history():
    ax = plot_polarization([[0.1, 0.5, 0.9], [0.1, 0.1, 0.2]], ["alignment 0.1", "alignment 0"])
    assert len(ax.lines) == 2
    assert ax.get_ylim()[1] >= 1.0
    assert [t.get_text() for t in ax.get_legend().get_texts()] == ["alignment 0.1", "alignment 0"]
