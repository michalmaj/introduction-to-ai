"""Drawing tours on the picking map, charging stations on the hall and particle swarms."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from introai.optimize.picking import PickingProblem
from introai.world.plot import INK, OBSTACLE, PATH, SURFACE, plot_map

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


def plot_stations(problem, x: Sequence[float], *, ax: Axes | None = None, title: str | None = None):
    """Draw the hall, the work stations, the charging stations in ``x`` and who uses which."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    from introai.optimize.continuous import HALL, WORK_STATIONS

    if ax is None:
        _, ax = plt.subplots(figsize=(8, 5.2))
    stations = [(x[i], x[i + 1]) for i in range(0, len(x), 2)]
    for px, py in WORK_STATIONS:
        sx, sy = min(stations, key=lambda s: (px - s[0]) ** 2 + (py - s[1]) ** 2)
        ax.plot([px, sx], [py, sy], color=OBSTACLE, linewidth=0.6, alpha=0.35, zorder=1)
    ax.add_patch(Rectangle((0, 0), *HALL, fill=False, edgecolor=OBSTACLE, linewidth=1.5))
    ax.scatter(*zip(*WORK_STATIONS), s=18, color=OBSTACLE, zorder=2, label="work station")
    ax.scatter(*zip(*stations), s=160, marker="P", color=PATH, edgecolor=SURFACE,
               linewidth=1.5, zorder=3, label="charging station")  # fmt: skip
    ax.set_xlim(-0.5, HALL[0] + 0.5)
    ax.set_ylim(-0.5, HALL[1] + 0.5)
    ax.set_aspect("equal")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=False, fontsize=8)
    ax.tick_params(colors=OBSTACLE)
    if title is not None:
        ax.set_title(title, fontsize=10, color=INK)
    return ax


def plot_swarm(problem, positions, *, ax: Axes | None = None, title: str | None = None):
    """Draw a two-dimensional cost as contours and the particles' positions on top."""
    import matplotlib.pyplot as plt
    import numpy as np

    if problem.dim != 2:
        raise ValueError("plot_swarm draws two-dimensional problems only")
    if ax is None:
        _, ax = plt.subplots(figsize=(5, 5))
    (x0, x1), (y0, y1) = problem.bounds
    xs, ys = np.linspace(x0, x1, 200), np.linspace(y0, y1, 200)
    grid = np.array([[problem._function([a, b]) for a in xs] for b in ys])
    ax.contourf(xs, ys, grid, levels=20, cmap="Blues_r", alpha=0.8)
    ax.scatter([p[0] for p in positions], [p[1] for p in positions], s=30, color=PATH,
               edgecolor=SURFACE, linewidth=1, zorder=3)  # fmt: skip
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    if title is not None:
        ax.set_title(title, fontsize=10, color=INK)
    return ax
