"""Drawing warehouse maps with matplotlib.

Colors follow a validated palette: expanded cells use categorical slot 1 (blue),
the path slot 2 (orange); obstacles are neutral ink and free floor is the
chart surface. The legend names the marks that are actually drawn.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from typing import TYPE_CHECKING

from introai.world.warehouse import Cell, WarehouseMap

if TYPE_CHECKING:
    from matplotlib.axes import Axes

SURFACE = "#fcfcfb"
OBSTACLE = "#52514e"
EXPANDED = "#2a78d6"
PATH = "#eb6834"
SLOW = "#1baf7a"
INK = "#0b0b0b"

CELL_GAP = 0.1  # the surface-colored gap between neighbouring cells, as a share of a cell


def plot_map(
    warehouse: WarehouseMap,
    *,
    path: Sequence[Cell] = (),
    expanded: Iterable[Cell] = (),
    title: str | None = None,
    ax: Axes | None = None,
    expanded_label: str = "expanded",
    show_start: bool = True,
) -> Axes:
    """Draw the map, the expanded cells and the path; return the axes.

    With ``show_start=False`` the robot's start ``R`` is drawn as plain floor.
    """
    import matplotlib.pyplot as plt
    from matplotlib.collections import PatchCollection
    from matplotlib.patches import Patch, Rectangle

    if ax is None:
        _, ax = plt.subplots(figsize=(warehouse.cols * 0.35 + 1.8, warehouse.rows * 0.35 + 0.6))

    colors: dict[Cell, str] = {cell: SLOW for cell in warehouse.slow}
    expanded_cells = list(expanded)
    colors.update({cell: EXPANDED for cell in expanded_cells})
    colors.update({cell: PATH for cell in path})
    colors.update({cell: OBSTACLE for cell in warehouse.walls})

    # Every marked cell is a square of the same size in data units, so the surface-colored
    # gaps between cells are even at any size (Q-019: imshow with pixel-snapped grid lines
    # made some gaps vanish). Free floor is the axes' surface color.
    side = 1 - CELL_GAP
    cells = sorted(colors)
    squares = [Rectangle((col - side / 2, row - side / 2), side, side) for row, col in cells]
    collection = PatchCollection(squares, facecolors=[colors[c] for c in cells], linewidths=0)
    collection.set_gid("cells")
    ax.add_collection(collection)
    # Slow zones also get a hatch, so they stay visible under the path and expanded marks.
    for row, col in sorted(warehouse.slow):
        ax.add_patch(
            Rectangle(
                (col - side / 2, row - side / 2),
                side,
                side,
                fill=False,
                hatch="///",
                edgecolor=INK,
                linewidth=0,
                alpha=0.35,
            )
        )
    ax.set_facecolor(SURFACE)
    ax.set_xlim(-0.5, warehouse.cols - 0.5)
    ax.set_ylim(warehouse.rows - 0.5, -0.5)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)

    labels = [("R", warehouse.start)] if show_start else []
    labels.append(("D", warehouse.dock))
    labels += [("P", cell) for cell in sorted(warehouse.parcels)]
    for label, (row, col) in labels:
        ax.text(
            col,
            row,
            label,
            ha="center",
            va="center",
            fontsize=8,
            fontweight="bold",
            color=INK,
            bbox={"boxstyle": "round,pad=0.15", "facecolor": SURFACE, "edgecolor": "none"},
        )

    handles = [Patch(facecolor=OBSTACLE, label="obstacle")]
    if warehouse.slow:
        handles.append(Patch(facecolor=SLOW, hatch="///", label="slow zone"))
    if expanded_cells:
        handles.append(Patch(facecolor=EXPANDED, label=expanded_label))
    if path:
        handles.append(Patch(facecolor=PATH, label="path"))
    ax.legend(
        handles=handles,
        loc="upper left",
        bbox_to_anchor=(1.01, 1.0),
        frameon=False,
        fontsize=8,
        labelcolor=INK,
    )
    if title is not None:
        ax.set_title(title, fontsize=10, color=INK)
    return ax
