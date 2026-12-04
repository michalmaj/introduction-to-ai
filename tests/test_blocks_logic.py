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


# --- lesson 5.4 and 5.5 -------------------------------------------------------------------

CNF_WORKED_PL = """\
Formuła: D11 ⇔ (W12 ∨ W21).

| Krok | Formuła po kroku |
|---|---|
| 1. usuń ⇔ | (D11 ⇒ (W12 ∨ W21)) ∧ ((W12 ∨ W21) ⇒ D11) |
| 2. usuń ⇒ | (¬D11 ∨ W12 ∨ W21) ∧ (¬(W12 ∨ W21) ∨ D11) |
| 3. przesuń ¬ do symboli | (¬D11 ∨ W12 ∨ W21) ∧ ((¬W12 ∧ ¬W21) ∨ D11) |
| 4. rozdziel ∨ względem ∧ | (¬D11 ∨ W12 ∨ W21) ∧ (¬W12 ∨ D11) ∧ (¬W21 ∨ D11) |

Klauzule (kolejność literałów w klauzuli nie ma znaczenia):

1. ¬D11 ∨ W12 ∨ W21
2. D11 ∨ ¬W12
3. D11 ∨ ¬W21"""


def test_cnf_steps_of_the_worked_example():
    assert render("cnf-steps", example="cnf_worked", lang="pl") == CNF_WORKED_PL


def test_cnf_steps_inputs_and_english():
    assert render("cnf-steps", example="cnf_exercise", lang="en", show="inputs") == (
        "The formula: (P ⇒ Q) ⇔ R."
    )
    full = render("cnf-steps", example="cnf_exercise", lang="en")
    assert "| 4. distribute ∨ over ∧ | (P ∨ R) ∧ (¬Q ∨ R) ∧ (¬R ∨ ¬P ∨ Q) |" in full
    assert full.endswith("1. P ∨ R\n2. ¬Q ∨ R\n3. ¬P ∨ Q ∨ ¬R")


RESOLUTION_WORKED_EN = """\
The knowledge base KB: ¬D11; D11 ⇔ (W12 ∨ W21). The query: ¬W21.

The clauses of KB ∧ ¬(¬W21) in CNF:

1. ¬D11
2. ¬D11 ∨ W12 ∨ W21
3. D11 ∨ ¬W12
4. D11 ∨ ¬W21
5. W21 (from the negated query)

| Clause | Resolvent of | Resolvent |
|---|---|---|
| 6 | 4 and 5 | D11 |
| 7 | 1 and 6 | □ |

The empty clause □ is a contradiction, so KB ⊨ ¬W21."""


def test_resolution_trace_of_the_worked_example():
    assert render("resolution-trace", example="resolution_worked", lang="en") == (
        RESOLUTION_WORKED_EN
    )


def test_resolution_trace_inputs_in_polish():
    inputs = render("resolution-trace", example="resolution_exercise", lang="pl", show="inputs")
    assert inputs.startswith("Baza wiedzy KB: ¬W11; ¬W22; D12; D12 ⇔ (W11 ∨ W13 ∨ W22);")
    assert inputs.endswith("12. D21 ∨ ¬W31\n13. ¬W13 (z zaprzeczenia pytania)")
    assert "□" not in inputs
    full = render("resolution-trace", example="resolution_exercise", lang="pl")
    assert full.endswith("Klauzula pusta □ to sprzeczność, więc KB ⊨ W13.")
    assert full.count("\n| 1") == 4  # steps 14–17


UNIFY_WORKED_PL_PAIR_3 = "\n".join(
    [
        "**3. Knows(John, x) i Knows(y, Mother(y))**",
        "",
        "| Porównanie | Co się dzieje | θ po porównaniu |",
        "|---|---|---|",
        "| Knows(John, x) i Knows(y, Mother(y)) "
        "| ten sam symbol Knows i tyle samo argumentów: porównujemy je po kolei | {} |",
        "| John i y | nowe wiązanie y/John | {y/John} |",
        "| x i Mother(y) | nowe wiązanie x/Mother(y) | {y/John, x/Mother(y)} |",
        "",
        "Najogólniejszy unifikator: {y/John, x/Mother(John)}. "
        "Oba wyrażenia przechodzą w Knows(John, Mother(John)).",
    ]
)


def test_unify_trace_of_the_worked_pairs():
    text = render("unify-trace", example="unify_worked", lang="pl")
    assert UNIFY_WORKED_PL_PAIR_3 in text
    assert text.endswith(
        "| x i Elizabeth | x ma już wartość John, więc porównujemy John i Elizabeth "
        "| {x/John} |\n"
        "| John i Elizabeth | różne symbole John i Elizabeth: porażka | — |\n\n"
        "Brak unifikatora."
    )


def test_unify_trace_reports_the_occurs_check_in_english():
    text = render("unify-trace", example="mgu_exercise", lang="en")
    assert (
        "| Zone(x) and y "
        "| y occurs in Zone(x), that is in Zone(y): failure (the occurs check) | — |" in text
    )
    inputs = render("unify-trace", example="mgu_exercise", lang="en", show="inputs")
    assert inputs.startswith("1. Stored(x, ColdRoom) and Stored(Milk, z)\n")
    assert inputs.endswith("6. Stored(x, y) and Stored(z, z)")


def test_show_explicit_keeps_the_operands_apart():
    from introai.authoring.logic_blocks import show_explicit
    from introai.logic.formula import parse

    assert show_explicit(parse("B => C")) == "B ⇒ C"
    assert show_explicit(parse("(A <=> B) => ~(C | B)")) == "(A ⇔ B) ⇒ ¬(C ∨ B)"
    assert show_explicit(parse("A & B | C")) == "(A ∧ B) ∨ C"


@pytest.mark.parametrize(
    "line, refused",
    [
        ("cnf-steps example=cnf_exercise lang=pl", True),
        ("cnf-steps example=cnf_exercise lang=pl show=inputs", False),
        ("cnf-steps example=cnf_worked lang=en", False),
        ("resolution-trace example=resolution_exercise lang=en", True),
        ("resolution-trace example=resolution_exercise lang=en show=inputs", False),
        ("unify-trace example=mgu_exercise lang=pl", True),
        ("unify-trace example=mgu_exercise lang=pl show=inputs", False),
        ("unify-trace example=unify_worked lang=pl", False),
    ],
)
def test_part_2_exercise_answers_are_refused_in_lessons(tmp_path: Path, line, refused):
    lesson = tmp_path / "modules" / "05_x" / "05_y"
    lesson.mkdir(parents=True)
    page = lesson / "README.md"
    page.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    assert bool(process_file(page, check=False, repo_root=tmp_path)) == refused


@pytest.mark.parametrize(
    "kind, params",
    [
        ("cnf-steps", {"example": "resolution_worked", "lang": "pl"}),
        ("resolution-trace", {"example": "cnf_worked", "lang": "pl"}),
        ("unify-trace", {"example": "unify_worked", "lang": "de"}),
    ],
)
def test_bad_part_2_blocks_are_refused(kind, params):
    with pytest.raises(BlockError):
        render_block(kind, params)
