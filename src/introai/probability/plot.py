"""Drawing for module 6: the risk on the hall's frontier and expected utilities."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

from introai.logic.plot import VISITED
from introai.world.plot import EXPANDED, INK, OBSTACLE, PATH, SLOW, SURFACE

if TYPE_CHECKING:
    from matplotlib.axes import Axes

YELLOW = "#eda100"
LINE_COLOURS = [OBSTACLE, EXPANDED, PATH, SLOW, YELLOW]
"""Line colours in a fixed order: the first action (e.g. "wait") is neutral grey."""
MARKERS = ["o", "s", "^", "D", "v"]


def _mix(colour: str, share: float) -> str:
    """``colour`` mixed with the surface: share 0 is the surface, 1 the colour."""
    a = [int(SURFACE[i : i + 2], 16) for i in (1, 3, 5)]
    b = [int(colour[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * share):02x}" for x, y in zip(a, b))


def plot_water_probabilities(
    hall,
    visited,
    probabilities: Mapping,
    *,
    ax: Axes | None = None,
    title: str | None = None,
    show_water: bool = False,
) -> Axes:
    """Draw the hall with the probability of water on each frontier cell.

    - visited cells are grey, with "D" when the robot felt damp there and "R" at the start;
    - frontier cells show P(water), the more orange the likelier;
    - with ``show_water``, cells with water are blue (other than frontier ones, marked "W").
    """
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    if ax is None:
        _, ax = plt.subplots(figsize=(0.9 * hall.cols + 1, 0.9 * hall.rows + 0.6))
    seen = set(visited)
    for r, c in hall.cells():
        x, y = c - 1, r - 1
        cell = (r, c)
        colour, label, ink = SURFACE, "", INK
        if cell in seen:
            colour = VISITED
            if cell == hall.start:
                label = "R"
            elif hall.is_damp(cell):
                label, ink = "D", SLOW
        elif cell in probabilities:
            p = probabilities[cell]
            colour, label = _mix(PATH, 0.15 + 0.85 * p), f"{p:.2f}"
            ink = SURFACE if p > 0.6 else INK
        if show_water and cell in hall.water:
            colour, ink = EXPANDED, SURFACE
            if cell not in probabilities:
                label = "W"
        ax.add_patch(Rectangle((x, y), 1, 1, facecolor=colour, edgecolor=OBSTACLE, linewidth=1))
        if label:
            size = 9 if cell in probabilities else 12
            ax.text(x + 0.5, y + 0.5, label, ha="center", va="center", fontsize=size,
                    fontweight="bold", color=ink)  # fmt: skip
    ax.set_xlim(0, hall.cols)
    ax.set_ylim(hall.rows, 0)
    ax.set_aspect("equal")
    ax.set_xticks([c - 0.5 for c in range(1, hall.cols + 1)], range(1, hall.cols + 1))
    ax.set_yticks([r - 0.5 for r in range(1, hall.rows + 1)], range(1, hall.rows + 1))
    ax.tick_params(length=0, colors=OBSTACLE)
    for side in ax.spines.values():
        side.set_visible(False)
    if title is not None:
        ax.set_title(title, fontsize=10, color=INK)
    return ax


def plot_eu_lines(
    xs: Sequence[float],
    eu_by_action: Mapping[str, Sequence[float]],
    *,
    ax: Axes | None = None,
    xlabel: str | None = None,
) -> Axes:
    """Draw the expected utility of each action (at most five) against ``xs``."""
    import matplotlib.pyplot as plt

    if len(eu_by_action) > len(LINE_COLOURS):
        raise ValueError(f"plot_eu_lines draws at most {len(LINE_COLOURS)} actions")
    if ax is None:
        _, ax = plt.subplots(figsize=(7, 3.8))
    for k, (action, values) in enumerate(eu_by_action.items()):
        ax.plot(xs, values, color=LINE_COLOURS[k], marker=MARKERS[k], markersize=5,
                linewidth=2, label=action)  # fmt: skip
    if xlabel is not None:
        ax.set_xlabel(xlabel, color=INK)
    ax.tick_params(colors=OBSTACLE)
    ax.grid(axis="y", color=VISITED, linewidth=0.8)
    ax.legend(frameon=False, fontsize=8)
    return ax
