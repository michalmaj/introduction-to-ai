from pathlib import Path

import pytest

from introai.authoring.blocks import BlockError, process_file, render_block


def render(kind, **params):
    return render_block(kind, params)


KNN_WORKED_PL = """\
Roboty z dziennika i nowy robot:

| Robot | `motor_temp` | `speed` | Etykieta |
|---|---|---|---|
| 1 | 57 | 1,52 | `wait` |
| 2 | 61,5 | 1,31 | `reduce_load` |
| 3 | 44 | 1,49 | `wait` |
| 4 | 55 | 1,28 | `reduce_load` |
| 5 | 60 | 1,55 | `wait` |
| 6 | 47 | 1,33 | `wait` |
| nowy | 58 | 1,3 | ? |

Średnie z dziennika: `motor_temp` 47, `speed` 1,47. Odchylenia standardowe: \
`motor_temp` 8, `speed` 0,12.

Standaryzacja zamienia wartość *x* na (*x* − średnia) / odchylenie. Nowy robot: \
`motor_temp` (58 − 47) / 8 = 1,375, `speed` (1,3 − 1,47) / 0,12 ≈ −1,4167.

| Robot | `motor_temp` po standaryzacji | `speed` po standaryzacji | \
Odległość w jednostkach pomiaru | Odległość po standaryzacji |
|---|---|---|---|---|
| 1 | 1,25 | ≈ 0,4167 | ≈ 1,0239 | ≈ 1,8376 |
| 2 | 1,8125 | ≈ −1,3333 | ≈ 3,5 | ≈ 0,4454 |
| 3 | −0,375 | ≈ 0,1667 | ≈ 14,0013 | ≈ 2,36 |
| 4 | 1 | ≈ −1,5833 | ≈ 3,0001 | ≈ 0,4104 |
| 5 | 1,625 | ≈ 0,6667 | ≈ 2,0156 | ≈ 2,0983 |
| 6 | 0 | ≈ −1,1667 | ≈ 11 | ≈ 1,3975 |

- W jednostkach pomiaru najbliżej są roboty 1, 5, 4. 1-NN: `wait` (robot 1). \
3-NN: `wait`, `wait`, `reduce_load`, więc `wait`.
- Po standaryzacji najbliżej są roboty 4, 2, 6. 1-NN: `reduce_load` (robot 4). \
3-NN: `reduce_load`, `reduce_load`, `wait`, więc `reduce_load`."""


def test_knn_table_of_the_worked_example():
    assert render("knn-table", example="knn_worked", lang="pl") == KNN_WORKED_PL


def test_knn_table_in_english_and_the_exercise_inputs():
    english = render("knn-table", example="knn_worked", lang="en")
    assert english.startswith("Robots from the log and the new robot:\n\n| Robot | `motor_temp` |")
    assert "| new | 58 | 1.3 | ? |" in english
    assert (
        "The new robot: `motor_temp` (58 − 47) / 8 = 1.375, `speed` (1.3 − 1.47) / 0.12 "
        "≈ −1.4167." in english
    )
    assert english.endswith(
        "- After standardizing, the nearest are robots 4, 2, 6. 1-NN: `reduce_load` (robot 4). "
        "3-NN: `reduce_load`, `reduce_load`, `wait`, so `reduce_load`."
    )
    inputs = render("knn-table", example="knn_exercise", lang="pl", show="inputs")
    assert "| nowy | 24,3 | 66 | ? |" in inputs
    assert inputs.endswith(
        "Średnie z dziennika: `voltage` 25, `charge_minutes` 61. Odchylenia standardowe: "
        "`voltage` 0,5, `charge_minutes` 10."
    )
    assert "standaryzacji" not in inputs


CONFUSION_WORKED_PL = """\
| Robot | Prawdziwa etykieta | Przewidziana etykieta |
|---|---|---|
| 1 | `wait` | `wait` |
| 2 | `replace_battery` | `replace_battery` |
| 3 | `wait` | `wait` |
| 4 | `reduce_load` | `wait` |
| 5 | `wait` | `reduce_load` |
| 6 | `wait` | `wait` |
| 7 | `reduce_load` | `reduce_load` |
| 8 | `wait` | `wait` |
| 9 | `repair_charger` | `wait` |
| 10 | `wait` | `wait` |

Macierz pomyłek: wiersz to prawdziwa etykieta, kolumna to przewidziana.

| | `wait` | `replace_battery` | `repair_charger` | `reduce_load` |
|---|---|---|---|---|
| `wait` | 5 | 0 | 0 | 1 |
| `replace_battery` | 0 | 1 | 0 | 0 |
| `repair_charger` | 1 | 0 | 0 | 0 |
| `reduce_load` | 1 | 0 | 0 | 1 |

- Trafność: 7 z 10 robotów, 7 / 10 = 0,7.
- Trafność na zepsutych robotach: 2 z 4, 2 / 4 = 0,5.
- Zepsute roboty uznane za sprawne (przewidziane `wait`): 2.
- Odpowiedź „zawsze `wait`”: 6 z 10, 6 / 10 = 0,6."""


def test_confusion_table_of_the_worked_example():
    assert render("confusion-table", example="evaluation_worked", lang="pl") == (
        CONFUSION_WORKED_PL
    )


def test_confusion_table_in_english_and_the_exercise_inputs():
    english = render("confusion-table", example="evaluation_worked", lang="en")
    assert english.startswith("| Robot | True label | Predicted label |")
    assert "Confusion matrix: a row is the true label, a column the predicted one." in english
    assert english.endswith(
        "- Accuracy: 7 of 10 robots, 7 / 10 = 0.7.\n"
        "- Accuracy on broken robots: 2 of 4, 2 / 4 = 0.5.\n"
        "- Broken robots taken for healthy (predicted `wait`): 2.\n"
        "- The answer “always `wait`”: 6 of 10, 6 / 10 = 0.6."
    )
    inputs = render("confusion-table", example="evaluation_exercise", lang="pl", show="inputs")
    assert inputs.count("\n") == 13  # header, separator and 12 robots
    assert "Macierz" not in inputs


CV_WORKED_PL = """\
Trafność na części walidacyjnej każdego podziału (przykładowe liczby do ćwiczenia):

| *k* | Podział 1 | Podział 2 | Podział 3 | Średnia |
|---|---|---|---|---|
| 1 | 0,88 | 0,86 | 0,87 | 0,87 |
| 5 | 0,9 | 0,91 | 0,89 | 0,9 |
| 15 | 0,92 | 0,9 | 0,91 | 0,91 |
| 51 | 0,89 | 0,9 | 0,88 | 0,89 |

Najwyższa średnia: *k* = 15, (0,92 + 0,9 + 0,91) / 3 = 0,91."""


def test_cv_table_of_the_worked_example():
    assert render("cv-table", example="cv_worked", lang="pl") == CV_WORKED_PL


def test_cv_table_in_english_and_the_exercise_inputs():
    english = render("cv-table", example="cv_worked", lang="en")
    assert english.startswith(
        "Validation accuracy in each split (example numbers for practice):\n\n"
        "| *k* | Split 1 | Split 2 | Split 3 | Mean |"
    )
    assert english.endswith("The highest mean: *k* = 15, (0.92 + 0.9 + 0.91) / 3 = 0.91.")
    inputs = render("cv-table", example="cv_exercise", lang="en", show="inputs")
    assert "| *k* | Split 1 | Split 2 | Split 3 |\n" in inputs
    assert "| 9 | 0.93 | 0.9 | 0.91 |" in inputs
    assert "Mean" not in inputs and "highest" not in inputs


PERCEPTRON_WORKED_PL = """\
Przykłady w kolejności czytania, (x₁, x₂) → y: (−2, −1) → 0, (1, −2) → 1, (0, −1) → 0, \
(1, 0) → 1. Współczynnik uczenia 1. Start: w = (0, 0), b = 0.

| Epoka | x | y | w · x + b | Wyjście | Poprawka | w po kroku | b po kroku |
|---|---|---|---|---|---|---|---|
| 1 | (−2, −1) | 0 | 0 | 0 | — | (0, 0) | 0 |
| 1 | (1, −2) | 1 | 0 | 0 | w + x, b + 1 | (1, −2) | 1 |
| 1 | (0, −1) | 0 | 3 | 1 | w − x, b − 1 | (1, −1) | 0 |
| 1 | (1, 0) | 1 | 1 | 1 | — | (1, −1) | 0 |
| 2 | (−2, −1) | 0 | −1 | 0 | — | (1, −1) | 0 |
| 2 | (1, −2) | 1 | 3 | 1 | — | (1, −1) | 0 |
| 2 | (0, −1) | 0 | 1 | 1 | w − x, b − 1 | (1, 0) | −1 |
| 2 | (1, 0) | 1 | 0 | 0 | w + x, b + 1 | (2, 0) | 0 |
| 3 | (−2, −1) | 0 | −4 | 0 | — | (2, 0) | 0 |
| 3 | (1, −2) | 1 | 2 | 1 | — | (2, 0) | 0 |
| 3 | (0, −1) | 0 | 0 | 0 | — | (2, 0) | 0 |
| 3 | (1, 0) | 1 | 2 | 1 | — | (2, 0) | 0 |

Epoka 3 mija bez pomyłki, więc uczenie się kończy: w = (2, 0), b = 0, po 4 poprawkach."""


def test_perceptron_trace_of_the_worked_example():
    assert render("perceptron-trace", example="perceptron_worked", lang="pl") == (
        PERCEPTRON_WORKED_PL
    )


def test_perceptron_trace_in_english_and_the_exercise_inputs():
    english = render("perceptron-trace", example="perceptron_worked", lang="en")
    assert english.startswith("The examples in reading order, (x₁, x₂) → y: (−2, −1) → 0,")
    assert "| Epoch | x | y | w · x + b | Output | Correction | w after | b after |" in english
    assert english.endswith(
        "Epoch 3 has no mistakes, so learning stops: w = (2, 0), b = 0, after 4 corrections."
    )
    inputs = render("perceptron-trace", example="perceptron_exercise", lang="pl", show="inputs")
    assert inputs == (
        "Przykłady w kolejności czytania, (x₁, x₂) → y: (1, 1) → 0, (1, −1) → 1, "
        "(1, −2) → 1, (0, −1) → 0. Współczynnik uczenia 1. Start: w = (0, 0), b = 0."
    )


@pytest.mark.parametrize(
    "kind, params",
    [
        ("knn-table", {"example": "nope", "lang": "pl"}),
        ("knn-table", {"example": "cv_worked", "lang": "pl"}),
        ("confusion-table", {"example": "evaluation_worked", "lang": "de"}),
        ("cv-table", {"example": "cv_worked", "lang": "en", "show": "most"}),
        ("perceptron-trace", {"example": "band_worked", "lang": "en"}),
    ],
)
def test_bad_learning_blocks_are_refused(kind, params):
    with pytest.raises(BlockError):
        render_block(kind, params)


@pytest.mark.parametrize(
    "line, refused",
    [
        ("knn-table example=knn_exercise lang=pl", True),
        ("knn-table example=knn_exercise lang=pl show=inputs", False),
        ("knn-table example=knn_worked lang=pl", False),
        ("confusion-table example=evaluation_exercise lang=en", True),
        ("confusion-table example=evaluation_exercise lang=en show=inputs", False),
        ("cv-table example=cv_exercise lang=pl", True),
        ("cv-table example=cv_exercise lang=pl show=inputs", False),
        ("perceptron-trace example=perceptron_exercise lang=en", True),
        ("perceptron-trace example=perceptron_exercise lang=en show=inputs", False),
        ("perceptron-trace example=perceptron_worked lang=en", False),
    ],
)
def test_learning_exercise_answers_are_refused_in_lessons(tmp_path: Path, line, refused):
    lesson = tmp_path / "modules" / "07_x" / "01_y"
    lesson.mkdir(parents=True)
    page = lesson / "README.md"
    page.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    assert bool(process_file(page, check=False, repo_root=tmp_path)) == refused
