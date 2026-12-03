from pathlib import Path

import pytest

from introai.authoring.blocks import BlockError, process_file, render_block


def render(kind, **params):
    return render_block(kind, params)


BOIDS_WORKED_PL = """\
Hala 20 × 12 m zamknięta w pętlę. Robot widzi na 3 m, przestrzeń osobista ma 1 m. \
Wagi: separacja 0,05, wyrównanie 0,1, spójność 0,01. Prędkość od 0,1 do 0,4 m na krok.

| Robot | Położenie | Prędkość | Przesunięcie od M | Odległość | M go widzi? \
| W przestrzeni osobistej? |
|---|---|---|---|---|---|---|
| M | (5; 5) | (0,3; 0) | | | | |
| A | (5,3; 5,4) | (0,2; 0,2) | (0,3; 0,4) | 0,5 | tak | tak |
| B | (7; 5,5) | (0,1; 0,2) | (2; 0,5) | 2,062 | tak | nie |
| C | (5,7; 2,9) | (0,3; −0,4) | (0,7; −2,1) | 2,214 | tak | nie |
| D | (9; 9) | (0; 0,3) | (4; 4) | 5,657 | nie | nie |

- Separacja: A: −(0,3; 0,4) / 0,25 = (−1,2; −1,6). Razem (−1,2; −1,6).
- Wyrównanie: średnia prędkość widzianych robotów (0,2; 0) minus prędkość M (0,3; 0) \
= (−0,1; 0).
- Spójność: średnie przesunięcie do widzianych robotów = (1; −0,4).
- Po sterowaniu: (0,3; 0) + 0,05 · separacja + 0,1 · wyrównanie + 0,01 · spójność \
= (0,24; −0,084), prędkość 0,254.
- Prędkość mieści się w granicach, więc nowa prędkość M to (0,24; −0,084)."""


def test_boids_table_of_the_worked_example():
    assert render("boids-table", example="boids_worked", lang="pl") == BOIDS_WORKED_PL


def test_boids_table_of_the_exercise_scales_the_speed():
    full = render("boids-table", example="boids_exercise", lang="en")
    assert "| P | (1, 6) | (0.4, 0) | (2, 0) | 2 | yes | no |" in full
    assert "| T | (15, 6) | (−0.3, 0) | (−4, 0) | 4 | no | no |" in full
    assert "- Separation: Q: −(0, 0.5) / 0.25 = (0, −2). Total (0, −2)." in full
    assert full.endswith(
        "- The speed 0.354 is above 0.3, so the vector is shortened to that length: "
        "M's new velocity is (0.2121, −0.2121)."
    )


def test_boids_table_inputs_hide_the_answers():
    inputs = render("boids-table", example="boids_exercise", lang="pl", show="inputs")
    assert "| Robot | Położenie | Prędkość |" in inputs
    assert "| P | (1; 6) | (0,4; 0) |" in inputs
    assert "Separacja" not in inputs and "Przesunięcie" not in inputs
    assert "max" not in inputs and "0,3 m na krok" in inputs


def test_boids_table_of_the_polarization_exercise():
    inputs = render("boids-table", example="polarization_exercise", lang="en", show="inputs")
    assert inputs == (
        "| Robot | Velocity |\n|---|---|\n| 1 | (0.3, 0) |\n| 2 | (0, 0.2) |\n"
        "| 3 | (0.1, 0) |\n| 4 | (0, −0.4) |"
    )
    full = render("boids-table", example="polarization_exercise", lang="pl")
    assert "| 4 | (0; −0,4) | 0,4 | (0; −1) |" in full
    assert full.endswith("Suma kierunków (2; 0), jej długość 2, polaryzacja 2 / 4 = 0,5.")


NFL_WORKED_EN = """\
Points 1, 2, 3 with values 0 or 1 (lower is better), two evaluations.

| f(1) f(2) f(3) | Non-decreasing? | "3, then 2" |
|---|---|---|
| 0 0 0 | yes | 0 |
| 0 0 1 | yes | 0 |
| 0 1 0 | no | 0 |
| 0 1 1 | yes | 1 |
| 1 0 0 | no | 0 |
| 1 0 1 | no | 0 |
| 1 1 0 | no | 0 |
| 1 1 1 | yes | 1 |

- Mean of the best value over all 8 functions: "3, then 2" 2/8 = 0.25.
- Mean over the 4 non-decreasing functions: "3, then 2" 2/4 = 0.5."""


def test_nfl_table_of_the_worked_example():
    assert render("nfl-table", example="nfl_worked", lang="en") == NFL_WORKED_EN


def test_nfl_table_of_the_exercise():
    inputs = render("nfl-table", example="nfl_exercise", lang="pl", show="inputs")
    assert inputs.splitlines()[2] == "| f(1) f(2) f(3) |"
    assert "| 1 1 0 |" in inputs and "nierosnąca" not in inputs.lower()
    full = render("nfl-table", example="nfl_exercise", lang="pl")
    assert "| f(1) f(2) f(3) | Nierosnąca? | „1, potem 2” | „1, potem 3” |" in full
    assert "| 1 1 0 | tak | 1 | 0 |" in full
    assert full.endswith("- Średnia po 4 funkcjach nierosnących: „1, potem 2” 2/4 = 0,5; "
                         "„1, potem 3” 1/4 = 0,25.")  # fmt: skip


@pytest.mark.parametrize(
    "kind, params",
    [
        ("boids-table", {"example": "nope", "lang": "pl"}),
        ("boids-table", {"example": "boids_worked", "lang": "de"}),
        ("boids-table", {"example": "nfl_worked", "lang": "pl"}),
        ("nfl-table", {"example": "pso_worked", "lang": "en"}),
        ("nfl-table", {"example": "nfl_worked", "lang": "en", "show": "some"}),
    ],
)
def test_bad_blocks_are_refused(kind, params):
    with pytest.raises(BlockError):
        render_block(kind, params)


@pytest.mark.parametrize(
    "line, refused",
    [
        ("boids-table example=boids_exercise lang=pl", True),
        ("boids-table example=boids_exercise lang=pl show=inputs", False),
        ("boids-table example=polarization_exercise lang=en", True),
        ("boids-table example=boids_worked lang=en", False),
        ("nfl-table example=nfl_exercise lang=en", True),
        ("nfl-table example=nfl_exercise lang=en show=inputs", False),
        ("nfl-table example=nfl_worked lang=pl", False),
    ],
)
def test_exercise_answers_are_refused_in_lessons(tmp_path: Path, line, refused):
    lesson = tmp_path / "modules" / "04_x" / "04_y"
    lesson.mkdir(parents=True)
    page = lesson / "README.md"
    page.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    assert bool(process_file(page, check=False, repo_root=tmp_path)) == refused
