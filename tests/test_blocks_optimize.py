from pathlib import Path

import pytest

from introai.authoring.blocks import BlockError, process_file, render_block

TWO_OPT_WORKED_PL = """\
**Krok 1.** Trasa [1, 2, 3, 4], długość 52.

| Ruch (i, j) | Trasa | Długość |
|---|---|---|
| (0, 1) | [2, 1, 3, 4] | 50 |
| **(0, 2)** | **[3, 2, 1, 4]** | **46** |
| (0, 3) | [4, 3, 2, 1] | 52 |
| (1, 2) | [1, 3, 2, 4] | 52 |
| (1, 3) | [1, 4, 3, 2] | 48 |
| (2, 3) | [1, 2, 4, 3] | 64 |

Najkrótszy sąsiad: ruch (0, 2), długość 46 < 52.

**Krok 2.** Trasa [3, 2, 1, 4], długość 46.

| Ruch (i, j) | Trasa | Długość |
|---|---|---|
| **(0, 1)** | **[2, 3, 1, 4]** | **40** |
| (0, 2) | [1, 2, 3, 4] | 52 |
| (0, 3) | [4, 1, 2, 3] | 46 |
| (1, 2) | [3, 1, 2, 4] | 56 |
| (1, 3) | [3, 4, 1, 2] | 52 |
| (2, 3) | [3, 2, 4, 1] | 54 |

Najkrótszy sąsiad: ruch (0, 1), długość 40 < 46.

**Krok 3.** Trasa [2, 3, 1, 4], długość 40.

| Ruch (i, j) | Trasa | Długość |
|---|---|---|
| (0, 1) | [3, 2, 1, 4] | 46 |
| (0, 2) | [1, 3, 2, 4] | 52 |
| (0, 3) | [4, 1, 3, 2] | 40 |
| (1, 2) | [2, 1, 3, 4] | 50 |
| (1, 3) | [2, 4, 1, 3] | 52 |
| (2, 3) | [2, 3, 4, 1] | 48 |

Żaden sąsiad nie jest krótszy niż 40: to optimum lokalne i wspinaczka się kończy."""

OX_WORKED_EN = """\
| | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Parent 1 | 1 | 2 | 3 | **4** | **5** | **6** | 7 | 8 |
| Parent 2 | 8 | 6 | 4 | 2 | 7 | 5 | 3 | 1 |
| Child | 8 | 2 | 7 | **4** | **5** | **6** | 3 | 1 |

1. The child keeps parent 1's segment at positions 3…5: [4, 5, 6].
2. Parent 2's genes from position 6 on, wrapping around: [3, 1, 8, 6, 4, 2, 7, 5].
3. Without the genes of the segment: [3, 1, 8, 2, 7].
4. They fill positions 6, 7, 0, 1, 2 in this order."""

TRANSITION_WORKED_EN = """\
The ant is at stop 2. Not visited yet: 1, 3, 4. α = 1, β = 2.

| Stop j | τ | d | η = 1/d | τ^α · η^β | p(j) |
|---|---|---|---|---|---|
| 1 | 3 | 13 | 1/13 | 0.0178 | 0.3661 |
| 3 | 1 | 6 | 1/6 | 0.0278 | 0.5729 |
| 4 | 0.5 | 13 | 1/13 | 0.0030 | 0.0610 |

Sum of the weights: 0.0485. Each probability is a weight divided by this sum."""


def render(kind, **params):
    return render_block(kind, params)


def test_two_opt_table_of_the_worked_example():
    assert render("two-opt-table", example="two_opt_worked", lang="pl") == TWO_OPT_WORKED_PL


def test_two_opt_table_in_english_starts_with_step_one():
    text = render("two-opt-table", example="two_opt_worked", lang="en")
    assert text.startswith("**Step 1.** Tour [1, 2, 3, 4], length 52.\n\n| Move (i, j) | Tour |")
    assert text.endswith("No neighbour is shorter than 40: a local optimum, so the climb stops.")


def test_crossover_table_of_the_worked_example():
    assert render("ga-table", example="ox_worked", lang="en") == OX_WORKED_EN


def test_transition_table_of_the_worked_example():
    assert render("aco-table", example="transition_worked", lang="en") == TRANSITION_WORKED_EN


def test_transition_table_in_polish_uses_decimal_commas():
    text = render("aco-table", example="transition_worked", lang="pl")
    assert "| 4 | 0,5 | 13 | 1/13 | 0,0030 | 0,0610 |" in text
    assert text.startswith("Mrówka jest na przystanku 2. Do odwiedzenia zostały: 1, 3, 4.")


def test_transition_inputs_show_no_probabilities():
    text = render("aco-table", example="transition_exercise", lang="en", show="inputs")
    assert text == (
        "The ant is at the dock (0). Not visited yet: 1, 2, 3, 4. α = 1, β = 2.\n\n"
        "| Stop j | τ | d |\n|---|---|---|\n| 1 | 2 | 16 |\n| 2 | 1 | 7 |\n| 3 | 1 | 10 |\n"
        "| 4 | 4 | 16 |"
    )


def test_pheromone_table_of_the_worked_example():
    text = render("aco-table", example="pheromone_worked", lang="en")
    assert text.startswith("ρ = 0.25, q = 1. Ants: [1, 2, 3] with L = 16, [3, 1, 2] with L = 20.")
    assert "| (0, 3) | 0.4 | 0.3 | 0.0625 + 0.05 | 0.4125 |" in text
    assert "| (2, 3) | 2 | 1.5 | 0.0625 | 1.5625 |" in text


def test_pheromone_inputs_show_only_the_table_before():
    text = render("aco-table", example="pheromone_exercise", lang="pl", show="inputs")
    assert text == (
        "ρ = 0,5, q = 1. Mrówki: [2, 1, 3] z L = 20.\n\n"
        "| Krawędź | τ przed |\n|---|---|\n| (0, 1) | 1 |\n| (0, 2) | 0,5 |\n| (0, 3) | 2 |\n"
        "| (1, 2) | 1,5 |\n| (1, 3) | 1 |\n| (2, 3) | 0,5 |"
    )


def test_tournament_and_roulette_tables():
    inputs = render("ga-table", example="tournament_exercise", lang="en", show="inputs")
    assert inputs == (
        "| Individual | 0 | 1 | 2 | 3 | 4 | 5 |\n|---|---|---|---|---|---|---|\n"
        "| Tour length | 58 | 44 | 61 | 44 | 70 | 52 |\n\n"
        "Tournaments: [0, 2, 5], [4, 3, 1], [2, 4]."
    )
    full = render("ga-table", example="tournament_exercise", lang="en")
    assert full.endswith("Winners: 5, 3, 2.")
    roulette = render("ga-table", example="roulette_exercise", lang="pl")
    assert "| Prawdopodobieństwo | 0,3704 | 0,2963 | 0,1852 | 0,1481 |" in roulette


def test_crossover_inputs():
    text = render("ga-table", example="ox_exercise", lang="pl", show="inputs")
    assert text == (
        "| | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |\n|---|---|---|---|---|---|---|---|---|\n"
        "| Rodzic 1 | 3 | 7 | 1 | 8 | 2 | 6 | 4 | 5 |\n"
        "| Rodzic 2 | 6 | 1 | 5 | 2 | 8 | 4 | 7 | 3 |\n\n"
        "Punkty cięcia: i = 2, j = 4."
    )


def test_distance_table_and_picking_map():
    assert render("distance-table", example="two_opt_worked") == (
        "| | 0 | 1 | 2 | 3 | 4 |\n|---|---|---|---|---|---|\n"
        "| **0** | 0 | 15 | 8 | 12 | 7 |\n| **1** | 15 | 0 | 13 | 11 | 8 |\n"
        "| **2** | 8 | 13 | 0 | 6 | 13 |\n| **3** | 12 | 11 | 6 | 0 | 11 |\n"
        "| **4** | 7 | 8 | 13 | 11 | 0 |"
    )
    lines = render("picking-map", example="two_opt_worked").split("\n")
    assert lines[0] == "```text" and lines[-1] == "```"
    grid = lines[1:-1]
    assert len(grid) == 18
    assert grid[10][10] == "1" and grid[8][1] == "2" and grid[7][4] == "3" and grid[15][7] == "4"
    assert grid[16][1] == "D" and grid[16][2] == "."


def test_unknown_example_and_options():
    with pytest.raises(BlockError, match="unknown example"):
        render("two-opt-table", example="nope", lang="pl")
    with pytest.raises(BlockError, match="lang"):
        render("two-opt-table", example="two_opt_worked", lang="de")
    with pytest.raises(BlockError, match="show"):
        render("aco-table", example="transition_worked", lang="en", show="half")
    with pytest.raises(BlockError, match="not a"):
        render("aco-table", example="ox_worked", lang="en")


@pytest.mark.parametrize(
    "line, refused",
    [
        ("two-opt-table example=two_opt_exercise lang=pl", True),
        ("ga-table example=ox_exercise lang=pl", True),
        ("ga-table example=ox_exercise lang=pl show=inputs", False),
        ("aco-table example=pheromone_exercise lang=en", True),
        ("aco-table example=transition_exercise lang=en show=inputs", False),
        ("distance-table example=two_opt_exercise", False),
        ("picking-map example=two_opt_exercise", False),
        ("two-opt-table example=two_opt_worked lang=pl", False),
    ],
)
def test_exercise_answers_are_refused_in_lessons(tmp_path: Path, line, refused):
    lesson = tmp_path / "modules" / "04_x" / "01_y"
    lesson.mkdir(parents=True)
    page = lesson / "README.md"
    page.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    problems = process_file(page, check=False, repo_root=tmp_path)
    assert bool(problems) == refused
    if refused:
        assert "would reveal Part A answers" in problems[0]
    answers = tmp_path / "solutions" / "answers.md"
    answers.parent.mkdir()
    answers.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    assert process_file(answers, check=False, repo_root=tmp_path) == []


# --- lessons 4.4 and 4.5 -----------------------------------------------------------------

PSO_WORKED_PL = """\
w = 0,7, c1 = 1, c2 = 2. Granice: pierwsza współrzędna od 0 do 20, druga od 0 do 12.

| Wymiar | x | v | p | g | r1 | r2 | w·v | c1·r1·(p − x) | c2·r2·(g − x) | nowe v | nowe x |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 0,5 | 4 | 6 | 0,5 | 0,1 | 0,35 | 0,5 | 0,6 | 1,45 | 4,45 |
| 2 | 5 | −1 | 4 | 7 | 0,25 | 0,4 | −0,7 | −0,25 | 1,6 | 0,65 | 5,65 |"""

SCHEDULE_WORKED_EN = """\
The day: opens 8, closes 12; ramps R1 (refrigerated), R2; order: A before C. Weight 10.

| Delivery | Duration | Refrigerated | Forklift | Arrives | Ramp | Start | End | Waiting |
|---|---|---|---|---|---|---|---|---|
| A | 2 | yes | — | 8 | R1 | 8 | 10 | 0 |
| B | 1 | no | W | 9 | R2 | 9 | 10 | 0 |
| C | 2 | no | W | 8 | R2 | 9 | 11 | 1 |

Conflicts:

- ramp R2: B [9, 10) and C [9, 11);
- forklift W: B [9, 10) and C [9, 11);
- order A → C: A ends at 10, C starts at 9.

Cost = 10 · 3 + 1 = 31."""


def test_pso_table_of_the_worked_example():
    assert render("pso-table", example="pso_worked", lang="pl") == PSO_WORKED_PL


def test_pso_table_notes_clipping_and_hides_answers_for_inputs():
    full = render("pso-table", example="pso_exercise", lang="en")
    assert "| 2 | 11 | 2 | 12 | 12 | 0.5 | 0.6 | 1 | 0.75 | 0.9 | 2.65 | 13.65 → 12 |" in full
    inputs = render("pso-table", example="pso_exercise", lang="en", show="inputs")
    assert inputs.splitlines()[2] == "| Dimension | x | v | p | g | r1 | r2 |"
    assert "2.65" not in inputs


def test_schedule_table_of_the_worked_example():
    assert render("schedule-table", example="schedule_worked", lang="en") == SCHEDULE_WORKED_EN


def test_schedule_table_inputs_and_polish():
    inputs = render("schedule-table", example="schedule_exercise", lang="pl", show="inputs")
    assert "| Dostawa | Czas | Chłodnicza | Wózek | Przyjazd | Rampa | Start |" in inputs
    assert "Konflikty" not in inputs and "Koszt" not in inputs
    full = render("schedule-table", example="schedule_exercise", lang="pl")
    assert "- kolejność A → C: A kończy się o 11, C zaczyna o 10." in full
    assert full.endswith("Koszt = 10 · 1 + 3 = 13.")


def test_schedule_table_of_the_crossover_exercise():
    inputs = render("schedule-table", example="crossover_exercise", lang="en", show="inputs")
    assert "| Delivery | P | Q | Draw |" in inputs
    assert "| A | (R1, 9) | (R1, 8) | 0.7 |" in inputs
    full = render("schedule-table", example="crossover_exercise", lang="en")
    assert "| A | (R1, 9) | (R1, 8) | 0.7 | Q | (R1, 8) |" in full
    assert "Conflicts: none." in full and full.endswith("Cost = 10 · 0 + 2 = 2.")


@pytest.mark.parametrize(
    "line, refused",
    [
        ("pso-table example=pso_exercise lang=pl", True),
        ("pso-table example=pso_exercise lang=pl show=inputs", False),
        ("schedule-table example=schedule_exercise lang=en", True),
        ("schedule-table example=crossover_exercise lang=en show=inputs", False),
        ("schedule-table example=schedule_worked lang=en", False),
    ],
)
def test_new_exercise_answers_are_refused_in_lessons(tmp_path: Path, line, refused):
    lesson = tmp_path / "modules" / "04_x" / "04_y"
    lesson.mkdir(parents=True)
    page = lesson / "README.md"
    page.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    assert bool(process_file(page, check=False, repo_root=tmp_path)) == refused
