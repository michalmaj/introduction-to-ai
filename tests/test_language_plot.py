import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402

from introai.language.plot import (  # noqa: E402
    SERIES_COLOURS,
    VERDICT_COLOURS,
    plot_distributions,
    plot_perplexity,
    plot_shares,
    plot_verdicts,
)


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def test_palette():
    assert SERIES_COLOURS == ["#2a78d6", "#eb6834", "#1baf7a"]
    assert list(VERDICT_COLOURS) == ["consistent", "contradicted", "unverifiable"]


def test_plot_distributions_groups_bars_by_word():
    dists = {
        "T = 0.5": {"a": 0.7, "b": 0.2, "c": 0.1, "d": 0.0},
        "T = 2": {"a": 0.4, "b": 0.3, "c": 0.2, "d": 0.1},
    }
    ax = plot_distributions(dists, top=3, title="after x")
    assert len(ax.patches) == 6
    assert [t.get_text() for t in ax.get_xticklabels()] == ["a", "b", "c"]
    only = plot_distributions({"x": {"a": 0.0, "b": 1.0}}, top=3)
    assert [t.get_text() for t in only.get_xticklabels()] == ["b"]
    assert [t.get_text() for t in ax.get_legend().get_texts()] == ["T = 0.5", "T = 2"]
    assert ax.get_ylabel() and ax.get_title(loc="left") == "after x"


def test_plot_perplexity_draws_train_and_test_per_language():
    curves = {
        "Polish": {"n": [1, 2, 3], "train": [600, 30, 12], "test": [800, 370, 950]},
        "English": {"n": [1, 2, 3], "train": [300, 30, 9], "test": [330, 140, 290]},
    }
    ax = plot_perplexity(curves)
    assert len(ax.get_lines()) == 4
    assert ax.get_yscale() == "log"
    styles = sorted(line.get_linestyle() for line in ax.get_lines())
    assert styles == ["-", "-", "--", "--"]
    labels = [t.get_text() for t in ax.texts]
    assert any("Polish" in t for t in labels) and any("English" in t for t in labels)
    assert ax.get_xlabel() and ax.get_ylabel()


def test_plot_shares_with_the_data_reference():
    ax = plot_shares([0, 0.5, 1, 2], [0.0, 0.05, 0.19, 0.3], 0.183)
    assert len(ax.get_lines()) == 2
    assert any("data" in t.get_text() for t in ax.texts)
    assert ax.get_ylim()[0] == 0


def test_plot_verdicts_stacks_shares():
    rows = {
        "seen, n = 7": {"consistent": 134, "contradicted": 166, "unverifiable": 0},
        "r-9999": {"consistent": 0, "contradicted": 0, "unverifiable": 300},
    }
    ax = plot_verdicts(rows)
    widths = [p.get_width() for p in ax.patches]
    assert sum(widths) == pytest.approx(2.0)
    assert [t.get_text() for t in ax.get_yticklabels()] == ["seen, n = 7", "r-9999"]
    assert any(t.get_text() == "100%" for t in ax.texts)
    assert ax.get_xlim() == (0, 1)
