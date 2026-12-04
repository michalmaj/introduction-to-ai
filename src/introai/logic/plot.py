"""Drawing the flooded hall and what the robot knows about it (lesson 5.1)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from introai.world.plot import EXPANDED, INK, OBSTACLE, SLOW, SURFACE

if TYPE_CHECKING:
    from matplotlib.axes import Axes

VISITED = "#e4e3df"


def plot_hall(
    hall,
    exploration=None,
    *,
    ax: Axes | None = None,
    title: str | None = None,
    show_water: bool = False,
) -> Axes:
    """Draw the hall; with an exploration, also what the robot knows.

    - visited cells are grey, with "D" when the robot felt damp there;
    - "W" marks water the robot located (and, with ``show_water``, all water);
    - "?" marks frontier cells the robot could not decide;
    - "R" marks the start.
    """
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    if ax is None:
        _, ax = plt.subplots(figsize=(0.9 * hall.cols + 1, 0.9 * hall.rows + 0.6))
    visited = set(exploration.visited) if exploration else set()
    found = set(exploration.water_found) if exploration else set()
    unknown = set(exploration.unknown) if exploration else set()
    shown_water = set(hall.water) if show_water else found
    for r, c in hall.cells():
        x, y = c - 1, r - 1
        colour = SURFACE
        if (r, c) in visited:
            colour = VISITED
        if (r, c) in shown_water:
            colour = EXPANDED
        ax.add_patch(Rectangle((x, y), 1, 1, facecolor=colour, edgecolor=OBSTACLE, linewidth=1))
        label, ink = "", INK
        if (r, c) in shown_water:
            label, ink = "W", SURFACE
        elif (r, c) in unknown:
            label = "?"
        elif (r, c) == hall.start:
            label = "R"
        elif (r, c) in visited and hall.is_damp((r, c)):
            label, ink = "D", SLOW
        if label:
            ax.text(x + 0.5, y + 0.5, label, ha="center", va="center", fontsize=12,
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
