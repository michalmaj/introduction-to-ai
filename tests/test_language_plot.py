import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402

from introai.language.plot import (  # noqa: E402
    SERIES_COLOURS,
    VERDICT_COLOURS,
    plot_answer_types,
    plot_coverage,
    plot_distributions,
    plot_perplexity,
    plot_reliability,
    plot_scores,
    plot_shares,
    plot_tokens_per_word,
    plot_verdicts,
)


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def test_palette():
    assert SERIES_COLOURS == ["#2a78d6", "#eb6834", "#1baf7a", "#b04fb0"]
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


def test_plot_tokens_per_word_colours_by_text_and_styles_by_tokenizer():
    merges = [0, 250, 1000]
    curves = {
        ("Polish", "Polish"): (merges, [6.4, 2.9, 1.9]),
        ("Polish", "English"): (merges, [6.4, 4.6, 4.2]),
        ("English", "English"): (merges, [5.4, 2.2, 1.5]),
        ("English", "Polish"): (merges, [5.4, 3.6, 2.9]),
    }
    ax = plot_tokens_per_word(curves)
    lines = ax.get_lines()
    assert len(lines) == 4
    assert [line.get_linestyle() for line in lines] == ["-", "--", "-", "--"]
    assert lines[0].get_color() == lines[1].get_color() != lines[2].get_color()
    legend = [t.get_text() for t in ax.get_legend().get_texts()]
    assert legend[1] == "Polish text, English tokenizer"
    assert len(ax.texts) == 4 and ax.get_xlabel() and ax.get_ylabel()
    assert ax.get_ylim()[0] == 0


def test_plot_answer_types_groups_three_measures_per_kind():
    rows = {
        "exact": (1.0, 1.0, 1.0, "correct"),
        "sentence": (0.0, 0.35, 0.3, "correct"),
        "negation": (0.0, 0.32, 0.25, "wrong"),
    }
    ax = plot_answer_types(rows)
    assert len(ax.patches) == 9
    ticks = [t.get_text() for t in ax.get_xticklabels()]
    assert ticks[0] == "exact\n(correct)" and ticks[2] == "negation\n(wrong)"
    assert len(ax.get_legend().get_texts()) == 3
    assert ax.get_ylim() == (0, 1) and ax.get_ylabel()


def test_plot_reliability_skips_empty_bins():
    tables = {
        "network": [None, (0.42, 0.29, 28), (0.68, 0.62, 178), (0.92, 0.91, 98)],
        "n = 7": [(0.2, 0.5, 2), None, (0.6, 0.56, 124), (0.88, 0.76, 167)],
    }
    ax = plot_reliability(tables)
    points = [len(c.get_offsets()) for c in ax.collections]
    assert points == [3, 3]
    sizes = ax.collections[0].get_sizes()
    assert sizes[1] > sizes[2] > sizes[0]  # area grows with the count
    diagonal = ax.get_lines()[0]
    assert diagonal.get_linestyle() == "--" and list(diagonal.get_xdata()) == [0, 1]
    assert [t.get_text() for t in ax.get_legend().get_texts()][-2:] == ["network", "n = 7"]
    assert ax.get_xlim() == (0, 1) and ax.get_ylim() == (0, 1)
    assert ax.get_xlabel() and ax.get_ylabel()


def test_plot_coverage_draws_one_line_per_system():
    curves = {"network": ([1.0, 0.6, 0.3], [0.68, 0.8, 0.9]), "n = 7": ([1.0, 0.5], [0.67, 0.8])}
    ax = plot_coverage(curves)
    assert len(ax.get_lines()) == 2
    assert [t.get_text() for t in ax.get_legend().get_texts()] == ["network", "n = 7"]
    assert ax.get_xlim()[1] >= 1 and ax.get_xlabel() and ax.get_ylabel()


def test_plot_scores_marks_each_maximum_and_threshold():
    thresholds = [0.0, 0.25, 0.5, 0.75, 1.0]
    scores = {0: [0.6, 0.6, 0.5, 0.3, 0.0], 3: [-0.4, -0.2, 0.1, 0.05, 0.0]}
    ax = plot_scores(thresholds, scores)
    labels = [t.get_text() for t in ax.get_legend().get_texts()]
    assert labels == ["penalty 0", "penalty 3"]
    maxima = [line for line in ax.get_lines() if line.get_marker() == "*"]
    assert [(list(m.get_xdata()), list(m.get_ydata())) for m in maxima] == [
        ([0.0], [0.6]), ([0.5], [0.1]),
    ]  # fmt: skip
    verticals = [line for line in ax.get_lines() if line.get_linestyle() == ":"]
    assert sorted(line.get_xdata()[0] for line in verticals) == [0.0, 0.75]
    assert ax.get_xlabel() and ax.get_ylabel()
