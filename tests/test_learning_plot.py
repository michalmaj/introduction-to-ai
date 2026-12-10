import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402

from introai.learning.plot import (  # noqa: E402
    LABEL_COLORS,
    LABEL_MARKERS,
    plot_accuracy_curves,
    plot_decision_regions,
    plot_elbow,
    plot_generations,
    plot_losses,
    plot_mse_curves,
    plot_perceptron,
    plot_picks,
    plot_residuals,
    plot_robots,
    plot_routes,
)
from introai.learning.reference import knn_classify  # noqa: E402
from introai.learning.robots import LABELS, measurements_train  # noqa: E402
from introai.learning.routes import routes_train  # noqa: E402
from introai.learning.stations import picking_map, picks  # noqa: E402
from introai.probability.plot import LINE_COLOURS  # noqa: E402


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def two_features(rows, i=3, j=2):
    return [((f[i], f[j]), label) for f, label in rows]


def test_label_palette():
    assert list(LABEL_COLORS) == LABELS and list(LABEL_MARKERS) == LABELS
    # the course palette of module 6, with yellow replaced (too close to orange)
    assert list(LABEL_COLORS.values())[:4] == LINE_COLOURS[:4]
    assert LABEL_COLORS["full_service"] == "#b04fb0"
    assert len(set(LABEL_MARKERS.values())) == len(LABELS)


def test_plot_robots_has_one_legend_entry_per_label_present():
    rows = two_features(measurements_train()[:300])
    ax = plot_robots(rows, 0, 1, title="log", names=("motor_temp", "speed"))
    present = [lab for lab in LABELS if any(label == lab for _, label in rows)]
    assert [t.get_text() for t in ax.get_legend().get_texts()] == present
    assert ax.get_title(loc="left") == "log"
    assert ax.get_xlabel() == "motor_temp" and ax.get_ylabel() == "speed"


def test_plot_decision_regions_colours_the_grid():
    rows = two_features(measurements_train()[:120])

    def classify(point):
        return knn_classify(rows, point, 5)

    ax = plot_decision_regions(classify, rows, 0, 1, grid=12, names=("motor_temp", "speed"))
    assert len(ax.images) == 1
    assert ax.images[0].get_array().shape == (12, 12)
    assert ax.get_legend() is not None


def test_plot_decision_regions_holds_other_features_at_the_mean():
    rows = measurements_train()[:50]
    seen = []

    def classify(point):
        seen.append(point)
        return "wait"

    plot_decision_regions(classify, rows, 3, 2, grid=4)
    means = [sum(f[i] for f, _ in rows) / len(rows) for i in range(4)]
    assert all(p[0] == pytest.approx(means[0]) and p[1] == pytest.approx(means[1]) for p in seen)
    assert len(seen) == 16


def test_plot_accuracy_curves_and_baseline():
    ax = plot_accuracy_curves(
        [1, 5, 15], {"training": [1.0, 0.95, 0.92], "test": [0.9, 0.92, 0.92]},
        xlabel="k", baseline=0.838,
    )  # fmt: skip
    assert ax.get_xlabel() == "k"
    texts = [t.get_text() for t in ax.get_legend().get_texts()]
    assert texts[:2] == ["training", "test"] and len(texts) == 3
    ax = plot_accuracy_curves([1, 5, 15], {"test": [0.9, 0.92, 0.92]}, log_x=True)
    assert [t.get_text() for t in ax.get_xticklabels()] == ["1", "5", "15"]


def test_titles_are_on_the_left():
    ax = plot_robots(two_features(measurements_train()[:50]), 0, 1, title="log")
    assert ax.get_title(loc="left") == "log"


def test_plot_perceptron_draws_the_boundary():
    examples = [((-2, -1), 0), ((1, -2), 1), ((0, -1), 0), ((1, 0), 1)]
    ax = plot_perceptron(examples, [2.0, 0.0], 0.0)
    assert len(ax.lines) >= 1
    low, high = ax.get_xlim()
    assert low < -2 - 0.5 and high > 1 + 0.5  # room around the points to see the boundary
    ax = plot_perceptron(examples, [0.0, 0.0], 0.0)  # no boundary: nothing to draw
    assert len(ax.lines) == 0


def test_plot_losses():
    ax = plot_losses({"stuck": [0.7, 0.69, 0.69], "solved": [0.7, 0.3, 0.05]})
    assert len(ax.lines) == 2


def test_plot_picks_with_clusters_and_stations():
    warehouse = picking_map()
    rows = picks()[:200]
    labels = [i % 3 for i in range(200)]
    ax = plot_picks(warehouse, rows, labels, [(5.0, 8.0), (11.0, 31.0), (8.0, 19.0)], title="k = 3")
    assert len(ax.images) == 1  # the shelves
    assert ax.get_title(loc="left") == "k = 3"
    texts = [t.get_text() for t in ax.texts]
    assert texts == ["1", "2", "3"]  # stations numbered from 1
    ax = plot_picks(warehouse, rows)
    assert ax.texts == [] or len(ax.texts) == 0
    with pytest.raises(ValueError):
        plot_picks(warehouse, rows, [i % 6 for i in range(200)])
    with pytest.raises(ValueError):  # k = 6 with one empty cluster: the sixth would repeat a colour
        plot_picks(warehouse, rows, [(0, 1, 2, 3, 5)[i % 5] for i in range(200)])


def test_plot_elbow():
    ax = plot_elbow([1, 2, 3], [100.0, 40.0, 30.0])
    assert len(ax.lines) == 1 and ax.get_xlabel() == "k"


def test_plot_routes():
    ax = plot_routes(routes_train())
    assert len(ax.collections) == 1
    assert "length" in ax.get_xlabel() and "energy" in ax.get_ylabel()


def test_plot_mse_curves_start_at_epoch_zero_and_stop_at_divergence():
    ax = plot_mse_curves({"0.1": [9.0, 4.0, 2.0], "1.1": [9.0, 30.0, float("inf"), float("nan")]})
    assert len(ax.lines) == 2
    assert list(ax.lines[0].get_xdata()) == [0, 1, 2]
    assert list(ax.lines[1].get_xdata()) == [0, 1]
    assert ax.get_yscale() == "log"
    plt.close("all")
    ax = plot_mse_curves({"7e-05": [9.0, 30.0, 1e15, 1e200]})
    assert list(ax.lines[0].get_xdata()) == [0, 1]  # a diverging run stops before 1e12


def test_plot_residuals():
    ax = plot_residuals(
        [1.0, 2.0, 3.0], [1.5, 1.0, 3.0], [10.0, 20.0, 30.0], xlabel="length × load"
    )
    assert len(ax.collections) == 1 and len(ax.lines) == 1  # the points and the zero line
    assert list(ax.collections[0].get_offsets()[:, 1]) == [0.5, -1.0, 0.0]


def test_plot_generations():
    ax = plot_generations({"seed 0": [3.0, 2.0, 2.0, 1.0], "seed 1": [4.0, 1.0]})
    assert len(ax.lines) == 2 and ax.get_xlabel() == "generation"
