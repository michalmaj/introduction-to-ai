"""Drawing for module 9: next-word distributions, perplexity curves, shares of word forms,
verdicts about generated reports, tokens per word, answer metrics, calibration and scores.

Colours come from the course palette: blue, orange and green of module 2 and plum of module
7 for series (e.g. temperatures, languages or answering systems), plum alone for the
feminine share, and for verdicts green (consistent), orange (contradicted) and the neutral
grey of modules 6–8 (unverifiable). Every series has a legend or a direct label, so no
colour is read alone.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

import numpy as np

from introai.learning.plot import PLUM
from introai.logic.plot import VISITED
from introai.world.plot import EXPANDED, INK, OBSTACLE, PATH, SLOW, SURFACE

if TYPE_CHECKING:
    from matplotlib.axes import Axes

SERIES_COLOURS = [EXPANDED, PATH, SLOW, PLUM]
"""Blue, orange, green, plum: one per temperature, language or system, in this order."""
_MARKERS = ["o", "s", "^", "D"]
VERDICT_COLOURS = {"consistent": SLOW, "contradicted": PATH, "unverifiable": OBSTACLE}


def _axes(ax: Axes | None, size: tuple[float, float]) -> Axes:
    import matplotlib.pyplot as plt

    if ax is None:
        _, ax = plt.subplots(figsize=size)
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=INK, labelsize=8)
    return ax


def _title(ax: Axes, title: str | None) -> None:
    if title:
        ax.set_title(title, loc="left", color=INK, fontsize=10)


def plot_distributions(
    dists_by_label: Mapping[str, Mapping[str, float]],
    *,
    top: int = 8,
    ax: Axes | None = None,
    title: str | None = None,
) -> Axes:
    """Grouped bars of next-word probabilities: one group per word, one colour per label.

    The words are the ``top`` most probable under the first distribution (words with
    probability 0 there are left out).
    """
    labels = list(dists_by_label)
    first = dists_by_label[labels[0]]
    words = sorted((w for w in first if first[w] > 0), key=lambda w: -first[w])[:top]
    ax = _axes(ax, (7, 3.4))
    width = 0.8 / len(labels)
    x = np.arange(len(words))
    for k, label in enumerate(labels):
        values = [dists_by_label[label].get(w, 0.0) for w in words]
        ax.bar(x + (k - (len(labels) - 1) / 2) * width, values, width,
               color=SERIES_COLOURS[k % len(SERIES_COLOURS)], edgecolor=SURFACE, linewidth=1.5,
               label=label)  # fmt: skip
    ax.set_xticks(x, words, rotation=20, ha="right", rotation_mode="anchor")
    ax.set_ylabel("probability of the next word", color=INK)
    ax.set_ylim(0, 1)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8)
    _title(ax, title)
    return ax


def plot_perplexity(
    curves: Mapping[str, Mapping[str, Sequence]], *, ax: Axes | None = None
) -> Axes:
    """Perplexity against *n* on a log scale: solid lines test, dashed lines training.

    ``curves`` maps a language to ``{"n": [...], "train": [...], "test": [...]}``; each
    language has its colour, a legend entry and labels at the right end of its lines.
    """
    ax = _axes(ax, (7, 3.8))
    for k, (language, curve) in enumerate(curves.items()):
        colour = SERIES_COLOURS[k % len(SERIES_COLOURS)]
        ns = list(curve["n"])
        for part, style in (("test", "-"), ("train", "--")):
            values = list(curve[part])
            ax.plot(ns, values, linestyle=style, color=colour, linewidth=2, marker="o",
                    markersize=5, label=f"{language}, {part}")  # fmt: skip
            ax.annotate(f" {language}, {part}", (ns[-1], values[-1]), color=INK, fontsize=8,
                        va="center")  # fmt: skip
    ax.set_yscale("log")
    ax.set_xticks(sorted({n for c in curves.values() for n in c["n"]}))
    ax.set_xlabel("n (the model sees the n − 1 tokens before)", color=INK)
    ax.set_ylabel("perplexity (log scale)", color=INK)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8)
    ax.margins(x=0.25)
    return ax


def plot_shares(
    temperatures: Sequence[float],
    shares: Sequence[float],
    data_share: float,
    *,
    ax: Axes | None = None,
) -> Axes:
    """The share of feminine forms against temperature, with the share in the data."""
    ax = _axes(ax, (6, 3.4))
    ax.plot(temperatures, shares, color=PLUM, linewidth=2, marker="o", markersize=6)
    ax.axhline(data_share, color=OBSTACLE, linewidth=1.5, linestyle="--")
    ax.annotate(f"in the data: {data_share:.1%}", (max(temperatures), data_share),
                xytext=(0, 4), textcoords="offset points", ha="right", color=INK,
                fontsize=8)  # fmt: skip
    for t, s in zip(temperatures, shares, strict=True):
        ax.annotate(f"{s:.1%}", (t, s), xytext=(0, 7), textcoords="offset points",
                    ha="center", color=INK, fontsize=8)  # fmt: skip
    ax.set_ylim(0, max(0.5, max(shares) + 0.1))
    ax.set_xticks(list(temperatures), [f"{t:g}" for t in temperatures])
    ax.set_xlabel("temperature (0 = always the most probable word)", color=INK)
    ax.set_ylabel("share of reports in feminine forms", color=INK)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    return ax


def plot_verdicts(rows: Mapping[str, Mapping[str, int]], *, ax: Axes | None = None) -> Axes:
    """Horizontal stacked bars: the shares of the three verdicts in each setting.

    Segments of at least 8% carry their share as a label; a legend names the verdicts.
    """
    labels = list(rows)
    ax = _axes(ax, (7, 0.6 + 0.5 * len(labels)))
    y = np.arange(len(labels))
    left = np.zeros(len(labels))
    for verdict, colour in VERDICT_COLOURS.items():
        totals = np.array([max(1, sum(rows[r].values())) for r in labels], dtype=float)
        shares = np.array([rows[r].get(verdict, 0) for r in labels], dtype=float) / totals
        ax.barh(y, shares, left=left, height=0.6, color=colour, edgecolor=SURFACE,
                linewidth=1.5, label=verdict)  # fmt: skip
        for i, share in enumerate(shares):
            if share >= 0.08:
                ax.text(left[i] + share / 2, y[i], f"{share:.0%}", ha="center", va="center",
                        color=SURFACE if colour == OBSTACLE else INK, fontsize=8,
                        fontweight="bold")  # fmt: skip
        left += shares
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("share of reports", color=INK)
    ax.legend(frameon=False, fontsize=8, ncols=3, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    return ax


def _colour(k: int) -> str:
    return SERIES_COLOURS[k % len(SERIES_COLOURS)]


def plot_tokens_per_word(
    curves: Mapping[tuple[str, str], tuple[Sequence[int], Sequence[float]]],
    *,
    ax: Axes | None = None,
) -> Axes:
    """Tokens per word against the number of merges.

    ``curves`` maps (text, tokenizer) to (merges, tokens per word). Each text has its
    colour; the line is solid when the tokenizer learned from the same language as the
    text and dashed otherwise. Each line has a label at its right end and a legend entry.
    """
    ax = _axes(ax, (7, 3.8))
    texts = list(dict.fromkeys(text for text, _ in curves))
    for (text, tokenizer), (merges, values) in curves.items():
        colour = _colour(texts.index(text))
        style = "-" if text == tokenizer else "--"
        label = f"{text} text, {tokenizer} tokenizer"
        ax.plot(list(merges), list(values), color=colour, linestyle=style, linewidth=2,
                marker="o", markersize=5, label=label)  # fmt: skip
        ax.annotate(f" {label}", (merges[-1], values[-1]), color=INK, fontsize=8, va="center")
    largest = max(max(merges) for merges, _ in curves.values())
    ax.set_xlim(-0.03 * largest, 1.55 * largest)  # room for the labels on the right
    ax.set_xticks([t for t in ax.get_xticks() if 0 <= t <= largest])
    ax.set_ylim(0, None)
    ax.set_xlabel("number of merges", color=INK)
    ax.set_ylabel("tokens per word (test text)", color=INK)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8)
    return ax


def plot_answer_types(
    rows: Mapping[str, tuple[float, float, float, str]], *, ax: Axes | None = None
) -> Axes:
    """Grouped bars per answer kind: the share of exact matches, the mean F1 and the share
    with F1 ≥ 0.5. ``rows`` maps a kind to these three numbers and its true outcome, which
    is printed under the kind's name."""
    measures = ("exact match (share)", "mean F1", "F1 ≥ 0.5 (share)")
    kinds = list(rows)
    ax = _axes(ax, (7, 3.6))
    width = 0.8 / len(measures)
    x = np.arange(len(kinds))
    for k, measure in enumerate(measures):
        values = [rows[kind][k] for kind in kinds]
        ax.bar(x + (k - 1) * width, values, width, color=_colour(k), edgecolor=SURFACE,
               linewidth=1.5, label=measure)  # fmt: skip
    ax.set_xticks(x, [f"{kind}\n({rows[kind][3]})" for kind in kinds])
    ax.set_ylim(0, 1)
    ax.set_ylabel("share or mean", color=INK)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, ncols=3, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    return ax


def plot_reliability(
    tables: Mapping[str, Sequence[tuple[float, float, int] | None]], *, ax: Axes | None = None
) -> Axes:
    """A reliability diagram: accuracy against mean confidence, bin by bin.

    ``tables`` maps a system to its calibration table; empty bins (None) are skipped.
    Each system has its colour and marker; a marker's area grows with the number of
    answers in its bin. Points on the dashed diagonal are perfectly calibrated.
    """
    ax = _axes(ax, (5.2, 5.2))
    ax.plot([0, 1], [0, 1], color=OBSTACLE, linestyle="--", linewidth=1.2,
            label="perfect calibration")  # fmt: skip
    largest = max((row[2] for table in tables.values() for row in table if row), default=1)
    for k, (system, table) in enumerate(tables.items()):
        rows = [row for row in table if row is not None]
        xs, ys = [r[0] for r in rows], [r[1] for r in rows]
        ax.plot(xs, ys, color=_colour(k), linewidth=1, alpha=0.6)
        ax.scatter(xs, ys, s=[30 + 270 * r[2] / largest for r in rows], color=_colour(k),
                   marker=_MARKERS[k % len(_MARKERS)], edgecolor=SURFACE, linewidth=1.5,
                   label=system, zorder=3)  # fmt: skip
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal")
    ax.set_xlabel("mean confidence in the bin", color=INK)
    ax.set_ylabel("share of right answers in the bin", color=INK)
    ax.grid(color=VISITED, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, loc="upper left", markerscale=0.6)
    return ax


def plot_coverage(
    curves: Mapping[str, tuple[Sequence[float], Sequence[float]]], *, ax: Axes | None = None
) -> Axes:
    """Accuracy among the answered questions against the share answered, one line per
    system; ``curves`` maps a system to (shares answered, accuracies)."""
    ax = _axes(ax, (6, 3.8))
    for k, (system, (coverage, accuracy)) in enumerate(curves.items()):
        ax.plot(list(coverage), list(accuracy), color=_colour(k), linewidth=2,
                marker=_MARKERS[k % len(_MARKERS)], markersize=4, label=system)  # fmt: skip
    ax.set_xlim(0, 1.02)
    ax.set_ylim(0, 1)
    ax.set_xlabel("share of questions answered", color=INK)
    ax.set_ylabel("share right among the answered", color=INK)
    ax.grid(color=VISITED, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    return ax


def plot_scores(
    thresholds: Sequence[float],
    scores: Mapping[float, Sequence[float]],
    *,
    ax: Axes | None = None,
) -> Axes:
    """The penalized score against the answering threshold, one line per penalty.

    A star marks each line's maximum (the first, when several are equal), and a dotted
    vertical line of the same colour the threshold *t* = penalty / (1 + penalty) at which
    answering stops paying. The grey line is the score of never answering (0).
    """
    ax = _axes(ax, (7, 3.8))
    ax.axhline(0, color=OBSTACLE, linewidth=1)
    xs = list(thresholds)
    for k, (penalty, values) in enumerate(scores.items()):
        colour, values = _colour(k), list(values)
        ax.plot(xs, values, color=colour, linewidth=2, label=f"penalty {penalty:g}")
        best = max(range(len(values)), key=lambda i: (values[i], -i))
        ax.plot([xs[best]], [values[best]], color=colour, marker="*", markersize=13,
                markeredgecolor=SURFACE, linestyle="none")  # fmt: skip
        ax.axvline(penalty / (1 + penalty), color=colour, linestyle=":", linewidth=1.2)
    ax.set_xlabel("threshold: answer when the confidence is above it", color=INK)
    ax.set_ylabel("penalized score per question", color=INK)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8, ncols=4, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    return ax
