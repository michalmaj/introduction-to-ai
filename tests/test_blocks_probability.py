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
