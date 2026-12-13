"""Drawing for module 9: next-word distributions, perplexity curves, shares of word forms
and verdicts about generated reports.

Colours come from the course palette: blue, orange and green of module 2 for series (e.g.
temperatures or languages), plum of module 7 for the feminine share, and for verdicts green
(consistent), orange (contradicted) and the neutral grey of modules 6–8 (unverifiable).
Every series has a legend or a direct label, so no colour is read alone.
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

SERIES_COLOURS = [EXPANDED, PATH, SLOW]
"""Blue, orange, green: one per temperature or language, in this order."""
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
