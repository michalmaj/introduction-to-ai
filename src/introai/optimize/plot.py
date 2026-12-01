"""Drawing tours on the picking map."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from introai.optimize.picking import PickingProblem
from introai.world.plot import INK, SURFACE, plot_map

if TYPE_CHECKING:
    from matplotlib.axes import Axes


def plot_tour(
    problem: PickingProblem,
    tour: Sequence[int],
    *,
    ax: Axes | None = None,
    title: str | None = None,
) -> Axes:
    """Draw the map, the route of ``tour`` and the numbered stops; return the axes."""
    ax = plot_map(problem.warehouse, path=problem.route(tour), title=title, ax=ax, show_start=False)
    for number, (row, col) in enumerate(problem.cells[1:], start=1):
        ax.text(
            col,
            row,
            str(number),
            ha="center",
            va="center",
            fontsize=7,
            fontweight="bold",
            color=INK,
            bbox={"boxstyle": "round,pad=0.15", "facecolor": SURFACE, "edgecolor": "none"},
        )
    return ax
