from pathlib import Path

import pytest

from introai.authoring.blocks import BlockError, process_file, render_block


def render(kind, **params):
    return render_block(kind, params)


JOINT_WORKED_PL = """\
H: silnik jest gorący. S: robot jest wolny.

| | S | ¬S | Razem |
|---|---|---|---|
| H | 0,1 | 0,05 | 0,15 |
| ¬H | 0,15 | 0,7 | 0,85 |
| Razem | 0,25 | 0,75 | 1 |

- P(H) = P(H, S) + P(H, ¬S) = 0,1 + 0,05 = 0,15
- P(S) = P(H, S) + P(¬H, S) = 0,1 + 0,15 = 0,25
- P(H | S) = P(H, S) / P(S) = 0,1 / 0,25 = 0,4
- P(H | ¬S) = P(H, ¬S) / P(¬S) = 0,05 / 0,75 ≈ 0,067

P(H) · P(S) = 0,15 · 0,25 = 0,0375, a P(H, S) = 0,1. Iloczyn różni się od P(H, S), \
więc H i S nie są niezależne."""


def test_joint_table_of_the_worked_example():
    assert render("joint-table", example="joint_worked", lang="pl") == JOINT_WORKED_PL


def test_joint_table_in_english_and_the_exercise_inputs():
    english = render("joint-table", example="joint_worked", lang="en")
    assert english.startswith("H: the motor is hot. S: the robot is slow.\n\n| | S | ¬S | Total |")
    assert "- P(H | ¬S) = P(H, ¬S) / P(¬S) = 0.05 / 0.75 ≈ 0.067" in english
    assert english.endswith(
        "P(H) · P(S) = 0.15 · 0.25 = 0.0375, while P(H, S) = 0.1. The product differs from "
        "P(H, S), so H and S are not independent."
    )
    assert render("joint-table", example="joint_exercise", lang="pl", show="inputs") == (
        "W: na polu stoi woda. R: czujnik wilgoci pokazuje „mokro”.\n\n"
        "| | R | ¬R |\n|---|---|---|\n| W | 0,18 | 0,02 |\n| ¬W | 0,08 | 0,72 |"
    )


BAYES_WORKED_PL = """\
Hipotezy i model czujnika:

| Hipoteza | P(hipoteza) | P(alarm \\| hipoteza) | P(cisza \\| hipoteza) |
|---|---|---|---|
| usterka | 0,01 | 0,95 | 0,05 |
| sprawny | 0,99 | 0,05 | 0,95 |

Odczyty po kolei: alarm, alarm.

**Odczyt 1: alarm.**

| Hipoteza | Przed odczytem | P(alarm \\| hipoteza) | Iloczyn | Po odczycie |
|---|---|---|---|---|
| usterka | 0,01 | 0,95 | 0,0095 | ≈ 0,161 |
| sprawny | 0,99 | 0,05 | 0,0495 | ≈ 0,839 |
| Suma | | | 0,059 | 1 |

Na 10 000 robotów 100 ma usterkę i 95 z nich podnosi alarm. Sprawnych jest 9900 i 495 \
z nich podnosi alarm. Alarm podnosi więc 95 + 495 = 590 robotów, a usterkę ma 95 z nich: \
95 / 590 ≈ 0,161.

**Odczyt 2: alarm.**

| Hipoteza | Przed odczytem | P(alarm \\| hipoteza) | Iloczyn | Po odczycie |
|---|---|---|---|---|
| usterka | ≈ 0,161 | 0,95 | ≈ 0,153 | ≈ 0,7848 |
| sprawny | ≈ 0,839 | 0,05 | ≈ 0,0419 | ≈ 0,2152 |
| Suma | | | ≈ 0,1949 | 1 |

Po wszystkich odczytach P(usterka) ≈ 0,785."""


def test_bayes_update_of_the_worked_example():
    assert render("bayes-update", example="alarm_worked", lang="pl") == BAYES_WORKED_PL


def test_bayes_update_in_english_and_the_exercise_inputs():
    english = render("bayes-update", example="alarm_worked", lang="en")
    assert (
        "Of 10,000 robots, 100 have the fault and 95 of them raise an alarm. 9,900 are healthy "
        "and 495 of them raise an alarm. So 95 + 495 = 590 robots raise an alarm, and 95 of "
        "them have the fault: 95 / 590 ≈ 0.161." in english
    )
    assert english.endswith("After all readings P(fault) ≈ 0.785.")
    inputs = render("bayes-update", example="alarm_exercise", lang="en", show="inputs")
    assert inputs == (
        "Hypotheses and the sensor model:\n\n"
        "| Hypothesis | P(hypothesis) | P(alarm \\| hypothesis) | P(silence \\| hypothesis) |\n"
        "|---|---|---|---|\n"
        "| fault | 0.1 | 0.8 | 0.2 |\n"
        "| healthy | 0.9 | 0.2 | 0.8 |\n\n"
        "Readings in order: alarm, alarm."
    )


NETWORK_TABLES_PL = """\
W tabelach P(X) oznacza P(X = T | wartości rodziców), a P(X = F) = 1 − P(X).

**motor_overload** (bez rodziców)

| P(motor_overload) |
|---|
| 0,1 |

**motor_hot**, rodzic: motor_overload

| motor_overload | P(motor_hot) |
|---|---|
| T | 0,7 |
| F | 0,05 |

**robot_slow**, rodzic: motor_overload

| motor_overload | P(robot_slow) |
|---|---|
| T | 0,8 |
| F | 0,1 |"""


def test_network_tables():
    assert render("network-tables", network="overload_worked", lang="pl") == NETWORK_TABLES_PL
    english = render("network-tables", network="robot_diagnostics", lang="en")
    assert english.startswith(
        "In the tables P(X) means P(X = T | the parents' values), and P(X = F) = 1 − P(X)."
    )
    assert "**robot_slow**, parents: power_fault, motor_overload" in english
    assert "| power_fault | motor_overload | P(robot_slow) |\n|---|---|---|\n| T | T | 0.95 |" in (
        english
    )
    assert english.count("(no parents)") == 3


def test_network_diagram():
    assert render("network-diagram", network="overload_worked") == (
        "```mermaid\nflowchart TD\n    motor_overload\n    motor_hot\n    robot_slow\n"
        "    motor_overload --> motor_hot\n    motor_overload --> robot_slow\n```"
    )
    diagram = render("network-diagram", network="robot_diagnostics")
    assert "    power_fault --> robot_slow\n    motor_overload --> robot_slow" in diagram


ENUMERATION_WORKED_PL = """\
**Pytanie 1:** P(motor_overload | motor_hot = T). Zmienne ukryte: robot_slow.

| motor_overload | robot_slow | Czynniki | Iloczyn |
|---|---|---|---|
| T | T | 0,1 · 0,7 · 0,8 | 0,056 |
| T | F | 0,1 · 0,7 · 0,2 | 0,014 |
| F | T | 0,9 · 0,05 · 0,1 | 0,0045 |
| F | F | 0,9 · 0,05 · 0,9 | 0,0405 |

- czynniki w kolejności zmiennych sieci: motor_overload, motor_hot, robot_slow;
- suma dla motor_overload = T: 0,056 + 0,014 = 0,07;
- suma dla motor_overload = F: 0,0045 + 0,0405 = 0,045;
- po normalizacji P(motor_overload = T | motor_hot = T) = 0,07 / (0,07 + 0,045) ≈ 0,609.

**Pytanie 2:** P(motor_overload | motor_hot = T, robot_slow = T). Zmienne ukryte: brak.

| motor_overload | Czynniki | Iloczyn |
|---|---|---|
| T | 0,1 · 0,7 · 0,8 | 0,056 |
| F | 0,9 · 0,05 · 0,1 | 0,0045 |

- czynniki w kolejności zmiennych sieci: motor_overload, motor_hot, robot_slow;
- suma dla motor_overload = T: 0,056;
- suma dla motor_overload = F: 0,0045;
- po normalizacji P(motor_overload = T | motor_hot = T, robot_slow = T) = \
0,056 / (0,056 + 0,0045) ≈ 0,926."""


def test_enumeration_trace_of_the_worked_example():
    assert render("enumeration-trace", example="overload_worked", lang="pl") == (
        ENUMERATION_WORKED_PL
    )


def test_enumeration_trace_in_english_and_the_exercise_inputs():
    english = render("enumeration-trace", example="overload_worked", lang="en")
    assert "**Question 1:** P(motor_overload | motor_hot = T). Hidden variables: robot_slow." in (
        english
    )
    assert "| motor_overload | robot_slow | Factors | Product |" in english
    assert "Hidden variables: none." in english
    assert english.endswith(
        "- after normalizing, P(motor_overload = T | motor_hot = T, robot_slow = T) = "
        "0.056 / (0.056 + 0.0045) ≈ 0.926."
    )
    assert render("enumeration-trace", example="battery_exercise", lang="pl", show="inputs") == (
        "**Pytanie 1:** P(battery_worn | battery_light_red = T).\n\n"
        "**Pytanie 2:** P(battery_worn | charger_fault = T, battery_light_red = T)."
    )


EU_SHORTCUT_PL = """\
| Stan | P(stan) | `safe` | `shortcut` |
|---|---|---|---|
| `open` | 0,8 | −9 | −5 |
| `blocked` | 0,2 | −9 | −20 |
| EU | | −9 | −8 |

Najbardziej prawdopodobny stan: `open`, P = 0,8. Najlepsza akcja: `shortcut`, EU = −8."""


def test_eu_table_of_the_shortcut():
    assert render("eu-table", example="shortcut_worked", lang="pl") == EU_SHORTCUT_PL
    english = render("eu-table", example="shortcut_worked", lang="en")
    assert english.startswith("| State | P(state) | `safe` | `shortcut` |")
    assert english.endswith(
        "The most likely state: `open`, P = 0.8. The best action: `shortcut`, EU = −8."
    )
    assert render("eu-table", example="shortcut_exercise", lang="en", show="inputs") == (
        "| State | P(state) | `safe` | `shortcut` |\n|---|---|---|---|\n"
        "| `open` | 0.55 | −10 | −4 |\n| `blocked` | 0.45 | −10 | −18 |"
    )


def test_eu_table_of_the_repair_decision():
    table = render("eu-table", example="repair_worked", lang="pl")
    lines = table.split("\n")
    assert lines[0] == (
        "| Stan | P(stan) | `wait` | `replace_battery` | `repair_charger` | `reduce_load` "
        "| `full_service` |"
    )
    assert lines[2] == "| brak usterek | ≈ 0,3581 | 0 | −30 | −60 | −5 | −150 |"
    assert lines[3] == "| battery_worn | ≈ 0,3959 | −200 | −30 | −260 | −205 | −150 |"
    assert "| battery_worn, charger_fault | ≈ 0,0089 | −200 | −230 | −260 | −205 | −150 |" in lines
    assert lines[10] == "| EU | | ≈ −128,4 | ≈ −79,2 | ≈ −161 | ≈ −125,4 | −150 |"
    assert lines[-1] == (
        "Najbardziej prawdopodobny stan: battery_worn, P ≈ 0,396. "
        "Najlepsza akcja: `replace_battery`, EU ≈ −79,2."
    )


@pytest.mark.parametrize(
    "kind, params",
    [
        ("joint-table", {"example": "nope", "lang": "pl"}),
        ("joint-table", {"example": "alarm_worked", "lang": "pl"}),
        ("bayes-update", {"example": "alarm_worked", "lang": "de"}),
        ("enumeration-trace", {"example": "overload_worked", "lang": "en", "show": "most"}),
        ("eu-table", {"example": "joint_worked", "lang": "en"}),
        ("network-tables", {"network": "nope", "lang": "en"}),
        ("network-tables", {"network": "robot_diagnostics", "lang": "de"}),
        ("network-diagram", {"network": "nope"}),
    ],
)
def test_bad_blocks_are_refused(kind, params):
    with pytest.raises(BlockError):
        render_block(kind, params)


@pytest.mark.parametrize(
    "line, refused",
    [
        ("joint-table example=joint_exercise lang=pl", True),
        ("joint-table example=joint_exercise lang=pl show=inputs", False),
        ("joint-table example=joint_worked lang=pl", False),
        ("bayes-update example=alarm_exercise lang=en", True),
        ("bayes-update example=alarm_exercise lang=en show=inputs", False),
        ("enumeration-trace example=battery_exercise lang=pl", True),
        ("enumeration-trace example=battery_exercise lang=pl show=inputs", False),
        ("eu-table example=shortcut_exercise lang=en", True),
        ("eu-table example=shortcut_exercise lang=en show=inputs", False),
        ("eu-table example=repair_worked lang=en", False),
        ("network-tables network=battery_exercise lang=pl", False),
        ("network-diagram network=battery_exercise", False),
    ],
)
def test_exercise_answers_are_refused_in_lessons(tmp_path: Path, line, refused):
    lesson = tmp_path / "modules" / "06_x" / "01_y"
    lesson.mkdir(parents=True)
    page = lesson / "README.md"
    page.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    assert bool(process_file(page, check=False, repo_root=tmp_path)) == refused


def test_enumeration_trace_marks_rounding_only_on_results():
    trace = render("enumeration-trace", example="battery_exercise", lang="pl")
    assert "| T | T | 0,1 · 0,05 · 0,95 | ≈ 0,0048 |" in trace
    assert "- suma dla battery_worn = T: 0,0048 + 0,0855 ≈ 0,0903;" in trace
    assert (
        "- po normalizacji P(battery_worn = T | battery_light_red = T) = "
        "0,0903 / (0,0903 + 0,0531) ≈ 0,63."
    ) in trace
    assert "= ≈" not in trace and "(≈" not in trace


# --- part 2: filter-trace, vpi-table, nb-table --------------------------------------------

FILTER_WORKED_PL = """\
Korytarz to pętla 6 pól, od 0 do 5; po polu 5 jest znowu pole 0. „S” oznacza stację ładowania.

| Pole | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Stacja | S | | | | | |

- model ruchu: P(krok = 0) = 0,2, P(krok = 1) = 0,8;
- model czujnika: P(„stacja” | pole ze stacją) = 0,9, P(„stacja” | pole bez stacji) = 0,1;
- zdarzenia po kolei: odczyt „stacja”, ruch, odczyt „brak stacji”;
- na początku robot może być na każdym polu z tym samym prawdopodobieństwem.

**Zdarzenie 1: odczyt „stacja”.**

| | 0 | 1 | 2 | 3 | 4 | 5 | Suma |
|---|---|---|---|---|---|---|---|
| Przed odczytem | ≈ 0,1667 | ≈ 0,1667 | ≈ 0,1667 | ≈ 0,1667 | ≈ 0,1667 | ≈ 0,1667 | 1 |
| P(„stacja” \\| pole) | 0,9 | 0,1 | 0,1 | 0,1 | 0,1 | 0,1 | |
| Iloczyn | 0,15 | ≈ 0,0167 | ≈ 0,0167 | ≈ 0,0167 | ≈ 0,0167 | ≈ 0,0167 | ≈ 0,2333 |
| Po odczycie | ≈ 0,6429 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | 1 |

**Zdarzenie 2: ruch.**

| | 0 | 1 | 2 | 3 | 4 | 5 | Suma |
|---|---|---|---|---|---|---|---|
| Przed ruchem | ≈ 0,6429 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | 1 |
| Po ruchu | ≈ 0,1857 | ≈ 0,5286 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | 1 |

Na przykład pole 1 po ruchu: 0,2 · 0,0714 (robot był na polu 1 i został) + 0,8 · 0,6429 \
(był na polu 0 i przesunął się o 1) ≈ 0,529.

**Zdarzenie 3: odczyt „brak stacji”.**

| | 0 | 1 | 2 | 3 | 4 | 5 | Suma |
|---|---|---|---|---|---|---|---|
| Przed odczytem | ≈ 0,1857 | ≈ 0,5286 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | 1 |
| P(„brak stacji” \\| pole) | 0,1 | 0,9 | 0,9 | 0,9 | 0,9 | 0,9 | |
| Iloczyn | ≈ 0,0186 | ≈ 0,4757 | ≈ 0,0643 | ≈ 0,0643 | ≈ 0,0643 | ≈ 0,0643 | ≈ 0,7514 |
| Po odczycie | ≈ 0,0247 | ≈ 0,6331 | ≈ 0,0856 | ≈ 0,0856 | ≈ 0,0856 | ≈ 0,0856 | 1 |

Po wszystkich zdarzeniach najbardziej prawdopodobne jest pole 1, P ≈ 0,633."""


def test_filter_trace_of_the_worked_example():
    assert render("filter-trace", example="corridor_worked", lang="pl") == FILTER_WORKED_PL


def test_filter_trace_in_english_and_the_exercise_inputs():
    english = render("filter-trace", example="corridor_worked", lang="en")
    assert english.startswith(
        "The corridor is a loop of 6 cells, 0 to 5; after cell 5 comes cell 0 again. "
        "“S” marks a charging station.\n\n| Cell | 0 | 1 | 2 | 3 | 4 | 5 |"
    )
    assert "- motion model: P(step = 0) = 0.2, P(step = 1) = 0.8;" in english
    assert (
        "- sensor model: P(“station” | a cell with a station) = 0.9, "
        "P(“station” | a cell without a station) = 0.1;"
    ) in english
    assert "**Event 2: move.**" in english
    assert "| P(“no station” \\| cell) | 0.1 | 0.9 |" in english
    assert (
        "For example, cell 1 after the move: 0.2 · 0.0714 (the robot was in cell 1 and stayed) "
        "+ 0.8 · 0.6429 (it was in cell 0 and moved 1) ≈ 0.529."
    ) in english
    assert english.endswith("After all events the most likely cell is 1, P ≈ 0.633.")
    inputs = render("filter-trace", example="corridor_exercise", lang="pl", show="inputs")
    assert inputs.startswith("Korytarz to pętla 5 pól, od 0 do 4;")
    assert "| Stacja | | S | S | | |" in inputs
    assert "- model ruchu: P(krok = 1) = 0,7, P(krok = 2) = 0,3;" in inputs
    assert "P(„stacja” | pole ze stacją) = 0,8, P(„stacja” | pole bez stacji) = 0,1;" in inputs
    assert "Zdarzenie" not in inputs and "≈" not in inputs


VPI_WORKED_PL = """\
| Stan | P(stan) | `safe` | `shortcut` |
|---|---|---|---|
| `open` | 0,8 | −9 | −5 |
| `blocked` | 0,2 | −9 | −20 |
| EU | | −9 | −8 |

Bez informacji: najlepsza akcja `shortcut`, EU = −8.

Z informacją doskonałą najpierw poznajemy stan, a potem wybieramy najlepszą akcję dla tego stanu:

| Stan | P(stan) | Najlepsza akcja | Użyteczność |
|---|---|---|---|
| `open` | 0,8 | `shortcut` | −5 |
| `blocked` | 0,2 | `safe` | −9 |

EU z informacją = 0,8 · (−5) + 0,2 · (−9) = −5,8.

VPI = EU z informacją − EU bez informacji = −5,8 − (−8) = 2,2."""


def test_vpi_table_of_the_worked_example():
    assert render("vpi-table", example="vpi_worked", lang="pl") == VPI_WORKED_PL


def test_vpi_table_in_english_and_the_exercise_inputs():
    english = render("vpi-table", example="vpi_worked", lang="en")
    assert "Without information: the best action is `shortcut`, EU = −8." in english
    assert (
        "With perfect information we first learn the state, then choose the best action "
        "for that state:\n\n| State | P(state) | Best action | Utility |"
    ) in english
    assert "EU with information = 0.8 · (−5) + 0.2 · (−9) = −5.8." in english
    assert english.endswith(
        "VPI = EU with information − EU without information = −5.8 − (−8) = 2.2."
    )
    assert render("vpi-table", example="vpi_exercise", lang="pl", show="inputs") == (
        "| Stan | P(stan) | `ramp` | `lift` |\n|---|---|---|---|\n"
        "| `dry` | 0,7 | −4 | −12 |\n| `slippery` | 0,3 | −30 | −12 |"
    )


NB_WORKED_PL = """\
Roboty uczące:

| Robot | `light` | `slow` | Etykieta |
|---|---|---|---|
| 1 | T | T | `replace_battery` |
| 2 | F | T | `reduce_load` |
| 3 | F | F | `wait` |
| 4 | T | F | `replace_battery` |
| 5 | F | F | `wait` |
| 6 | F | T | `reduce_load` |
| 7 | F | F | `wait` |
| 8 | F | F | `wait` |

Nowe roboty: (`light` = T, `slow` = T) i (`light` = T, `slow` = F).

Wygładzanie Laplace’a z α = 1: P(objaw | etykieta) = (roboty z objawem + 1) / \
(roboty z etykietą + 2).

| Etykieta | Roboty | P(etykieta) | z `light` | P(`light` \\| etykieta) | z `slow` | \
P(`slow` \\| etykieta) |
|---|---|---|---|---|---|---|
| `replace_battery` | 2 | 0,25 | 2 | (2 + 1) / (2 + 2) = 0,75 | 1 | (1 + 1) / (2 + 2) = 0,5 |
| `reduce_load` | 2 | 0,25 | 0 | (0 + 1) / (2 + 2) = 0,25 | 2 | (2 + 1) / (2 + 2) = 0,75 |
| `wait` | 4 | 0,5 | 0 | (0 + 1) / (4 + 2) ≈ 0,1667 | 0 | (0 + 1) / (4 + 2) ≈ 0,1667 |

**Nowy robot 1:** `light` = T, `slow` = T.

| Etykieta | P(etykieta) · czynniki objawów | Iloczyn | P(etykieta \\| objawy) |
|---|---|---|---|
| `replace_battery` | 0,25 · 0,75 · 0,5 | ≈ 0,0938 | ≈ 0,607 |
| `reduce_load` | 0,25 · 0,25 · 0,75 | ≈ 0,0469 | ≈ 0,303 |
| `wait` | 0,5 · 0,1667 · 0,1667 | ≈ 0,0139 | ≈ 0,09 |
| Suma | | ≈ 0,1545 | 1 |

Najbardziej prawdopodobna etykieta: `replace_battery`, P ≈ 0,607.

**Nowy robot 2:** `light` = T, `slow` = F. Brak objawu wnosi 1 − P(objaw | etykieta).

| Etykieta | P(etykieta) · czynniki objawów | Iloczyn | P(etykieta \\| objawy) |
|---|---|---|---|
| `replace_battery` | 0,25 · 0,75 · (1 − 0,5) | ≈ 0,0938 | ≈ 0,524 |
| `reduce_load` | 0,25 · 0,25 · (1 − 0,75) | ≈ 0,0156 | ≈ 0,087 |
| `wait` | 0,5 · 0,1667 · (1 − 0,1667) | ≈ 0,0694 | ≈ 0,388 |
| Suma | | ≈ 0,1788 | 1 |

Najbardziej prawdopodobna etykieta: `replace_battery`, P ≈ 0,524."""


def test_nb_table_of_the_worked_example():
    assert render("nb-table", example="nb_worked", lang="pl") == NB_WORKED_PL


def test_nb_table_in_english_and_the_exercise_inputs():
    english = render("nb-table", example="nb_worked", lang="en")
    assert english.startswith("Training robots:\n\n| Robot | `light` | `slow` | Label |")
    assert "New robots: (`light` = T, `slow` = T) and (`light` = T, `slow` = F)." in english
    assert (
        "Laplace smoothing with α = 1: P(symptom | label) = (robots with the symptom + 1) / "
        "(robots with the label + 2)."
    ) in english
    assert (
        "| Label | Robots | P(label) | with `light` | P(`light` \\| label) | with `slow` | "
        "P(`slow` \\| label) |"
    ) in english
    assert (
        "**New robot 2:** `light` = T, `slow` = F. An absent symptom contributes "
        "1 − P(symptom | label)."
    ) in english
    assert english.endswith("The most likely label: `replace_battery`, P ≈ 0.524.")
    inputs = render("nb-table", example="nb_exercise", lang="pl", show="inputs")
    assert inputs.startswith("Roboty uczące:\n\n| Robot | `light` | `hot` | Etykieta |")
    assert "| 10 | F | T | `wait` |" in inputs
    assert inputs.endswith("Nowe roboty: (`light` = T, `hot` = T) i (`light` = F, `hot` = T).")
    assert "Laplace" not in inputs


@pytest.mark.parametrize(
    "kind, params",
    [
        ("filter-trace", {"example": "nope", "lang": "pl"}),
        ("filter-trace", {"example": "vpi_worked", "lang": "pl"}),
        ("vpi-table", {"example": "corridor_worked", "lang": "en"}),
        ("vpi-table", {"example": "vpi_worked", "lang": "de"}),
        ("nb-table", {"example": "nb_worked", "lang": "en", "show": "some"}),
        ("nb-table", {"example": "repair_worked", "lang": "en"}),
    ],
)
def test_bad_part_2_blocks_are_refused(kind, params):
    with pytest.raises(BlockError):
        render_block(kind, params)


@pytest.mark.parametrize(
    "line, refused",
    [
        ("filter-trace example=corridor_exercise lang=pl", True),
        ("filter-trace example=corridor_exercise lang=pl show=inputs", False),
        ("filter-trace example=corridor_worked lang=en", False),
        ("vpi-table example=vpi_exercise lang=en", True),
        ("vpi-table example=vpi_exercise lang=en show=inputs", False),
        ("eu-table example=vpi_exercise lang=en", True),
        ("vpi-table example=vpi_worked lang=pl", False),
        ("nb-table example=nb_exercise lang=pl", True),
        ("nb-table example=nb_exercise lang=pl show=inputs", False),
        ("nb-table example=nb_worked lang=en", False),
    ],
)
def test_part_2_exercise_answers_are_refused_in_lessons(tmp_path: Path, line, refused):
    lesson = tmp_path / "modules" / "06_x" / "04_y"
    lesson.mkdir(parents=True)
    page = lesson / "README.md"
    page.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    assert bool(process_file(page, check=False, repo_root=tmp_path)) == refused
