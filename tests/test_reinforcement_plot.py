import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402

from introai.reinforcement.hall import load_hall  # noqa: E402
from introai.reinforcement.planning import replanning_policy, value_iteration  # noqa: E402
from introai.reinforcement.plot import (  # noqa: E402
    ARROWS,
    PUDDLE,
    STATION_COLOURS,
    plot_choice_shares,
    plot_hall,
    plot_learning_curve,
    plot_regret,
)


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def test_palette():
    assert len(STATION_COLOURS) == 5 and len(set(STATION_COLOURS)) == 5
    assert PUDDLE.startswith("#")
    assert ARROWS == {"N": "↑", "E": "→", "S": "↓", "W": "←"}


def test_plot_regret_draws_one_line_per_strategy():
    ax = plot_regret({"greedy": [0.1, 0.3, 0.3], "UCB1": [0.1, 0.1, 0.2]}, title="regret")
    assert len(ax.get_lines()) == 2
    assert [t.get_text() for t in ax.get_legend().get_texts()] == ["greedy", "UCB1"]
    assert ax.get_title(loc="left") == "regret"


def test_plot_choice_shares():
    ax = plot_choice_shares([0, 1, 2, 2, 2, 1, 2, 2] * 20, 3, window=10)
    assert len(ax.get_lines()) == 3
    assert max(max(line.get_ydata()) for line in ax.get_lines()) <= 1.0


def test_plot_learning_curve():
    ax = plot_learning_curve({"α = 0.1": [-30.0] * 50 + [-15.0] * 50}, window=10)
    assert len(ax.get_lines()) == 1


def test_plot_hall_with_a_policy_and_values():
    hall = load_hall("strip", slip=0.1)
    values, _ = value_iteration(hall)
    ax = plot_hall(hall, policy=replanning_policy(hall), values=values, title="A*")
    texts = [t.get_text() for t in ax.texts]
    assert texts.count("→") >= 9
    assert "15.3" in texts
    assert "D" in texts and "R" not in texts  # the start shows its arrow and value
    assert [patch.get_gid() for patch in ax.patches].count("start") == 1


def test_plot_hall_bare():
    ax = plot_hall(load_hall("depot"))
    assert "R" in [t.get_text() for t in ax.texts]
