"""Drawing for module 7: robots by label, decision regions, accuracy curves, the
perceptron's boundary, training losses, picks and stations on the map, and the elbow.

Labels have a colour and a marker each, so a plot can be read without telling colours
apart. The colours are the categorical palette of module 6 (``LINE_COLOURS``), with
yellow replaced by plum: in a scatter plot every pair of labels can meet, and yellow
next to orange is too hard to tell apart.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import TYPE_CHECKING

from introai.learning.robots import LABELS
from introai.logic.plot import VISITED
from introai.probability.plot import LINE_COLOURS, MARKERS, _mix
from introai.world.plot import INK, OBSTACLE, SURFACE

if TYPE_CHECKING:
    from matplotlib.axes import Axes

PLUM = "#b04fb0"
LABEL_COLORS = dict(zip(LABELS, [*LINE_COLOURS[:4], PLUM], strict=True))
"""wait is neutral grey; the four repairs are blue, orange, green and plum."""
LABEL_MARKERS = dict(zip(LABELS, MARKERS, strict=True))

_OTHER = ["#2a78d6", "#eb6834"]  # classes 0 and 1 of the perceptron: blue, orange


def _axes(ax: Axes | None, size: tuple[float, float]) -> Axes:
    import matplotlib.pyplot as plt

    if ax is None:
        _, ax = plt.subplots(figsize=size)
    ax.tick_params(colors=OBSTACLE)
    for spine in ax.spines.values():
        spine.set_color(VISITED)
    return ax


def _colour(label: str, k: int) -> str:
    return LABEL_COLORS.get(label, LINE_COLOURS[k % len(LINE_COLOURS)])


def _marker(label: str, k: int) -> str:
    return LABEL_MARKERS.get(label, MARKERS[k % len(MARKERS)])


def _names(ax: Axes, names: Sequence[str] | None) -> None:
    if names is not None:
        ax.set_xlabel(names[0], color=INK)
        ax.set_ylabel(names[1], color=INK)


def _ordered(labels: set[str]) -> list[str]:
    return [lab for lab in LABELS if lab in labels] + sorted(labels - set(LABELS))


def plot_robots(
    examples: Sequence,
    i: int,
    j: int,
    *,
    ax: Axes | None = None,
    title: str | None = None,
    names: Sequence[str] | None = None,
) -> Axes:
    """Robots as points: feature ``i`` across, feature ``j`` up; colour and marker by label."""
    ax = _axes(ax, (6, 4.5))
    present = _ordered({label for _, label in examples})
    for k, label in enumerate(present):
        xs = [f[i] for f, lab in examples if lab == label]
        ys = [f[j] for f, lab in examples if lab == label]
        small = label == "wait"
        ax.scatter(xs, ys, s=12 if small else 22, color=_colour(label, k),
                   marker=_marker(label, k), alpha=0.45 if small else 0.9,
                   edgecolors=SURFACE, linewidths=0.4, label=label)  # fmt: skip
    _names(ax, names)
    if title is not None:
        ax.set_title(title, loc="left", color=INK)
    ax.legend(frameon=False, fontsize=8, markerscale=1.4)
    return ax


def plot_decision_regions(
    classify: Callable[[tuple], str],
    examples: Sequence,
    i: int,
    j: int,
    *,
    ax: Axes | None = None,
    grid: int = 40,
    title: str | None = None,
    names: Sequence[str] | None = None,
) -> Axes:
    """Colour a grid by ``classify``'s label, with the robots on top.

    Features ``i`` and ``j`` run over the range of the examples; any other feature is held
    at the examples' mean.
    """
    from matplotlib.colors import ListedColormap

    ax = _axes(ax, (6, 4.5))
    width = len(examples[0][0])
    means = [sum(f[m] for f, _ in examples) / len(examples) for m in range(width)]
    lo_x, hi_x = min(f[i] for f, _ in examples), max(f[i] for f, _ in examples)
    lo_y, hi_y = min(f[j] for f, _ in examples), max(f[j] for f, _ in examples)
    xs = [lo_x + (hi_x - lo_x) * (c + 0.5) / grid for c in range(grid)]
    ys = [lo_y + (hi_y - lo_y) * (r + 0.5) / grid for r in range(grid)]
    labels = _ordered({label for _, label in examples})
    cells = []
    for y in ys:
        row = []
        for x in xs:
            point = list(means)
            point[i], point[j] = x, y
            label = classify(tuple(point))
            if label not in labels:
                labels.append(label)
            row.append(label)
        cells.append(row)
    index = {label: k for k, label in enumerate(labels)}
    colours = [_mix(_colour(label, k), 0.25) for k, label in enumerate(labels)]
    ax.imshow([[index[label] for label in row] for row in cells], origin="lower",
              extent=(lo_x, hi_x, lo_y, hi_y), aspect="auto", interpolation="nearest",
              cmap=ListedColormap(colours), vmin=-0.5, vmax=len(labels) - 0.5)  # fmt: skip
    plot_robots(examples, i, j, ax=ax, title=title, names=names)
    return ax


def plot_accuracy_curves(
    xs: Sequence[float],
    curves: Mapping[str, Sequence[float]],
    *,
    ax: Axes | None = None,
    xlabel: str | None = None,
    baseline: float | None = None,
    baseline_label: str = "always wait",
    log_x: bool = False,
) -> Axes:
    """Accuracy curves against ``xs`` (at most five), with an optional baseline."""
    ax = _axes(ax, (7, 3.8))
    for k, (name, values) in enumerate(curves.items()):
        ax.plot(xs, values, color=LINE_COLOURS[(k + 1) % len(LINE_COLOURS)],
                marker=MARKERS[(k + 1) % len(MARKERS)], markersize=5, linewidth=2,
                label=name)  # fmt: skip
    if baseline is not None:
        ax.axhline(baseline, color=OBSTACLE, linestyle="--", linewidth=1.2, label=baseline_label)
    if log_x:
        ax.set_xscale("log")
        ax.set_xticks(list(xs), [f"{x:g}" for x in xs])
        ax.minorticks_off()
    if xlabel is not None:
        ax.set_xlabel(xlabel, color=INK)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8)
    return ax


def plot_perceptron(
    examples: Sequence,
    weights: Sequence[float],
    bias: float,
    *,
    ax: Axes | None = None,
    title: str | None = None,
    names: Sequence[str] | None = None,
) -> Axes:
    """Two-feature examples with targets 0 and 1, and the line w₁x + w₂y + b = 0."""
    ax = _axes(ax, (5, 4))
    for target, marker in ((0, "o"), (1, "^")):
        xs = [x[0] for x, y in examples if y == target]
        ys = [x[1] for x, y in examples if y == target]
        ax.scatter(xs, ys, s=30, color=_OTHER[target], marker=marker,
                   edgecolors=SURFACE, linewidths=0.4, label=str(target))  # fmt: skip
    w1, w2 = weights
    ax.margins(0.2)  # room around the points, so the boundary is visible near them
    lo_x, hi_x = ax.get_xlim()
    lo_y, hi_y = ax.get_ylim()
    if w2 != 0:
        ax.plot([lo_x, hi_x], [-(w1 * lo_x + bias) / w2, -(w1 * hi_x + bias) / w2], color=INK,
                linewidth=1.5)  # fmt: skip
    elif w1 != 0:
        ax.plot([-bias / w1] * 2, [lo_y, hi_y], color=INK, linewidth=1.5)
    ax.set_xlim(lo_x, hi_x)
    ax.set_ylim(lo_y, hi_y)
    _names(ax, names)
    if title is not None:
        ax.set_title(title, loc="left", color=INK)
    ax.legend(frameon=False, fontsize=8)
    return ax


def plot_losses(runs: Mapping[str, Sequence[float]], *, ax: Axes | None = None) -> Axes:
    """The training loss of each run against the epoch."""
    ax = _axes(ax, (7, 3.8))
    for k, (name, losses) in enumerate(runs.items()):
        ax.plot(range(1, len(losses) + 1), losses, color=LINE_COLOURS[(k + 1) % 5],
                linewidth=2, label=name)  # fmt: skip
    ax.set_xlabel("epoch", color=INK)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8)
    return ax


CLUSTER_COLORS = [LINE_COLOURS[1], LINE_COLOURS[2], LINE_COLOURS[3], PLUM, OBSTACLE]
"""Clusters 1–5: blue, orange, green, plum and grey, each with its own marker."""
_CLUSTER_MARKERS = ["o", "s", "^", "D", "v"]
_SHELF = "#c9c8c1"


def plot_picks(
    warehouse,
    points: Sequence,
    labels: Sequence[int] | None = None,
    stations: Sequence | None = None,
    *,
    ax: Axes | None = None,
    title: str | None = None,
) -> Axes:
    """The map with its shelves, the picks (a bigger dot for more picks on a cell,
    coloured by cluster), and the stations numbered from 1. At most five clusters."""
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap

    if labels is not None and len(labels) > 0 and max(labels) >= len(CLUSTER_COLORS):
        raise ValueError(f"plot_picks draws at most {len(CLUSTER_COLORS)} clusters")
    if ax is None:
        _, ax = plt.subplots(figsize=(0.3 * warehouse.cols + 1, 0.3 * warehouse.rows + 0.6))
    grid = [[1 if (r, c) in warehouse.walls else 0 for c in range(warehouse.cols)]
            for r in range(warehouse.rows)]  # fmt: skip
    ax.imshow(grid, cmap=ListedColormap([SURFACE, _SHELF]), vmin=0, vmax=1,
              extent=(-0.5, warehouse.cols - 0.5, warehouse.rows - 0.5, -0.5))  # fmt: skip
    groups = labels if labels is not None else [0] * len(points)
    counts: dict[tuple, int] = {}
    for p, g in zip(points, groups):
        key = (p[0], p[1], g)
        counts[key] = counts.get(key, 0) + 1
    for g in sorted(set(groups)):
        cells = [(r, c, n) for (r, c, h), n in counts.items() if h == g]
        ax.scatter([c for _, c, _ in cells], [r for r, _, _ in cells],
                   s=[8 + 6 * n for _, _, n in cells], color=CLUSTER_COLORS[g % 5],
                   marker=_CLUSTER_MARKERS[g % 5], alpha=0.75, edgecolors=SURFACE,
                   linewidths=0.4)  # fmt: skip
    for k, station in enumerate(stations or [], 1):
        ax.scatter([station[1]], [station[0]], s=260, marker="*", color=INK,
                   edgecolors=SURFACE, linewidths=1.0, zorder=3)  # fmt: skip
        ax.text(station[1] + 0.6, station[0] - 0.6, str(k), color=INK, fontsize=10,
                fontweight="bold", zorder=4)  # fmt: skip
    ax.set_xlim(-0.5, warehouse.cols - 0.5)
    ax.set_ylim(warehouse.rows - 0.5, -0.5)
    ax.set_xticks([])
    ax.set_yticks([])
    if title is not None:
        ax.set_title(title, loc="left", color=INK)
    return ax


def plot_elbow(ks: Sequence[int], values: Sequence[float], *, ax: Axes | None = None) -> Axes:
    """The best SSE against k."""
    ax = _axes(ax, (6, 3.6))
    ax.plot(ks, values, color=LINE_COLOURS[1], marker=MARKERS[1], markersize=5, linewidth=2)
    ax.set_xticks(list(ks))
    ax.set_xlabel("k", color=INK)
    ax.set_ylabel("SSE", color=INK)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    return ax


def plot_routes(examples: Sequence, *, ax: Axes | None = None) -> Axes:
    """The energy of each route against its length; the darker the point, the heavier
    the load."""
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    ax = _axes(ax, (7, 4))
    lengths = [f[0] for f, _ in examples]
    loads = [f[1] for f, _ in examples]
    energies = [e for _, e in examples]
    blues = plt.get_cmap("Blues")
    shades = LinearSegmentedColormap.from_list(
        "load", [blues(0.25 + 0.75 * i / 10) for i in range(11)]
    )
    points = ax.scatter(lengths, energies, c=loads, cmap=shades, vmin=0, vmax=30, s=18,
                        edgecolors=SURFACE, linewidths=0.4)  # fmt: skip
    bar = plt.colorbar(points, ax=ax)
    bar.set_label("load [kg]", color=INK)
    bar.ax.tick_params(colors=OBSTACLE)
    ax.set_xlabel("length [m]", color=INK)
    ax.set_ylabel("energy [Wh]", color=INK)
    ax.grid(color=VISITED, linewidth=0.8)
    return ax


def plot_mse_curves(
    runs: Mapping[str, Sequence[float]], *, ax: Axes | None = None, log: bool = True
) -> Axes:
    """The MSE of each run against the epoch, from epoch 0; a run that diverges is drawn
    until its last value below 10¹²."""
    import math

    ax = _axes(ax, (7, 3.8))
    for k, (name, history) in enumerate(runs.items()):
        finite = []
        for value in history:
            if not math.isfinite(value) or value > 1e12:
                break
            finite.append(value)
        ax.plot(range(len(finite)), finite, color=LINE_COLOURS[(k + 1) % 5], linewidth=2,
                label=name)  # fmt: skip
    if log:
        ax.set_yscale("log")
    ax.set_xlabel("epoch", color=INK)
    ax.set_ylabel("MSE", color=INK)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8)
    return ax


def plot_residuals(
    predictions: Sequence[float],
    targets: Sequence[float],
    against: Sequence[float],
    *,
    xlabel: str,
    ax: Axes | None = None,
) -> Axes:
    """The residuals (target − prediction) against another quantity, with the zero line."""
    ax = _axes(ax, (6.5, 3.6))
    residuals = [t - p for p, t in zip(predictions, targets, strict=True)]
    ax.scatter(against, residuals, color=LINE_COLOURS[1], s=14, edgecolors=SURFACE,
               linewidths=0.4)  # fmt: skip
    ax.axhline(0, color=OBSTACLE, linewidth=1)
    ax.set_xlabel(xlabel, color=INK)
    ax.set_ylabel("residual [Wh]", color=INK)
    ax.grid(color=VISITED, linewidth=0.8)
    return ax


def plot_generations(runs: Mapping[str, Sequence[float]], *, ax: Axes | None = None) -> Axes:
    """The smallest loss of each population against the generation."""
    ax = _axes(ax, (7, 3.8))
    for k, (name, history) in enumerate(runs.items()):
        ax.plot(range(len(history)), history, color=LINE_COLOURS[(k + 1) % 5], linewidth=2,
                label=name)  # fmt: skip
    ax.set_xlabel("generation", color=INK)
    ax.set_ylabel("smallest loss", color=INK)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8)
    return ax
