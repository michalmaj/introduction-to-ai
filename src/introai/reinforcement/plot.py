"""Drawing for module 8: regret curves, the stations a robot chooses, learning curves, and
the hall with a policy and values.

Colours come from the course palette: the categorical colours of module 6 with yellow
replaced by plum (as in module 7) for the five stations, the map colours of module 2 for
the hall, and the water blue of lesson 5.1 for puddles. Values are written as numbers in
the cells, so the map needs no second colour scale.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

import numpy as np

from introai.learning.plot import PLUM
from introai.logic.plot import VISITED
from introai.probability.plot import LINE_COLOURS
from introai.world.plot import EXPANDED, INK, OBSTACLE, SURFACE

if TYPE_CHECKING:
    from matplotlib.axes import Axes

    from introai.reinforcement.hall import Hall

STATION_COLOURS = [*LINE_COLOURS[:4], PLUM]
"""Station 0 grey, then blue, orange, green and plum."""
PUDDLE = EXPANDED
ARROWS = {"N": "↑", "E": "→", "S": "↓", "W": "←"}


def _axes(ax: Axes | None, size: tuple[float, float]) -> Axes:
    import matplotlib.pyplot as plt

    if ax is None:
        _, ax = plt.subplots(figsize=size)
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=INK, labelsize=8)
    return ax


def _moving_average(values: Sequence[float], window: int) -> np.ndarray:
    data = np.asarray(values, dtype=float)
    window = max(1, min(window, len(data)))
    sums = np.cumsum(np.insert(data, 0, 0.0))
    return (sums[window:] - sums[:-window]) / window


def plot_regret(
    curves: Mapping[str, Sequence[float]], *, ax: Axes | None = None, title: str | None = None
) -> Axes:
    """Cumulative regret against the number of charges, one line per strategy."""
    ax = _axes(ax, (7, 3.8))
    for k, (name, curve) in enumerate(curves.items()):
        ax.plot(range(1, len(curve) + 1), curve, color=LINE_COLOURS[(k + 1) % 5],
                linewidth=2, label=name)  # fmt: skip
    ax.set_xlabel("charges", color=INK)
    ax.set_ylabel("cumulative regret", color=INK)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8)
    if title:
        ax.set_title(title, loc="left", color=INK, fontsize=10)
    return ax


def plot_choice_shares(
    choices: Sequence[int], k: int, *, window: int = 50, ax: Axes | None = None
) -> Axes:
    """How often each station was chosen in a moving window of charges."""
    ax = _axes(ax, (7, 3.4))
    for station in range(k):
        hits = [1.0 if c == station else 0.0 for c in choices]
        share = _moving_average(hits, window)
        ax.plot(range(window, window + len(share)), share, color=STATION_COLOURS[station % 5],
                linewidth=2, label=f"{station}")  # fmt: skip
    ax.set_ylim(0, 1)
    ax.set_xlabel("charges", color=INK)
    ax.set_ylabel(f"share in the last {window}", color=INK)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    ax.legend(title="station", frameon=False, fontsize=8, title_fontsize=8)
    return ax


def plot_learning_curve(
    totals_by_label: Mapping[str, Sequence[float]], *, window: int = 50, ax: Axes | None = None
) -> Axes:
    """The sum of rewards per episode, smoothed over ``window`` episodes."""
    ax = _axes(ax, (7, 3.6))
    for k, (name, totals) in enumerate(totals_by_label.items()):
        smooth = _moving_average(totals, window)
        ax.plot(range(window, window + len(smooth)), smooth, color=LINE_COLOURS[(k + 1) % 5],
                linewidth=2, label=name)  # fmt: skip
    ax.set_xlabel("episode", color=INK)
    ax.set_ylabel(f"sum of rewards (mean of {window})", color=INK)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8)
    return ax


def plot_hall(
    hall: Hall,
    *,
    policy: Mapping | None = None,
    values: Mapping | None = None,
    ax: Axes | None = None,
    title: str | None = None,
) -> Axes:
    """Draw the hall: walls, puddles, slow zones, the dock, and optionally a policy and values.

    A policy is drawn as arrows; values as the expected cost (minus the value) in each cell.
    The start is marked "R" when no policy is drawn there, and framed when one is.
    """
    import matplotlib.pyplot as plt  # noqa: F401
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Rectangle

    m = hall.map
    ax = _axes(ax, (m.cols * 0.55 + 1.0, m.rows * 0.55 + 0.6))
    grid = np.zeros((m.rows, m.cols), dtype=int)
    for cell in m.walls:
        grid[cell] = 1
    for cell in m.puddles:
        grid[cell] = 2
    ax.imshow(grid, cmap=ListedColormap([SURFACE, OBSTACLE, PUDDLE]), vmin=0, vmax=2,
              interpolation="nearest")  # fmt: skip
    for row, col in sorted(m.slow):
        ax.add_patch(Rectangle((col - 0.5, row - 0.5), 1, 1, fill=False, hatch="///",
                               edgecolor=INK, linewidth=0, alpha=0.3))  # fmt: skip
    ax.set_xticks(np.arange(-0.5, m.cols, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, m.rows, 1), minor=True)
    ax.grid(which="minor", color=SURFACE, linewidth=2)
    ax.tick_params(which="both", length=0, labelbottom=False, labelleft=False)
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)

    ax.text(hall.dock[1], hall.dock[0], "D", ha="center", va="center", color=INK,
            fontsize=11, fontweight="bold")  # fmt: skip
    policy = policy or {}
    if hall.start not in policy:
        ax.text(hall.start[1], hall.start[0], "R", ha="center", va="center", color=INK,
                fontsize=11, fontweight="bold")  # fmt: skip
    else:  # the start keeps its arrow; a frame marks it
        ax.add_patch(Rectangle((hall.start[1] - 0.45, hall.start[0] - 0.45), 0.9, 0.9,
                               fill=False, edgecolor=INK, linewidth=1.5, gid="start"))  # fmt: skip
    for (row, col), action in policy.items():
        y = row - 0.12 if values is not None else row
        ax.text(col, y, ARROWS[action], ha="center", va="center", color=INK, fontsize=12)
    if values is not None:
        for cell, value in values.items():
            if hall.is_terminal(cell):
                continue
            cost = "∞" if value == -math.inf else f"{-value:.1f}"
            y = cell[0] + 0.28 if policy else cell[0]
            ax.text(cell[1], y, cost, ha="center", va="center", color=INK, fontsize=7)
    if title:
        ax.set_title(title, loc="left", color=INK, fontsize=10)
    return ax
