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


KMEANS_WORKED_PL = """\
Punkty kompletacji (wiersz; kolumna) i stanowiska na start:

| Punkt | Wiersz | Kolumna |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 2 | 1 |
| 3 | 1 | 3 |
| 4 | 5 | 5 |
| 5 | 6 | 6 |
| 6 | 6 | 4 |
| 7 | 1 | 5 |
| 8 | 2 | 5 |

Stanowisko 1: (1; 1). Stanowisko 2: (5; 5).

**Aktualizacja 1.** Kwadraty odległości od stanowisk i najbliższe stanowisko:

| Punkt | Do stanowiska 1 | Do stanowiska 2 | Stanowisko |
|---|---|---|---|
| 1 | 0 | 32 | 1 |
| 2 | 1 | 25 | 1 |
| 3 | 4 | 20 | 1 |
| 4 | 32 | 0 | 2 |
| 5 | 50 | 2 | 2 |
| 6 | 34 | 2 | 2 |
| 7 | 16 | 16 | 1 (remis) |
| 8 | 17 | 9 | 2 |

Nowe stanowiska to średnie ich punktów:

- stanowisko 1, punkty 1, 2, 3, 7: ((1 + 2 + 1 + 1) / 4; (1 + 1 + 3 + 5) / 4) = (1,25; 2,5);
- stanowisko 2, punkty 4, 5, 6, 8: ((5 + 6 + 6 + 2) / 4; (5 + 6 + 4 + 5) / 4) = (4,75; 5).

SSE = 24,5.

**Aktualizacja 2.** Kwadraty odległości od stanowisk i najbliższe stanowisko:

| Punkt | Do stanowiska 1 | Do stanowiska 2 | Stanowisko |
|---|---|---|---|
| 1 | 2,3125 | 30,0625 | 1 |
| 2 | 2,8125 | 23,5625 | 1 |
| 3 | 0,3125 | 18,0625 | 1 |
| 4 | 20,3125 | 0,0625 | 2 |
| 5 | 34,8125 | 2,5625 | 2 |
| 6 | 24,8125 | 2,5625 | 2 |
| 7 | 6,3125 | 14,0625 | 1 |
| 8 | 6,8125 | 7,5625 | 1 (zmiana) |

Nowe stanowiska to średnie ich punktów:

- stanowisko 1, punkty 1, 2, 3, 7, 8: ((1 + 2 + 1 + 1 + 2) / 5; (1 + 1 + 3 + 5 + 5) / 5) = (1,4; 3);
- stanowisko 2, punkty 4, 5, 6: ((5 + 6 + 6) / 3; (5 + 6 + 4) / 3) ≈ (5,6667; 5).

SSE ≈ 19,8667.

Kolejne przypisanie jest takie samo, więc algorytm kończy po 2 aktualizacjach."""


def test_kmeans_step_of_the_worked_example():
    assert render("kmeans-step", example="kmeans_worked", lang="pl") == KMEANS_WORKED_PL


def test_kmeans_step_in_english_and_the_exercise_inputs():
    english = render("kmeans-step", example="kmeans_worked", lang="en")
    assert english.startswith("Pick points (row, column) and the starting stations:")
    assert "Station 1: (1, 1). Station 2: (5, 5)." in english
    assert "| 7 | 16 | 16 | 1 (tie) |" in english
    assert "| 8 | 6.8125 | 7.5625 | 1 (change) |" in english
    assert (
        "- station 2, points 4, 5, 6: ((5 + 6 + 6) / 3, (5 + 6 + 4) / 3) ≈ (5.6667, 5)." in english
    )
    assert english.endswith(
        "The next assignment is the same, so the algorithm stops after 2 updates."
    )
    inputs = render("kmeans-step", example="kmeans_exercise", lang="pl", show="inputs")
    assert inputs.endswith("Stanowisko 1: (1; 2). Stanowisko 2: (6; 5).")
    assert "Aktualizacja" not in inputs


SPLIT_WORKED_PL = """\
| Robot | `speed` | `charge_minutes` | Etykieta |
|---|---|---|---|
| 1 | 1,5 | 58 | `wait` |
| 2 | 1,38 | 104 | `repair_charger` |
| 3 | 1,47 | 62 | `wait` |
| 4 | 1,33 | 96 | `repair_charger` |
| 5 | 1,52 | 66 | `wait` |
| 6 | 1,36 | 60 | `replace_battery` |

Podziały do porównania: `speed` ≤ 1,425 i `charge_minutes` ≤ 81.

W węźle jest 6 robotów: `wait` 3, `repair_charger` 2, `replace_battery` 1. \
H = −(3/6 · log₂ 3/6 + 2/6 · log₂ 2/6 + 1/6 · log₂ 1/6) ≈ 1,4591.

| Podział | Lewa strona (≤) | H lewej | Prawa strona (>) | H prawej | Średnia ważona | Zysk |
|---|---|---|---|---|---|---|
| `speed` ≤ 1,425 | `repair_charger` 2, `replace_battery` 1 | ≈ 0,9183 | `wait` 3 | 0 | \
3/6 · 0,9183 + 3/6 · 0 ≈ 0,4591 | 1 |
| `charge_minutes` ≤ 81 | `wait` 3, `replace_battery` 1 | ≈ 0,8113 | `repair_charger` 2 | 0 | \
4/6 · 0,8113 + 2/6 · 0 ≈ 0,5409 | ≈ 0,9183 |

Większy zysk ma podział `speed` ≤ 1,425."""


def test_split_table_of_the_worked_example():
    assert render("split-table", example="split_worked", lang="pl") == SPLIT_WORKED_PL


def test_split_table_in_english_and_the_exercise_inputs():
    english = render("split-table", example="split_worked", lang="en")
    assert "Splits to compare: `speed` ≤ 1.425 and `charge_minutes` ≤ 81." in english
    assert "The node holds 6 robots: `wait` 3, `repair_charger` 2, `replace_battery` 1." in english
    assert (
        "| Split | Left side (≤) | H left | Right side (>) | H right | Weighted mean | Gain |"
        in english
    )
    assert english.endswith("The larger gain: the split `speed` ≤ 1.425.")
    inputs = render("split-table", example="split_exercise", lang="pl", show="inputs")
    assert inputs.endswith("Podziały do porównania: `motor_temp` ≤ 56 i `voltage` ≤ 24,5.")
    assert "H =" not in inputs


@pytest.mark.parametrize(
    "line, refused",
    [
        ("kmeans-step example=kmeans_exercise lang=pl", True),
        ("kmeans-step example=kmeans_exercise lang=pl show=inputs", False),
        ("kmeans-step example=kmeans_worked lang=en", False),
        ("split-table example=split_exercise lang=en", True),
        ("split-table example=split_exercise lang=en show=inputs", False),
        ("split-table example=split_worked lang=pl", False),
    ],
)
def test_part_2_exercise_answers_are_refused_in_lessons(tmp_path: Path, line, refused):
    lesson = tmp_path / "modules" / "07_x" / "04_y"
    lesson.mkdir(parents=True)
    page = lesson / "README.md"
    page.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    assert bool(process_file(page, check=False, repo_root=tmp_path)) == refused


@pytest.mark.parametrize(
    "kind, params",
    [
        ("kmeans-step", {"example": "split_worked", "lang": "pl"}),
        ("split-table", {"example": "kmeans_worked", "lang": "pl"}),
        ("split-table", {"example": "split_worked", "lang": "de"}),
    ],
)
def test_bad_part_2_blocks_are_refused(kind, params):
    with pytest.raises(BlockError):
        render_block(kind, params)


# --- part 3: regression-steps, genome-table, minutes-table -------------------------------

REGRESSION_WORKED_PL = """\
Punkty (*x*; *y*):

| Punkt | *x* | *y* |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 2 | 3 |
| 3 | 4 | 4 |
| 4 | 5 | 6 |

Krok uczenia: 0,05.

**Prosta ze wzoru.** x̄ = (1 + 2 + 4 + 5) / 4 = 3, ȳ = (1 + 3 + 4 + 6) / 4 = 3,5.

| Punkt | *x* − x̄ | *y* − ȳ | (*x* − x̄)(*y* − ȳ) | (*x* − x̄)² |
|---|---|---|---|---|
| 1 | −2 | −2,5 | 5 | 4 |
| 2 | −1 | −0,5 | 0,5 | 1 |
| 3 | 1 | 0,5 | 0,5 | 1 |
| 4 | 2 | 2,5 | 5 | 4 |
| suma | | | 11 | 10 |

Nachylenie = 11 / 10 = 1,1. Wyraz wolny = 3,5 − 1,1 · 3 = 0,2.

| Punkt | Przewidywanie | Błąd (przewidywanie − *y*) | Błąd² |
|---|---|---|---|
| 1 | 1,3 | 0,3 | 0,09 |
| 2 | 2,4 | −0,6 | 0,36 |
| 3 | 4,6 | 0,6 | 0,36 |
| 4 | 5,7 | −0,3 | 0,09 |

MSE = (0,09 + 0,36 + 0,36 + 0,09) / 4 = 0,225.

**Jeden krok spadku gradientu.** Start: *w* = 0, *b* = 0, więc każde przewidywanie to 0, \
a błąd to −*y*.

- gradient *w*: 2/4 · ((−1) · 1 + (−3) · 2 + (−4) · 4 + (−6) · 5) = 2/4 · (−53) = −26,5;
- gradient *b*: 2/4 · ((−1) + (−3) + (−4) + (−6)) = 2/4 · (−14) = −7.

Po kroku: *w* = 0 − 0,05 · (−26,5) = 1,325, *b* = 0 − 0,05 · (−7) = 0,35."""

GENOME_WORKED_PL = """\
Sieć (2, 2, 1) ma 9 genów:

| Gen | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Wartość | 1 | 0 | −0,5 | 0 | 1 | −0,5 | 1 | 1 | −0,5 |

Po odkodowaniu każdy neuron bierze swoje wagi, a potem wyraz wolny:

| Neuron | Geny | Wagi | Wyraz wolny |
|---|---|---|---|
| ukryty 1 | 1–3 | (1; 0) | −0,5 |
| ukryty 2 | 4–6 | (0; 1) | −0,5 |
| wyjściowy | 7–9 | (1; 1) | −0,5 |

Sieć na wejściach XOR, z funkcją skoku (1, gdy *z* > 0, inaczej 0):

| *x*₁ | *x*₂ | *z* ukrytego 1 | *h*₁ | *z* ukrytego 2 | *h*₂ | *z* wyjściowego | Wyjście | XOR \
| Dobrze? |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | −0,5 | 0 | −0,5 | 0 | −0,5 | 0 | 0 | tak |
| 0 | 1 | −0,5 | 0 | 0,5 | 1 | 0,5 | 1 | 1 | tak |
| 1 | 0 | 0,5 | 1 | −0,5 | 0 | 0,5 | 1 | 1 | tak |
| 1 | 1 | 0,5 | 1 | 0,5 | 1 | 1,5 | 1 | 0 | nie |

Błędne wyjścia: 1 z 4."""

MINUTES_WORKED_PL = """\
| Robot | Naprawa | Właściwa naprawa (etykieta) | Koszt naprawy | Usterka zostaje? \
| Stracone minuty |
|---|---|---|---|---|---|
| 1 | `replace_battery` | `replace_battery` | 30 | nie | 30 |
| 2 | `repair_charger` | `wait` | 60 | nie | 60 |
| 3 | `wait` | `reduce_load` | 0 | tak, + 200 | 200 |
| 4 | `full_service` | `repair_charger` | 150 | nie | 150 |

Średnio (30 + 60 + 200 + 150) / 4 = 110 min na robota."""


def test_regression_steps_of_the_worked_example():
    rendered = render("regression-steps", example="regression_worked", lang="pl")
    assert rendered == REGRESSION_WORKED_PL


def test_regression_steps_in_english_and_the_exercise_inputs():
    english = render("regression-steps", example="regression_worked", lang="en")
    assert english.startswith("Points (*x*, *y*):")
    assert "Learning rate: 0.05." in english
    assert "Slope = 11 / 10 = 1.1. Intercept = 3.5 − 1.1 · 3 = 0.2." in english
    assert "MSE = (0.09 + 0.36 + 0.36 + 0.09) / 4 = 0.225." in english
    assert english.endswith(
        "After the step: *w* = 0 − 0.05 · (−26.5) = 1.325, *b* = 0 − 0.05 · (−7) = 0.35."
    )
    inputs = render("regression-steps", example="regression_exercise", lang="pl", show="inputs")
    assert inputs.endswith("Krok uczenia: 0,1.")
    assert "Nachylenie" not in inputs


def test_genome_table_of_the_worked_example():
    assert render("genome-table", example="genome_worked", lang="pl") == GENOME_WORKED_PL


def test_genome_table_in_english_and_the_exercise_inputs():
    english = render("genome-table", example="genome_worked", lang="en")
    assert english.startswith("The network (2, 2, 1) has 9 genes:")
    assert "| Neuron | Genes | Weights | Bias |" in english
    assert "| output | 7–9 | (1, 1) | −0.5 |" in english
    assert "| 1 | 1 | 0.5 | 1 | 0.5 | 1 | 1.5 | 1 | 0 | no |" in english
    assert english.endswith("Wrong outputs: 1 of 4.")
    inputs = render("genome-table", example="genome_exercise", lang="pl", show="inputs")
    assert inputs.endswith("| Wartość | 2 | 1 | −1 | 1 | 1 | −2 | 1 | −1 | 0 |")
    assert "XOR" not in inputs


def test_minutes_table_of_the_worked_example():
    assert render("minutes-table", example="minutes_worked", lang="pl") == MINUTES_WORKED_PL


def test_minutes_table_in_english_and_the_exercise_inputs():
    english = render("minutes-table", example="minutes_worked", lang="en")
    assert "| 3 | `wait` | `reduce_load` | 0 | yes, + 200 | 200 |" in english
    assert english.endswith("On average (30 + 60 + 200 + 150) / 4 = 110 min per robot.")
    inputs = render("minutes-table", example="minutes_exercise", lang="pl", show="inputs")
    assert inputs.startswith("| Robot | Naprawa | Właściwa naprawa (etykieta) |\n")
    assert "Średnio" not in inputs and "200" not in inputs


@pytest.mark.parametrize(
    "line, refused",
    [
        ("regression-steps example=regression_exercise lang=pl", True),
        ("regression-steps example=regression_exercise lang=pl show=inputs", False),
        ("regression-steps example=regression_worked lang=en", False),
        ("genome-table example=genome_exercise lang=en", True),
        ("genome-table example=genome_exercise lang=en show=inputs", False),
        ("minutes-table example=minutes_exercise lang=pl", True),
        ("minutes-table example=minutes_exercise lang=pl show=inputs", False),
        ("minutes-table example=minutes_worked lang=pl", False),
    ],
)
def test_part_3_exercise_answers_are_refused_in_lessons(tmp_path: Path, line, refused):
    lesson = tmp_path / "modules" / "07_x" / "06_y"
    lesson.mkdir(parents=True)
    page = lesson / "README.md"
    page.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    assert bool(process_file(page, check=False, repo_root=tmp_path)) == refused


@pytest.mark.parametrize(
    "kind, params",
    [
        ("regression-steps", {"example": "genome_worked", "lang": "pl"}),
        ("genome-table", {"example": "minutes_worked", "lang": "pl"}),
        ("minutes-table", {"example": "minutes_worked", "lang": "de"}),
    ],
)
def test_bad_part_3_blocks_are_refused(kind, params):
    with pytest.raises(BlockError):
        render_block(kind, params)
