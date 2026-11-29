import pytest

from introai.authoring.blocks import BlockError, process_file, render_block

AC3_WORKED_GRAPH = """\
```mermaid
graph LR
    X((X)) ---|"X #lt; Y"| Y((Y))
    Y ---|"Y #lt; Z"| Z((Z))
```"""

AC3_EXERCISE_GRAPH = """\
```mermaid
graph LR
    A((A)) ---|"A #lt; B"| B((B))
    B ---|"B #lt; C"| C((C))
    C ---|"C ≠ D"| D((D))
    A ---|"A + D = 5"| D
```"""

AC3_WORKED_PL = """\
| Krok | Łuk | Usunięte z X | Dziedzina X | Dopisane do kolejki |
|---|---|---|---|---|
| 1 | (X, Y) | 3 | {1, 2} | — |
| 2 | (Y, X) | 1 | {2, 3} | — |
| 3 | (Y, Z) | 3 | {2} | (X, Y) |
| 4 | (Z, Y) | 1, 2 | {3} | — |
| 5 | (X, Y) | 2 | {1} | — |

Kolejka jest pusta. Wynik: X {1}, Y {2}, Z {3}."""


def test_constraint_graph_labels_edges_with_constraint_names():
    assert render_block("constraint-graph", {"example": "ac3_worked"}) == AC3_WORKED_GRAPH
    assert render_block("constraint-graph", {"example": "ac3_exercise"}) == AC3_EXERCISE_GRAPH


def test_constraint_graph_of_the_map_has_no_labels():
    graph = render_block("constraint-graph", {"example": "map_3"})
    lines = graph.splitlines()
    assert lines[:3] == ["```mermaid", "graph LR", "    DS((DS)) --- LB((LB))"]
    assert len(lines) == 2 + 34 + 1 and "|" not in graph


def test_ac3_table_of_the_worked_example():
    assert render_block("ac3-table", {"example": "ac3_worked", "lang": "pl"}) == AC3_WORKED_PL
    en = render_block("ac3-table", {"example": "ac3_worked", "lang": "en"})
    assert en.splitlines()[0] == (
        "| Step | Arc | Removed from X | Domain of X | Added to the queue |"
    )
    assert en.endswith("The queue is empty. Result: X {1}, Y {2}, Z {3}.")


def test_ac3_table_on_the_map_reports_no_change():
    pl = render_block("ac3-table", {"example": "map_3", "lang": "pl"})
    assert "| 1 | (DS, LB) | — | 🟥🟩🟦 | — |" in pl
    assert pl.splitlines()[-1].startswith("Kolejka jest pusta. Wynik: DS 🟥🟩🟦")


def test_fc_table_of_the_worked_example():
    pl = render_block("fc-table", {"example": "map_3", "steps": "3", "lang": "pl"})
    lines = pl.splitlines()
    assert lines[0] == "| Województwo | Na starcie | WP = 🟥 | LD = 🟩 | KP = 🟦 |"
    assert lines[1] == "|---|---|---|---|---|"
    assert lines[2] == "| dolnośląskie (DS) | 🟥🟩🟦 | 🟩🟦 | 🟩🟦 | 🟩🟦 |"
    assert lines[3] == "| kujawsko-pomorskie (KP) | 🟥🟩🟦 | 🟩🟦 | 🟦 | **= 🟦** |"
    assert "| łódzkie (LD) | 🟥🟩🟦 | 🟩🟦 | **= 🟩** | **= 🟩** |" in lines
    assert "| wielkopolskie (WP) | 🟥🟩🟦 | **= 🟥** | **= 🟥** | **= 🟥** |" in lines
    assert lines[-1] == (
        "Wybory MRV: WP (3 wartości, 7 nieprzypisanych sąsiadów) → LD (2 wartości, "
        "5 nieprzypisanych sąsiadów) → KP (1 wartość, 3 nieprzypisanych sąsiadów)."
    )
    en = render_block("fc-table", {"example": "map_3", "steps": "3", "lang": "en"})
    assert en.splitlines()[0] == "| Voivodeship | Start | WP = 🟥 | LD = 🟩 | KP = 🟦 |"
    assert en.splitlines()[-1] == (
        "MRV choices: WP (3 values, 7 unassigned neighbours) → LD (2 values, "
        "5 unassigned neighbours) → KP (1 value, 3 unassigned neighbours)."
    )


def test_fc_table_starts_after_the_given_values():
    pl = render_block("fc-table", {"example": "fc_exercise", "steps": "1", "lang": "pl"})
    lines = pl.splitlines()
    assert lines[0] == "| Województwo | Na starcie | LD = 🟦 |"
    assert "| mazowieckie (MZ) | **= 🟥** | **= 🟥** |" in lines


def test_neighbour_table():
    pl = render_block("neighbour-table", {"example": "map_3", "lang": "pl"})
    lines = pl.splitlines()
    assert lines[:2] == ["| Województwo | Sąsiedzi |", "|---|---|"]
    assert lines[2] == "| dolnośląskie (DS) | lubuskie (LB), opolskie (OP), wielkopolskie (WP) |"
    assert len(lines) == 18
    en = render_block("neighbour-table", {"example": "map_4", "lang": "en"})
    assert en.splitlines()[0] == "| Voivodeship | Neighbours |"
    assert en.splitlines()[2] == pl.splitlines()[2]


@pytest.mark.parametrize(
    "kind, params, message",
    [
        ("constraint-graph", {"example": "nope"}, "unknown example 'nope'"),
        ("fc-table", {"example": "map_3", "steps": "x", "lang": "pl"}, "steps"),
        ("fc-table", {"example": "map_3", "steps": "0", "lang": "pl"}, "steps"),
        ("fc-table", {"example": "map_3", "steps": "17", "lang": "pl"}, "steps"),
        ("fc-table", {"example": "queens_8", "steps": "2", "lang": "pl"}, "map"),
        ("fc-table", {"example": "map_3", "steps": "2", "lang": "de"}, "unknown lang 'de'"),
        ("neighbour-table", {"example": "ac3_worked", "lang": "pl"}, "map"),
        ("ac3-table", {"example": "ac3_worked", "lang": "xx"}, "unknown lang 'xx'"),
    ],
)
def test_bad_csp_blocks(kind, params, message):
    with pytest.raises(BlockError, match=message):
        render_block(kind, params)


def test_fc_table_reports_a_wipeout():
    with pytest.raises(BlockError, match="wipeout"):
        render_block("fc-table", {"example": "map_3", "steps": "10", "lang": "pl"})


@pytest.mark.parametrize(
    "marker, refused",
    [
        ("<!-- generated:fc-table example=fc_exercise steps=1 lang=pl -->", True),
        ("<!-- generated:ac3-table example=ac3_exercise lang=pl -->", True),
        ("<!-- generated:constraint-graph example=ac3_exercise -->", False),
        ("<!-- generated:neighbour-table example=fc_exercise lang=pl -->", False),
        ("<!-- generated:ac3-table example=ac3_worked lang=pl -->", False),
    ],
)
def test_csp_blocks_that_reveal_part_a_are_refused_in_lessons_only(tmp_path, marker, refused):
    lesson = tmp_path / "modules/03/05/README.pl.md"
    answers = tmp_path / "solutions/03/05/answers.pl.md"
    for page in (lesson, answers):
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(marker + "\n<!-- /generated -->\n")
    problems = process_file(lesson, check=False, repo_root=tmp_path)
    assert any("would reveal Part A answers" in p for p in problems) == refused
    assert process_file(answers, check=False, repo_root=tmp_path) == []
