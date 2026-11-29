import pytest

from introai.csp import examples
from introai.csp.examples import (
    BORDERS,
    COLOURS,
    CSP_EXAMPLES,
    CSP_EXERCISES,
    VOIVODESHIP_POSITIONS,
    VOIVODESHIPS,
    ac3_exercise,
    ac3_worked,
    fc_exercise,
    map_colouring,
    n_queens,
)
from introai.csp.reference import count_solutions
from introai.csp.sudoku import SUDOKU_PUZZLES, generate_sudoku, render, sudoku


def test_voivodeships_are_in_alphabetical_order_of_polish_names():
    codes = "DS KP LU LB LD MA MZ OP PK PD PM SL SK WN WP ZP".split()
    assert list(VOIVODESHIPS) == codes
    assert VOIVODESHIPS["WP"] == "wielkopolskie" and VOIVODESHIPS["LD"] == "łódzkie"
    assert set(VOIVODESHIP_POSITIONS) == set(codes)


def test_there_are_34_borders_between_known_voivodeships():
    assert len(BORDERS) == 34
    assert len({frozenset(pair) for pair in BORDERS}) == 34
    assert all(a in VOIVODESHIPS and b in VOIVODESHIPS and a != b for a, b in BORDERS)


def test_wielkopolskie_has_seven_neighbours_in_an_odd_cycle():
    csp = map_colouring(4)
    ring = set(csp.neighbours("WP"))
    assert ring == {"ZP", "PM", "KP", "LD", "OP", "DS", "LB"}
    # walk the ring through borders among WP's neighbours: it is one cycle of length 7
    start = "ZP"
    walk, previous, current = [start], None, start
    while True:
        nxt = [n for n in csp.neighbours(current) if n in ring and n != previous]
        nxt = [n for n in nxt if n not in walk or (n == start and len(walk) > 2)]
        if nxt[0] == start:
            break
        previous, current = current, nxt[0]
        walk.append(current)
    assert len(walk) == 7


def test_map_colouring_uses_the_first_colours():
    assert COLOURS == ("red", "green", "blue", "yellow")
    csp = map_colouring(3)
    assert csp.domains["MZ"] == ("red", "green", "blue")
    assert len(csp.constraints) == 34
    assert csp.neighbours("PK") == ("LU", "MA", "SK")
    with pytest.raises(ValueError):
        map_colouring(5)


def test_n_queens_has_one_constraint_per_pair_of_columns():
    csp = n_queens(4)
    assert csp.variables == (0, 1, 2, 3) and csp.domains[2] == (0, 1, 2, 3)
    assert len(csp.constraints) == 6
    assert csp.satisfies(0, 1, 1, 3)
    assert not csp.satisfies(0, 1, 1, 1)  # same row
    assert not csp.satisfies(0, 1, 1, 2)  # diagonal
    assert not csp.satisfies(3, 0, 1, 2)  # diagonal, other scope order


def test_small_examples():
    worked = ac3_worked()
    assert worked.variables == ("X", "Y", "Z") and len(worked.constraints) == 2
    exercise = ac3_exercise()
    assert exercise.variables == ("A", "B", "C", "D") and len(exercise.constraints) == 4
    assert exercise.satisfies("A", 1, "D", 4) and not exercise.satisfies("D", 3, "A", 1)
    csp, assignment, domains = fc_exercise()
    assert assignment == {"MZ": "red", "SK": "green"}
    assert domains["LU"] == ("blue",) and domains["LD"] == ("blue",)
    assert csp.domains["LD"] == ("red", "green", "blue")


def test_registry():
    assert CSP_EXERCISES == {"fc_exercise", "ac3_exercise"}
    assert CSP_EXERCISES <= set(CSP_EXAMPLES)
    assert {"map_4", "map_3", "queens_8", "ac3_worked"} <= set(CSP_EXAMPLES)
    assert CSP_EXAMPLES["map_3"]().domains["DS"] == ("red", "green", "blue")
    assert examples.EXAMPLE_GIVENS["fc_exercise"] == (("MZ", "red"), ("SK", "green"))


def test_sudoku_has_810_different_constraints():
    csp = sudoku(SUDOKU_PUZZLES["medium"])
    assert len(csp.variables) == 81 and csp.variables[:2] == ((0, 0), (0, 1))
    assert len(csp.constraints) == 810
    assert all(len(csp.neighbours(cell)) == 20 for cell in csp.variables)
    assert csp.domains[(0, 1)] == (4,) and csp.domains[(0, 0)] == tuple(range(1, 10))


def test_sudoku_grid_parsing():
    grid = SUDOKU_PUZZLES["medium"]
    spaced = "\n".join(grid[i : i + 9] for i in range(0, 81, 9))
    zeros = grid.replace(".", "0")
    assert sudoku(spaced).domains == sudoku(grid).domains == sudoku(zeros).domains
    with pytest.raises(ValueError, match="81"):
        sudoku(grid[:80])
    with pytest.raises(ValueError, match="x"):
        sudoku("x" + grid[1:])


def test_render_shows_a_grid_with_boxes():
    text = render(SUDOKU_PUZZLES["medium"])
    lines = text.splitlines()
    assert len(lines) == 11
    assert lines[0] == ". 4 . | . . . | 6 2 8"
    assert lines[3] == "------+-------+------"
    solved = {(r, c): (r * 3 + r // 3 + c) % 9 + 1 for r in range(9) for c in range(9)}
    assert render(solved).splitlines()[0] == "1 2 3 | 4 5 6 | 7 8 9"
    assert render({(0, 0): (5,), (0, 1): (1, 2)}).splitlines()[0].startswith("5 . .")


@pytest.mark.parametrize(
    "key, seed, clues, count",
    [("easy", 1003, 40, 40), ("medium", 0, 0, 24), ("hard", 15, 0, 21)],
)
def test_generator_reproduces_the_pinned_puzzles(key, seed, clues, count):
    puzzle = generate_sudoku(seed, clues=clues)
    assert puzzle == SUDOKU_PUZZLES[key]
    assert sum(ch != "." for ch in puzzle) == count
    assert count_solutions(sudoku(puzzle), cap=2) == 1
