from introai.world.plot import plot_map
from introai.world.warehouse import WarehouseMap

SMALL = "#######\n#R..#.#\n#.#...#\n#...#D#\n#######"


def cell_boxes(ax):
    """The extents of the drawn cells (the collection with gid "cells")."""
    (cells,) = [c for c in ax.collections if c.get_gid() == "cells"]
    return [path.get_extents() for path in cells.get_paths()]


def test_plot_map_draws_grid():
    ax = plot_map(WarehouseMap.from_text(SMALL), path=[(1, 1)], title="small")
    assert not ax.images
    assert ax.get_xlim() == (-0.5, 6.5) and ax.get_ylim() == (4.5, -0.5)
    assert ax.get_title() == "small"


def test_plot_map_draws_every_cell_the_same_size():
    # Q-019: imshow and pixel-snapped grid lines gave uneven gaps between cells.
    m = WarehouseMap.from_text(SMALL)
    ax = plot_map(m, path=[(1, 1), (1, 2)], expanded=[(2, 1)])
    boxes = cell_boxes(ax)
    sizes = {(round(b.width, 9), round(b.height, 9)) for b in boxes}
    assert len(sizes) == 1
    ((width, height),) = sizes
    assert width == height and 0.8 <= width < 1
    centres = {(round((b.x0 + b.x1) / 2, 9), round((b.y0 + b.y1) / 2, 9)) for b in boxes}
    drawn = set(m.walls) | {(1, 1), (1, 2), (2, 1)}
    assert centres == {(col, row) for row, col in drawn}


def test_plot_map_has_legend_and_start_dock_labels():
    m = WarehouseMap.from_text(SMALL)
    ax = plot_map(m, path=[(1, 1), (1, 2)], expanded=[(2, 1)])
    legend_labels = [t.get_text() for t in ax.get_legend().get_texts()]
    assert legend_labels == ["obstacle", "expanded", "path"]
    assert {t.get_text() for t in ax.texts} == {"R", "D"}


def test_plot_map_labels_parcels():
    m = WarehouseMap.from_text("#######\n#R.P#P#\n#.#...#\n#..P#D#\n#######")
    ax = plot_map(m)
    assert sorted(t.get_text() for t in ax.texts) == ["D", "P", "P", "P", "R"]


def test_plot_map_legend_lists_only_what_is_drawn():
    m = WarehouseMap.from_text(SMALL)
    labels = lambda ax: [t.get_text() for t in ax.get_legend().get_texts()]  # noqa: E731
    assert labels(plot_map(m)) == ["obstacle"]
    assert labels(plot_map(m, expanded=[(2, 1)])) == ["obstacle", "expanded"]
    assert labels(plot_map(m, path=[(1, 1)])) == ["obstacle", "path"]


def test_plot_map_can_rename_the_expanded_mark():
    m = WarehouseMap.from_text(SMALL)
    ax = plot_map(m, expanded=[(2, 1)], expanded_label="visited")
    assert [t.get_text() for t in ax.get_legend().get_texts()] == ["obstacle", "visited"]


def test_plot_map_shows_slow_zones_in_the_legend():
    m = WarehouseMap.from_text("#####\n#R~D#\n#####")
    ax = plot_map(m, path=[(1, 1), (1, 2)])
    assert [t.get_text() for t in ax.get_legend().get_texts()] == ["obstacle", "slow zone", "path"]


def test_plot_map_can_hide_the_start():
    ax = plot_map(WarehouseMap.from_text(SMALL), show_start=False)
    assert [t.get_text() for t in ax.texts] == ["D"]
