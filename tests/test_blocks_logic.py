from pathlib import Path

import pytest

from introai.authoring.blocks import BlockError, process_file, render_block


def render(kind, **params):
    return render_block(kind, params)


TRUTH_TABLE_WORKED_PL = """\
Baza wiedzy KB składa się ze zdań: P ⇒ Q; Q ∨ R; ¬R. Pytania: Q; P; Q ∧ ¬R.

| P | Q | R | P ⇒ Q | Q ∨ R | ¬R | KB |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 0 | 1 | 0 |
| 0 | 0 | 1 | 1 | 1 | 0 | 0 |
| **0** | **1** | **0** | **1** | **1** | **1** | **1** |
| 0 | 1 | 1 | 1 | 1 | 0 | 0 |
| 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| 1 | 0 | 1 | 0 | 1 | 0 | 0 |
| **1** | **1** | **0** | **1** | **1** | **1** | **1** |
| 1 | 1 | 1 | 1 | 1 | 0 | 0 |

Modele KB (pogrubione wiersze, symbole w kolejności P Q R): 010, 110.

| Model KB | Q | P | Q ∧ ¬R |
|---|---|---|---|
| 010 | 1 | 0 | 1 |
| 110 | 1 | 1 | 1 |
| Wynika z KB? | tak | nie | tak |"""


def test_truth_table_of_the_worked_example():
    assert render("truth-table", example="truth_table_worked", lang="pl") == TRUTH_TABLE_WORKED_PL


def test_truth_table_inputs_and_english():
    inputs = render("truth-table", example="truth_table_exercise", lang="en", show="inputs")
    assert inputs == (
        "The knowledge base KB consists of the sentences: P ∨ Q; P ⇒ R; ¬(Q ∧ R). "
        "Queries: Q ⇔ ¬P; R; ¬(P ∧ Q)."
    )
    full = render("truth-table", example="truth_table_exercise", lang="en")
    assert full.endswith("| Entailed by KB? | yes | no | yes |")


HALL_WORKED_EN = """\
A 3 × 3 hall. The robot visited (1, 1), (1, 2), (1, 3) and (2, 2), in this order.

| | 1 | 2 | 3 |
|---|---|---|---|
| 1 | dry | dry | damp |
| 2 | ? | damp | ? |
| 3 | | ? | |

The frontier cells (2, 1), (2, 3) and (3, 2) may each have water or not: 8 assignments.

| W21 | W23 | W32 | Agrees with the percepts? |
|---|---|---|---|
| 0 | 0 | 0 | no |
| 0 | 0 | 1 | no |
| **0** | **1** | **0** | **yes** |
| **0** | **1** | **1** | **yes** |
| 1 | 0 | 0 | no |
| 1 | 0 | 1 | no |
| 1 | 1 | 0 | no |
| 1 | 1 | 1 | no |

- safe (no water in any agreeing assignment): (2, 1)
- surely water: (2, 3)
- unknown: (3, 2)"""


def test_hall_models_of_the_worked_example():
    assert render("hall-models", example="hall_worked", lang="en") == HALL_WORKED_EN


def test_hall_models_counts_assignments_in_correct_polish():
    worked = render("hall-models", example="hall_worked", lang="pl")
    exercise = render("hall-models", example="hall_exercise", lang="pl")
    assert "może stać woda albo nie: 8 przypisań." in worked
    assert "może stać woda albo nie: 32 przypisania." in exercise


def test_hall_models_inputs_in_polish():
    inputs = render("hall-models", example="hall_exercise", lang="pl", show="inputs")
    assert inputs.startswith(
        "Hala 3 × 4. Robot odwiedził pola (1, 1), (1, 2), (2, 1), (2, 2) i (2, 3), "
        "w tej kolejności."
    )
    assert "| 1 | sucho | wilgotno | ? | |" in inputs
    assert "Zgodne" not in inputs and "W13" not in inputs


FC_WORKED_EN = """\
Rules:

1. a ⇒ c
2. b ∧ c ⇒ d
3. c ∧ e ⇒ f
4. d ⇒ f

Facts at the start: a, b.

| Step | Fact from the agenda | Counts that change | Rules fired | Agenda after the step |
|---|---|---|---|---|
| 1 | a | rule 1: 0 | 1 | b, c |
| 2 | b | rule 2: 1 | — | c |
| 3 | c | rule 2: 0, rule 3: 1 | 2 | d |
| 4 | d | rule 4: 0 | 4 | f |
| 5 | f | — | — | — |

Known facts, in order: a, b, c, d, f. Counts at the end: 0, 0, 1, 0."""


def test_fc_trace_of_the_worked_example():
    assert render("fc-trace", example="fc_worked", lang="en") == FC_WORKED_EN


def test_fc_trace_skips_known_facts_and_hides_the_exercise():
    full = render("fc-trace", example="fc_exercise", lang="pl")
    assert "| 8 | b | już znany, pomijamy | — | — |" in full
    inputs = render("fc-trace", example="fc_exercise", lang="pl", show="inputs")
    assert inputs.endswith("Fakty na początku: a, b.")
    assert "Krok" not in inputs


BC_WORKED_PL = """\
Reguły:

1. c ∧ d ⇒ g
2. e ⇒ g
3. a ⇒ c
4. b ⇒ d
5. f ⇒ e

Cel: g. Odpowiedzi użytkownika: a tak, b nie, f tak.

| Pytanie | Obserwacja | Łańcuch celów („dlaczego?”) | Odpowiedź |
|---|---|---|---|
| 1 | a | g → c | tak |
| 2 | b | g → d | nie |
| 3 | f | g → e | tak |

Cel g wynika z reguły 2. Dowód („jak?”):

```text
g: from e
  e: from f
    f: observed
```"""


def test_bc_trace_of_the_worked_example():
    assert render("bc-trace", example="bc_worked", lang="pl") == BC_WORKED_PL


def test_bc_trace_inputs():
    inputs = render("bc-trace", example="bc_exercise", lang="en", show="inputs")
    assert inputs.endswith("Goal: g. The user's answers: a yes, b no, c yes, h yes.")
    assert "Question" not in inputs and "observed" not in inputs


@pytest.mark.parametrize(
    "kind, params",
    [
        ("truth-table", {"example": "nope", "lang": "pl"}),
        ("truth-table", {"example": "fc_worked", "lang": "pl"}),
        ("hall-models", {"example": "hall_worked", "lang": "de"}),
        ("fc-trace", {"example": "bc_worked", "lang": "en"}),
        ("bc-trace", {"example": "bc_worked", "lang": "en", "show": "most"}),
    ],
)
def test_bad_blocks_are_refused(kind, params):
    with pytest.raises(BlockError):
        render_block(kind, params)


@pytest.mark.parametrize(
    "line, refused",
    [
        ("truth-table example=truth_table_exercise lang=pl", True),
        ("truth-table example=truth_table_exercise lang=pl show=inputs", False),
        ("hall-models example=hall_exercise lang=en", True),
        ("hall-models example=hall_worked lang=en", False),
        ("fc-trace example=fc_exercise lang=en", True),
        ("fc-trace example=fc_exercise lang=en show=inputs", False),
        ("bc-trace example=bc_exercise lang=pl", True),
        ("bc-trace example=bc_worked lang=pl", False),
    ],
)
def test_exercise_answers_are_refused_in_lessons(tmp_path: Path, line, refused):
    lesson = tmp_path / "modules" / "05_x" / "05_y"
    lesson.mkdir(parents=True)
    page = lesson / "README.md"
    page.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    assert bool(process_file(page, check=False, repo_root=tmp_path)) == refused
