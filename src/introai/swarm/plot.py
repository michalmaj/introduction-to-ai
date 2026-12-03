"""Drawing the fleet on the hall and the polarization over time (lesson 4.6)."""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Sequence
from typing import TYPE_CHECKING

from introai.world.plot import EXPANDED, INK, OBSTACLE, PATH, SLOW

if TYPE_CHECKING:
    from matplotlib.axes import Axes

LINE_COLOURS = [PATH, EXPANDED, SLOW, OBSTACLE]
ARROW = 0.8
"""The length of every robot's arrow, in metres."""


def plot_fleet(hall, fleet, *, ax: Axes | None = None, title: str | None = None) -> Axes:
    """Draw the hall and every robot as an arrow along its heading; return the axes.

    Robots standing on the same spot (to the centimetre) get their number written next
    to them.
    """
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    if ax is None:
        _, ax = plt.subplots(figsize=(7, 4.4))
    style = "dashed" if hall.loop else "solid"
    ax.add_patch(
        Rectangle((0, 0), hall.width, hall.height, fill=False, edgecolor=OBSTACLE,
                  linewidth=1.5, linestyle=style)
    )  # fmt: skip
    xs = [r.position[0] for r in fleet]
    ys = [r.position[1] for r in fleet]
    # every arrow has the same length: the picture shows headings, not speeds
    speeds = [math.hypot(*r.velocity) or 1.0 for r in fleet]
    us = [ARROW * r.velocity[0] / s for r, s in zip(fleet, speeds)]
    vs = [ARROW * r.velocity[1] / s for r, s in zip(fleet, speeds)]
    ax.quiver(xs, ys, us, vs, color=PATH, angles="xy", scale_units="xy", scale=1,
              width=0.004, headwidth=3.5, headlength=4, headaxislength=3.5, zorder=3)  # fmt: skip
    heaps = Counter((round(x, 2), round(y, 2)) for x, y in zip(xs, ys))
    for (x, y), count in heaps.items():
        if count > 1:
            ax.text(x + 0.25, y + 0.25, f"×{count}", fontsize=8, color=INK, zorder=4)
    ax.set_xlim(-0.5, hall.width + 0.5)
    ax.set_ylim(-0.5, hall.height + 0.5)
    ax.set_aspect("equal")
    ax.tick_params(colors=OBSTACLE)
    if title is not None:
        ax.set_title(title, fontsize=10, color=INK)
    return ax


def plot_polarization(
    histories: Sequence[Sequence[float]], labels: Sequence[str], *, ax: Axes | None = None
) -> Axes:
    """Draw one polarization curve per history, against the step number."""
    import matplotlib.pyplot as plt

    if ax is None:
        _, ax = plt.subplots(figsize=(7, 3.5))
    for k, (history, label) in enumerate(zip(histories, labels, strict=True)):
        ax.plot(range(len(history)), history, color=LINE_COLOURS[k % len(LINE_COLOURS)],
                linewidth=2, label=label)  # fmt: skip
    ax.set_ylim(0, 1.02)
    ax.set_xlabel("step", color=INK)
    ax.set_ylabel("polarization", color=INK)
    ax.tick_params(colors=OBSTACLE)
    ax.grid(axis="y", color="#e4e3df", linewidth=0.8)
    ax.legend(frameon=False, fontsize=8)
    return ax
