"""Drawing CSPs with matplotlib: a delivery schedule as a Gantt chart, the voivodeship map.

Colours follow the validated course palette. In the Gantt chart refrigerated
deliveries are blue and the others orange, and every bar carries its name (and
forklift), so the chart does not rely on colour alone. On the map each node
also carries the initial of its colour (R, G, B, Y), because four hues are not
safe for every reader without a second cue.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import TYPE_CHECKING

from introai.csp.examples import BORDERS, VOIVODESHIP_POSITIONS, VOIVODESHIPS

if TYPE_CHECKING:
    from matplotlib.axes import Axes

    from introai.csp.schedule import DeliveryDay

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
MUTED = "#52514e"
GRID = "#e4e3df"
COLD = "#2a78d6"
OTHER = "#eb6834"
MAP_COLOURS = {"red": "#e34948", "green": "#008300", "blue": "#2a78d6", "yellow": "#eda100"}
UNASSIGNED = "#e4e3df"
HIGHLIGHT = "#0b0b0b"


def plot_schedule(day: DeliveryDay, schedule: Mapping, ax: Axes | None = None) -> Axes:
    """Draw ``schedule`` (delivery → (ramp, start)) as bars, one row per ramp."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch, Rectangle

    hours = day.closes - day.opens
    if ax is None:
        _, ax = plt.subplots(
            figsize=(1.6 + 0.85 * hours, 0.9 + 0.55 * len(day.ramps)), layout="constrained"
        )
    rows = {ramp.name: i for i, ramp in enumerate(day.ramps)}
    for delivery in day.deliveries:
        if delivery.name not in schedule:
            continue
        ramp, start = schedule[delivery.name]
        y = rows.get(ramp)
        if y is None:
            continue
        colour = COLD if delivery.refrigerated else OTHER
        ax.add_patch(
            Rectangle(
                (start + 0.03, y - 0.36),
                delivery.duration - 0.06,
                0.72,
                facecolor=colour,
                edgecolor=SURFACE,
                linewidth=2,
            )
        )
        label = (
            delivery.name if delivery.forklift is None else f"{delivery.name}\n{delivery.forklift}"
        )
        ax.text(
            start + delivery.duration / 2,
            y,
            label,
            ha="center",
            va="center",
            fontsize=8,
            color=INK,
        )
    ax.set_xlim(day.opens, day.closes)
    ax.set_ylim(len(day.ramps) - 0.5, -0.5)
    ax.set_xticks(range(day.opens, day.closes + 1))
    ax.set_xticklabels([f"{h}:00" for h in range(day.opens, day.closes + 1)], fontsize=8)
    ax.set_yticks(range(len(day.ramps)))
    ax.set_yticklabels(
        [f"{ramp.name} (cold)" if ramp.refrigerated else ramp.name for ramp in day.ramps]
    )
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED, length=0)
    ax.set_facecolor(SURFACE)
    ax.legend(
        handles=[Patch(color=COLD, label="refrigerated"), Patch(color=OTHER, label="other")],
        loc="upper left",
        bbox_to_anchor=(1.0, 1.0),
        frameon=False,
        fontsize=8,
    )
    return ax


def plot_map(
    assignment: Mapping[str, str],
    ax: Axes | None = None,
    highlight: Iterable[tuple[str, str]] = (),
) -> Axes:
    """Draw the voivodeships as a schematic graph coloured by ``assignment``.

    Nodes sit at approximate centres; edges are the 34 borders. Edges listed in
    ``highlight`` are drawn thick. Unassigned voivodeships are grey.
    """
    import matplotlib.pyplot as plt

    if ax is None:
        _, ax = plt.subplots(figsize=(6.2, 5.6))
    marked = {frozenset(edge) for edge in highlight}
    for a, b in BORDERS:
        (xa, ya), (xb, yb) = VOIVODESHIP_POSITIONS[a], VOIVODESHIP_POSITIONS[b]
        thick = frozenset((a, b)) in marked
        ax.plot(
            [xa, xb],
            [ya, yb],
            color=HIGHLIGHT if thick else GRID,
            linewidth=3 if thick else 1.5,
            zorder=1,
        )
    for code in VOIVODESHIPS:
        x, y = VOIVODESHIP_POSITIONS[code]
        colour = assignment.get(code)
        fill = MAP_COLOURS.get(colour, UNASSIGNED)
        ax.scatter([x], [y], s=900, color=fill, edgecolors=SURFACE, linewidths=2, zorder=2)
        text = code if colour is None else f"{code}\n{colour[0].upper()}"
        ink = INK if colour in (None, "yellow") else SURFACE
        ax.text(x, y, text, ha="center", va="center", fontsize=8, color=ink, zorder=3)
    ax.set_aspect(1.6)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_facecolor(SURFACE)
    ax.set_title("Voivodeships and their borders (schematic)", fontsize=10, color=INK)
    return ax
