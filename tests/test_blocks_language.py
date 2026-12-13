from pathlib import Path

import pytest

from introai.authoring.blocks import BlockError, process_file, render_block


def render(kind, **params):
    return render_block(kind, params)


NGRAM_WORKED_PL = """\
Dzienniki zdarzeń robota, każdy to jedno zdanie: `start pick pick dock`, \
`start charge pick dock`, `start pick dock`. Słownik *V*: `charge`, `dock`, `pick`, \
`start`, `</s>` (|*V*| = 5).

P(*w* | kontekst) = (liczba + *k*) / (suma + *k* · |*V*|). Bez wygładzania *k* = 0, \
z wygładzaniem add-1 *k* = 1.

| Kontekst | Następne zdarzenia (liczby) | Suma | P bez wygładzania | P z add-1 |
|---|---|---|---|---|
| `<s>` | `start` 3 | 3 | `start` 1 | `start` 0,5; każde inne 0,125 |
| `charge` | `pick` 1 | 1 | `pick` 1 | `pick` ≈ 0,3333; każde inne ≈ 0,1667 |
| `dock` | `</s>` 3 | 3 | `</s>` 1 | `</s>` 0,5; każde inne 0,125 |
| `pick` | `dock` 3, `pick` 1 | 4 | `dock` 0,75; `pick` 0,25 | \
`dock` ≈ 0,4444; `pick` ≈ 0,2222; każde inne ≈ 0,1111 |
| `start` | `pick` 2, `charge` 1 | 3 | `pick` ≈ 0,6667; `charge` ≈ 0,3333 | \
`pick` 0,375; `charge` 0,25; każde inne 0,125 |"""

NGRAM_WORKED_EN_HEAD = """\
Robot event logs, each one sentence: `start pick pick dock`, `start charge pick dock`, \
`start pick dock`. Vocabulary *V*: `charge`, `dock`, `pick`, `start`, `</s>` (|*V*| = 5).

P(*w* | context) = (count + *k*) / (total + *k* · |*V*|). Without smoothing *k* = 0, \
with add-1 smoothing *k* = 1.

| Context | Next events (counts) | Total | P without smoothing | P with add-1 |
|---|---|---|---|---|
| `<s>` | `start` 3 | 3 | `start` 1 | `start` 0.5; any other 0.125 |"""

TEMPERATURE_WORKED_PL = """\
Rozkład następnego zdarzenia po `start`: `pick` ≈ 0,6667; `charge` ≈ 0,3333. \
Temperatury *T*: 0,5 i 2.

Każde *p* podnosimy do potęgi 1/*T*, a potem dzielimy przez sumę, żeby wyniki znów \
sumowały się do 1.

| *T* | *p*<sup>1/*T*</sup> | Suma | Po normalizacji |
|---|---|---|---|
| 0,5 | `pick` ≈ 0,4444; `charge` ≈ 0,1111 | ≈ 0,5556 | `pick` 0,8; `charge` 0,2 |
| 2 | `pick` ≈ 0,8165; `charge` ≈ 0,5774 | ≈ 1,3938 | `pick` ≈ 0,5858; \
`charge` ≈ 0,4142 |"""

FORMS_WORKED_EN = """\
The chance of each form at the repair verb: masculine (…łem) 0.8; feminine (…łam) 0.2. \
Temperatures *T*: 0.5 and 2.

Raise each *p* to the power 1/*T*, then divide by the sum, so that the results add up to \
1 again.

| *T* | *p*<sup>1/*T*</sup> | Sum | Normalized |
|---|---|---|---|
| 0.5 | masculine 0.64; feminine 0.04 | 0.68 | masculine ≈ 0.9412; feminine ≈ 0.0588 |
| 2 | masculine ≈ 0.8944; feminine ≈ 0.4472 | ≈ 1.3416 | masculine ≈ 0.6667; \
feminine ≈ 0.3333 |"""

PERPLEXITY_WORKED_PL = """\
Model: bigramy z dzienników `start pick pick dock`, `start charge pick dock`, `start pick dock`; \
słownik ma 5 słów razem z `</s>`. Dzienniki testowe: `start pick dock` bez wygładzania, \
`start dock` bez wygładzania, `start dock` z add-1.

Perpleksja to exp(−średnia ln P) po wszystkich przewidywanych tokenach, razem z `</s>`, \
bez `<s>`.

**`start pick dock`, bez wygładzania**

| Krok | Kontekst | Token | P | ln P |
|---|---|---|---|---|
| 1 | `<s>` | `start` | 1 | 0 |
| 2 | `start` | `pick` | ≈ 0,6667 | ≈ −0,4055 |
| 3 | `pick` | `dock` | 0,75 | ≈ −0,2877 |
| 4 | `dock` | `</s>` | 1 | 0 |

Suma ln P ≈ −0,6931, średnia ≈ −0,1733, perpleksja = exp(−średnia) ≈ 1,189.

**`start dock`, bez wygładzania**

| Krok | Kontekst | Token | P | ln P |
|---|---|---|---|---|
| 1 | `<s>` | `start` | 1 | 0 |
| 2 | `start` | `dock` | 0 | −∞ |

P = 0, więc perpleksja jest nieskończona.

**`start dock`, add-1**

| Krok | Kontekst | Token | P | ln P |
|---|---|---|---|---|
| 1 | `<s>` | `start` | 0,5 | ≈ −0,6931 |
| 2 | `start` | `dock` | 0,125 | ≈ −2,0794 |
| 3 | `dock` | `</s>` | 0,5 | ≈ −0,6931 |

Suma ln P ≈ −3,4657, średnia ≈ −1,1552, perpleksja = exp(−średnia) ≈ 3,175."""

VERDICT_WORKED_PL = """\
Rejestr serwisowy:

| Robot | Objawy | Naprawa |
|---|---|---|
| r-0301 | `battery_light_red`, `robot_slow` | `replace_battery` |
| r-0302 | `motor_hot` | `wait` |

Fakty odczytane z raportów:

| Raport | Robot | Objawy | Naprawy | Werdykt | Dlaczego |
|---|---|---|---|---|---|
| 1 | r-0301 | `robot_slow`, `battery_light_red` | `replace_battery` | `consistent` \
| objawy i naprawa jak w rejestrze |
| 2 | r-0302 | `motor_hot` | `wait`, `reduce_load` | `contradicted` \
| więcej niż jedna naprawa, a rejestr ma jedną |
| 3 | r-0399 | `motor_hot` | `reduce_load` | `unverifiable` \
| robota r-0399 nie ma w rejestrze |"""

VERDICT_EXERCISE_EN_INPUTS = """\
The service register:

| Robot | Symptoms | Repair |
|---|---|---|
| r-0101 | `robot_slow`, `motor_hot` | `reduce_load` |
| r-0102 | `battery_light_red` | `replace_battery` |
| r-0103 | `charging_slow` | `wait` |

Facts read from the reports:

| Report | Robot | Symptoms | Repairs |
|---|---|---|---|
| 1 | r-0101 | `motor_hot`, `robot_slow` | `reduce_load` |
| 2 | r-0102 | `battery_light_red` | `repair_charger` |
| 3 | r-0107 | `charging_slow` | `repair_charger` |
| 4 | r-0103 | `charging_slow`, `robot_slow` | `wait` |"""

COPY_WORKED_PL = """\
Dzienniki uczące: 1. `start pick pick dock`, 2. `start charge pick dock`. Dziennik wygenerowany: \
`start pick charge pick dock`.

| Od tokenu | Najdłuższy fragment od tego miejsca, który jest w jednym dzienniku uczącym | Długość \
| Dziennik |
|---|---|---|---|
| 1 | `start pick` | 2 | 1 |
| 2 | `pick` | 1 | 1 |
| 3 | `charge pick dock` | 3 | 2 |
| 4 | `pick dock` | 2 | 1 |
| 5 | `dock` | 1 | 1 |

Najdłuższy skopiowany fragment: `charge pick dock` (długość 3), z dziennika 2."""

COPY_EXERCISE_EN_INPUTS = """\
Training logs: 1. `start pick charge pick dock`, 2. `start pick pick dock`, \
3. `start charge charge dock`, 4. `start pick dock`. Generated log: \
`start pick pick charge pick dock`."""


@pytest.mark.parametrize(
    ("kind", "example", "lang", "expected"),
    [
        ("ngram-table", "bigram_worked", "pl", NGRAM_WORKED_PL),
        ("temperature-table", "temperature_worked", "pl", TEMPERATURE_WORKED_PL),
        ("temperature-table", "forms_worked", "en", FORMS_WORKED_EN),
        ("perplexity-trace", "perplexity_worked", "pl", PERPLEXITY_WORKED_PL),
        ("verdict-table", "verdict_worked", "pl", VERDICT_WORKED_PL),
        ("copy-trace", "copy_worked", "pl", COPY_WORKED_PL),
    ],
)
def test_worked_blocks(kind, example, lang, expected):
    assert render(kind, example=example, lang=lang) == expected


def test_ngram_table_in_english():
    assert render("ngram-table", example="bigram_worked", lang="en").startswith(
        NGRAM_WORKED_EN_HEAD
    )


def test_english_perplexity_and_copy():
    text = render("perplexity-trace", example="perplexity_worked", lang="en")
    assert "P = 0, so the perplexity is infinite." in text
    assert "perplexity = exp(−mean) ≈ 3.175" in text
    text = render("copy-trace", example="copy_worked", lang="en")
    assert text.endswith("The longest copied run: `charge pick dock` (length 3), from log 2.")


@pytest.mark.parametrize(
    ("kind", "example", "lang", "expected"),
    [
        ("verdict-table", "verdict_exercise", "en", VERDICT_EXERCISE_EN_INPUTS),
        ("copy-trace", "copy_exercise", "en", COPY_EXERCISE_EN_INPUTS),
    ],
)
def test_exercise_inputs(kind, example, lang, expected):
    assert render(kind, example=example, lang=lang, show="inputs") == expected


def test_inputs_of_the_other_exercises():
    text = render("ngram-table", example="bigram_exercise", lang="pl", show="inputs")
    assert "`start pick charge pick dock`" in text and "|---" not in text
    text = render("temperature-table", example="temperature_exercise", lang="en", show="inputs")
    assert text.startswith("The next event's distribution after `start`: `pick` 0.75;")
    assert "|---" not in text
    text = render("temperature-table", example="forms_exercise", lang="pl", show="inputs")
    assert "męska (…łem) 0,7; żeńska (…łam) 0,3" in text and "|---" not in text
    text = render("perplexity-trace", example="perplexity_exercise", lang="pl", show="inputs")
    assert "`start charge pick dock` bez wygładzania" in text and "`start dock` z add-1" in text
    assert "|---" not in text and "1,821" not in text and "3,078" not in text


def test_exercise_answers_in_full_blocks():
    assert "`dock` 0,6" in render("ngram-table", example="bigram_exercise", lang="pl")
    assert "`pick` 0,9" in render("temperature-table", example="temperature_exercise", lang="pl")
    assert "≈ 1,821" in render("perplexity-trace", example="perplexity_exercise", lang="pl")
    text = render("verdict-table", example="verdict_exercise", lang="en")
    assert text.count("`contradicted`") == 2 and "`unverifiable`" in text
    assert "(length 4)" in render("copy-trace", example="copy_exercise", lang="en")


@pytest.mark.parametrize(
    ("line", "refused"),
    [
        ("ngram-table example=bigram_exercise lang=pl", True),
        ("ngram-table example=bigram_exercise lang=pl show=inputs", False),
        ("ngram-table example=bigram_worked lang=pl", False),
        ("temperature-table example=temperature_exercise lang=en", True),
        ("temperature-table example=forms_exercise lang=pl", True),
        ("temperature-table example=forms_exercise lang=pl show=inputs", False),
        ("perplexity-trace example=perplexity_exercise lang=pl", True),
        ("verdict-table example=verdict_exercise lang=en", True),
        ("copy-trace example=copy_exercise lang=pl", True),
        ("copy-trace example=copy_exercise lang=pl show=inputs", False),
    ],
)
def test_exercise_answers_are_refused_in_lessons(tmp_path: Path, line, refused):
    lesson = tmp_path / "modules" / "09_x" / "01_y"
    lesson.mkdir(parents=True)
    page = lesson / "README.md"
    page.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    assert bool(process_file(page, check=False, repo_root=tmp_path)) == refused


@pytest.mark.parametrize(
    ("kind", "params"),
    [
        ("ngram-table", {"example": "nope", "lang": "pl"}),
        ("ngram-table", {"example": "copy_worked", "lang": "pl"}),
        ("verdict-table", {"example": "verdict_worked", "lang": "de"}),
        ("copy-trace", {"example": "copy_worked", "lang": "pl", "show": "some"}),
    ],
)
def test_bad_blocks_are_refused(kind, params):
    with pytest.raises(BlockError):
        render_block(kind, params)
