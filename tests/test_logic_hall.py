import pytest

from introai.logic.formula import Symbol
from introai.logic.hall import HALLS_DIR, FloodedHall, damp, water

SMALL = """\
R..
..W
...
"""


def test_reading_a_hall():
    hall = FloodedHall.from_text(SMALL)
    assert (hall.rows, hall.cols, hall.start) == (3, 3, (1, 1))
    assert hall.water == frozenset({(2, 3)})
    assert hall.cells() == [(r, c) for r in (1, 2, 3) for c in (1, 2, 3)]


def test_neighbours_at_corners_edges_and_the_middle():
    hall = FloodedHall.from_text(SMALL)
    assert hall.neighbours((1, 1)) == [(1, 2), (2, 1)]
    assert hall.neighbours((1, 2)) == [(1, 1), (1, 3), (2, 2)]
    assert hall.neighbours((2, 2)) == [(1, 2), (2, 1), (2, 3), (3, 2)]
    assert hall.neighbours((3, 3)) == [(2, 3), (3, 2)]


def test_percepts():
    hall = FloodedHall.from_text(SMALL)
    assert hall.is_damp((1, 3)) and hall.is_damp((2, 2)) and hall.is_damp((3, 3))
    assert not hall.is_damp((1, 1)) and not hall.is_damp((1, 2))
    assert not hall.is_damp((2, 3))  # its own water does not count


def test_symbols_of_a_cell():
    assert water((2, 3)) == Symbol("W23")
    assert damp((1, 4)) == Symbol("D14")


@pytest.mark.parametrize(
    "text, message",
    [
        ("R.\n...\n", "rectangle"),
        ("..\n..\n", "R"),
        ("RR\n..\n", "R"),
        ("R.X\n...\n", "character"),
        ("R" + "." * 9 + "\n", "9"),
        ("R\n", "two cells"),
    ],
)
def test_bad_halls_are_rejected(text, message):
    with pytest.raises(ValueError, match=message):
        FloodedHall.from_text(text)


def test_the_start_may_be_anywhere():
    assert FloodedHall.from_text("W.\nR.\n").start == (2, 1)


def test_the_map_files():
    four = FloodedHall.from_file(HALLS_DIR / "flooded_4x4.txt")
    assert (four.rows, four.cols) == (4, 4)
    assert four.water == frozenset({(1, 4), (3, 3), (4, 2)})
    five = FloodedHall.from_file(HALLS_DIR / "flooded_5x5.txt")
    assert five.water == frozenset({(2, 5), (3, 3), (5, 1), (5, 5)})
