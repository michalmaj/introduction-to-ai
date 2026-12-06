import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402

from introai.logic.hall import FloodedHall  # noqa: E402
from introai.probability.hall import water_probabilities  # noqa: E402
from introai.probability.plot import plot_eu_lines, plot_water_probabilities  # noqa: E402


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def test_plot_water_probabilities_labels_the_frontier():
    hall = FloodedHall.from_text("R..\n..W\n...\n")
    visited = [(1, 1), (1, 2), (1, 3), (2, 2)]
    probs = water_probabilities(hall, visited, 0.2)
    ax = plot_water_probabilities(hall, visited, probs, title="risk")
    labels = [t.get_text() for t in ax.texts]
    assert ax.get_title() == "risk"
    assert sorted(lab for lab in labels if "." in lab) == sorted(f"{p:.2f}" for p in probs.values())
    assert labels.count("R") == 1 and labels.count("D") == 2 and "W" not in labels
    ax = plot_water_probabilities(hall, visited, probs, show_water=True)
    assert [t.get_text() for t in ax.texts].count("W") == 0  # the water cell is on the frontier
    ax = plot_water_probabilities(hall, [(1, 1)], water_probabilities(hall, [(1, 1)], 0.2),
                                  show_water=True)  # fmt: skip
    assert [t.get_text() for t in ax.texts].count("W") == 1


def test_plot_eu_lines_draws_one_line_per_action():
    xs = [20, 50, 100]
    eus = {"wait": [-5, -10, -20], "fix": [-30, -31, -32], "both": [-60, -60, -60]}
    ax = plot_eu_lines(xs, eus, xlabel="downtime")
    assert [line.get_label() for line in ax.get_lines()] == list(eus)
    assert ax.get_xlabel() == "downtime"
    assert len({line.get_color() for line in ax.get_lines()}) == 3
    with pytest.raises(ValueError, match="at most"):
        plot_eu_lines(xs, {str(k): [0, 0, 0] for k in range(7)})
