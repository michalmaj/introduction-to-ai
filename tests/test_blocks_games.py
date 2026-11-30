import pytest

from introai.authoring.blocks import BlockError, process_file, render_block

WORKED_BARE = """\
```mermaid
graph TD
    A["▲ A"] --> B["▼ B"]
    A --> C["▼ C"]
    A --> D["▼ D"]
    B --> B1(["B1: 4"])
    B --> B2(["B2: 9"])
    B --> B3(["B3: 6"])
    C --> C1(["C1: 2"])
    C --> C2(["C2: 7"])
    C --> C3(["C3: 1"])
    D --> D1(["D1: 5"])
    D --> D2(["D2: 3"])
    D --> D3(["D3: 8"])
```"""

WORKED_MINIMAX = """\
```mermaid
graph TD
    A["▲ A = 4"] ==> B["▼ B = 4"]
    A --> C["▼ C = 1"]
    A --> D["▼ D = 3"]
    B ==> B1(["B1: 4"])
    B --> B2(["B2: 9"])
    B --> B3(["B3: 6"])
    C --> C1(["C1: 2"])
    C --> C2(["C2: 7"])
    C --> C3(["C3: 1"])
    D --> D1(["D1: 5"])
    D --> D2(["D2: 3"])
    D --> D3(["D3: 8"])
```"""

WORKED_ALPHA_BETA = """\
```mermaid
graph TD
    A["▲ A = 4"] ==> B["▼ B = 4"]
    A --> C["▼ C ≤ 2"]
    A --> D["▼ D ≤ 3"]
    B ==> B1(["B1: 4"])
    B --> B2(["B2: 9"])
    B --> B3(["B3: 6"])
    C --> C1(["C1: 2"])
    C --> C2(["C2: 7"])
    C --> C3(["C3: 1"])
    D --> D1(["D1: 5"])
    D --> D2(["D2: 3"])
    D --> D3(["D3: 8"])
    classDef pruned stroke-dasharray: 5 4
    class C2,C3,D3 pruned
```"""

EVALUATION_DEPTH_ONE = """\
```mermaid
graph TD
    A["▲ A = 6"] --> B["▼ B: e = 5"]
    A --> C["▼ C: e = 2"]
    A ==> D["▼ D: e = 6"]
```"""

WORKED_TABLE_PL = """\
| Krok | Węzeł | α | β | v | Co się stało |
|---|---|---|---|---|---|
| 1 | B1 | −∞ | +∞ | 4 | liść |
| 2 | B2 | −∞ | 4 | 9 | liść |
| 3 | B3 | −∞ | 4 | 6 | liść |
| 4 | ▼ B | −∞ | 4 | 4 | zwraca 4 |
| 5 | C1 | 4 | +∞ | 2 | liść |
| 6 | ▼ C | 4 | 2 | 2 | odcięcie: v ≤ α, pominięte C2, C3 |
| 7 | D1 | 4 | +∞ | 5 | liść |
| 8 | D2 | 4 | 5 | 3 | liść |
| 9 | ▼ D | 4 | 3 | 3 | odcięcie: v ≤ α, pominięte D3 |
| 10 | ▲ A | 4 | +∞ | 4 | zwraca 4 |

Wartość korzenia: **4**, ruch: **B**. Pominięte liście: C2, C3, D3."""


def test_bare_game_tree():
    assert render_block("game-tree", {"example": "worked_tree"}) == WORKED_BARE


def test_game_tree_with_minimax_values():
    params = {"example": "worked_tree", "values": "minimax"}
    assert render_block("game-tree", params) == WORKED_MINIMAX


def test_game_tree_with_alpha_beta_pruning():
    params = {"example": "worked_tree", "values": "alpha-beta"}
    assert render_block("game-tree", params) == WORKED_ALPHA_BETA


def test_alpha_beta_tree_marks_bounds_of_max_nodes_and_pruned_subtrees():
    params = {"example": "alpha_beta_exercise", "values": "alpha-beta"}
    text = render_block("game-tree", params)
    assert 'F["▲ F ≥ 7"]' in text
    assert 'H["▲ H ≤ 4"]' in text
    assert 'J["▲ J"]' in text
    assert "class N,J,U,V pruned" in text


def test_game_tree_cut_off_at_a_depth_shows_the_evaluations():
    params = {"example": "evaluation_tree", "values": "minimax", "depth": "1"}
    assert render_block("game-tree", params) == EVALUATION_DEPTH_ONE


def test_alpha_beta_table_in_polish():
    params = {"example": "worked_tree", "lang": "pl"}
    assert render_block("alpha-beta-table", params) == WORKED_TABLE_PL


def test_alpha_beta_table_in_english():
    text = render_block("alpha-beta-table", {"example": "worked_tree", "lang": "en"})
    assert text.startswith("| Step | Node | α | β | v | What happened |\n|---|---|---|---|---|---|")
    assert "| 4 | ▼ B | −∞ | 4 | 4 | returns 4 |" in text
    assert "| 6 | ▼ C | 4 | 2 | 2 | cutoff: v ≤ α, skipped C2, C3 |" in text
    assert text.endswith("Root value: **4**, move: **B**. Pruned leaves: C2, C3, D3.")


def test_alpha_beta_table_on_equal_values():
    text = render_block("alpha-beta-table", {"example": "ties_tree", "lang": "en"})
    assert "cutoff: v ≤ α, skipped C2" in text
    assert text.endswith("Pruned leaves: C2.")


@pytest.mark.parametrize(
    "kind, params, message",
    [
        ("game-tree", {"example": "nope"}, "unknown example 'nope'"),
        ("game-tree", {"example": "worked_tree", "values": "max"}, "unknown values 'max'"),
        ("game-tree", {"example": "worked_tree", "depth": "1"}, "depth"),
        (
            "game-tree",
            {"example": "evaluation_tree", "values": "minimax", "depth": "x"},
            "depth",
        ),
        ("game-tree", {"example": "worked_tree", "values": "minimax", "depth": "1"}, "evaluat"),
        ("alpha-beta-table", {"example": "worked_tree", "lang": "de"}, "unknown lang 'de'"),
        ("alpha-beta-table", {"example": "nope", "lang": "pl"}, "unknown example 'nope'"),
    ],
)
def test_bad_game_blocks(kind, params, message):
    with pytest.raises(BlockError, match=message):
        render_block(kind, params)


@pytest.mark.parametrize(
    "marker, refused",
    [
        ("<!-- generated:game-tree example=minimax_exercise values=minimax -->", True),
        ("<!-- generated:game-tree example=alpha_beta_exercise values=alpha-beta -->", True),
        ("<!-- generated:alpha-beta-table example=alpha_beta_exercise lang=pl -->", True),
        ("<!-- generated:game-tree example=minimax_exercise -->", False),
        ("<!-- generated:game-tree example=worked_tree values=minimax -->", False),
    ],
)
def test_game_blocks_that_reveal_part_a_are_refused_in_lessons_only(tmp_path, marker, refused):
    lesson = tmp_path / "modules/03/01/README.pl.md"
    answers = tmp_path / "solutions/03/01/answers.pl.md"
    for page in (lesson, answers):
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(marker + "\n<!-- /generated -->\n")
    problems = process_file(lesson, check=False, repo_root=tmp_path)
    assert any("would reveal Part A answers" in p for p in problems) == refused
    assert process_file(answers, check=False, repo_root=tmp_path) == []


def test_cutoff_at_the_last_child_skips_nothing():
    pl = render_block("alpha-beta-table", {"example": "alpha_beta_exercise", "lang": "pl"})
    assert (
        "| 13 | ▼ C | 6 | 4 | 4 | odcięcie przy ostatnim dziecku (v ≤ α): nic do pominięcia |" in pl
    )
    en = render_block("alpha-beta-table", {"example": "alpha_beta_exercise", "lang": "en"})
    assert "| 13 | ▼ C | 6 | 4 | 4 | cutoff at the last child (v ≤ α): nothing to skip |" in en
    assert "| 17 | ▼ D | 6 | 2 | 2 | odcięcie: v ≤ α, pominięte J |" in pl


# --- Chance trees (lesson 3.7) -------------------------------------------------

CHANCE_BARE = """\
```mermaid
graph TD
    A["▲ A"] --> B(("B"))
    A --> C(("C"))
    B -->|0.5| D["▼ D"]
    B -->|0.5| E["▼ E"]
    C -->|0.25| F["▼ F"]
    C -->|0.75| G["▼ G"]
    D --> D1(["D1: 2"])
    D --> D2(["D2: 4"])
    E --> E1(["E1: 7"])
    E --> E2(["E2: 3"])
    F --> F1(["F1: 1"])
    F --> F2(["F2: 6"])
    G --> G1(["G1: 5"])
    G --> G2(["G2: 4"])
```"""

CHANCE_VALUES_PL = """\
```mermaid
graph TD
    A["▲ A = 3,25"] --> B(("B = 2,5"))
    A ==> C(("C = 3,25"))
    B -->|0,5| D["▼ D = 2"]
    B -->|0,5| E["▼ E = 3"]
    C -->|0,25| F["▼ F = 1"]
    C -->|0,75| G["▼ G = 4"]
    D --> D1(["D1: 2"])
    D --> D2(["D2: 4"])
    E --> E1(["E1: 7"])
    E --> E2(["E2: 3"])
    F ==> F1(["F1: 1"])
    F --> F2(["F2: 6"])
    G --> G1(["G1: 5"])
    G ==> G2(["G2: 4"])
```"""

SCALE_SQUARED = """\
```mermaid
graph TD
    A["▲ A = 34"] ==> B(("B = 34"))
    A --> C(("C = 30.5"))
    B -->|0.5| B1(["B1: 4"])
    B -->|0.5| B2(["B2: 64"])
    C -->|0.5| C1(["C1: 25"])
    C -->|0.5| C2(["C2: 36"])
```"""


def test_bare_chance_tree():
    assert render_block("game-tree", {"example": "worked_chance_tree"}) == CHANCE_BARE


def test_chance_tree_with_expectiminimax_values_in_polish():
    params = {"example": "worked_chance_tree", "values": "expectiminimax", "lang": "pl"}
    assert render_block("game-tree", params) == CHANCE_VALUES_PL


def test_chance_tree_values_in_english_use_a_point():
    params = {"example": "worked_chance_tree", "values": "expectiminimax"}
    out = render_block("game-tree", params)
    assert 'A["▲ A = 3.25"] --> B(("B = 2.5"))' in out
    assert "C -->|0.25| F" in out


def test_squared_leaves_change_the_choice():
    params = {"example": "scale_exercise", "values": "expectiminimax", "transform": "square"}
    assert render_block("game-tree", params) == SCALE_SQUARED
    plain = render_block("game-tree", {"example": "scale_exercise", "values": "expectiminimax"})
    assert 'A ==> C(("C = 5.5"))' in plain


# --- MCTS trees (lesson 3.8) ---------------------------------------------------

MCTS_WORKED = """\
```mermaid
graph TD
    A["▲ A 10"] --> B["▼ B 3/4"]
    A --> C["▼ C 1/3"]
    A --> D["▼ D 1/3"]
    B --> E["▲ E 0/1"]
    B --> F["▲ F 0/2"]
    C --> G["▲ G 1/1"]
    C --> H["▲ H 1/1"]
    D --> I["▲ I 1/1"]
    D --> J["▲ J 0/1"]
    E -.-> K(["K"])
    E -.-> L(["L"])
    F --> M(["M 1/1"])
    F -.-> N(["N"])
    G -.-> O(["O"])
    G -.-> P(["P"])
    H -.-> Q(["Q"])
    H -.-> R(["R"])
    I -.-> S(["S"])
    I -.-> T(["T"])
    J -.-> U(["U"])
    J -.-> V(["V"])
    classDef untried stroke-dasharray: 5 4
    class K,L,N,O,P,Q,R,S,T,U,V untried
```"""


def test_mcts_tree_shows_statistics_and_untried_moves():
    assert render_block("mcts-tree", {"example": "mcts_worked"}) == MCTS_WORKED


def test_mcts_tree_with_ucb_on_the_selection_path():
    out = render_block("mcts-tree", {"example": "mcts_worked", "show": "ucb"})
    lines = out.splitlines()
    assert '    A["▲ A 10"] ==>|1.82| B["▼ B 3/4"]' in lines
    assert '    A -->|1.57| C["▼ C 1/3"]' in lines
    assert '    A -->|1.57| D["▼ D 1/3"]' in lines
    assert '    B ==>|1.67| E["▲ E 0/1"]' in lines
    assert '    B -->|1.18| F["▲ F 0/2"]' in lines
    assert "    C --> G" in out and "|" not in out.split("    C --> G", 1)[1].split("\n", 1)[0]
    pl = render_block("mcts-tree", {"example": "mcts_worked", "show": "ucb", "lang": "pl"})
    assert '    A["▲ A 10"] ==>|1,82| B["▼ B 3/4"]' in pl.splitlines()


def test_mcts_tree_after_one_more_iteration_marks_what_changed():
    out = render_block("mcts-tree", {"example": "mcts_worked", "show": "after", "lang": "pl"})
    lines = out.splitlines()
    assert '    A["▲ A 11"] --> B["▼ B 3,5/5"]' in lines
    assert '    B --> E["▲ E 0,5/2"]' in lines
    assert '    E --> K(["K 0,5/1"])' in lines
    assert "    E -.-> L([\"L\"])" in lines
    assert "    class L,N,O,P,Q,R,S,T,U,V untried" in lines
    assert "    classDef changed stroke-width:3px,font-weight:bold" in lines
    assert "    class A,B,E,K changed" in lines


def test_mcts_exercise_hides_the_subtrees_it_does_not_give():
    out = render_block("mcts-tree", {"example": "mcts_exercise"})
    lines = out.splitlines()
    assert '    A["▲ A 16"] --> B["▼ B 6/8"]' in lines
    assert '    B -.- B_rest["⋯"]' in lines
    assert '    C -.- C_rest["⋯"]' in lines
    assert '    D --> I["▲ I 1/1"]' in lines
    assert "    I -.-> S([\"S\"])" in lines
    assert "E" not in out.replace("graph TD", "").replace("classDef", "")


@pytest.mark.parametrize(
    "kind, params, message",
    [
        ("game-tree", {"example": "worked_chance_tree", "values": "minimax"}, "expectiminimax"),
        ("game-tree", {"example": "worked_tree", "values": "expectiminimax"}, "chance"),
        ("game-tree", {"example": "worked_tree", "transform": "square"}, "transform"),
        ("game-tree", {"example": "scale_exercise", "transform": "cube"}, "transform"),
        ("game-tree", {"example": "worked_chance_tree", "lang": "de"}, "lang"),
        ("mcts-tree", {"example": "worked_tree"}, "unknown example"),
        ("mcts-tree", {"example": "mcts_worked", "show": "all"}, "show"),
        ("mcts-tree", {"example": "mcts_worked", "lang": "de"}, "lang"),
    ],
)
def test_bad_chance_and_mcts_blocks(kind, params, message):
    with pytest.raises(BlockError, match=message):
        render_block(kind, params)


@pytest.mark.parametrize(
    "marker, refused",
    [
        ("<!-- generated:game-tree example=expectimax_exercise values=expectiminimax -->", True),
        ("<!-- generated:game-tree example=scale_exercise transform=square -->", True),
        ("<!-- generated:game-tree example=scale_exercise values=expectiminimax -->", True),
        ("<!-- generated:mcts-tree example=mcts_exercise show=ucb -->", True),
        ("<!-- generated:mcts-tree example=mcts_exercise show=after -->", True),
        ("<!-- generated:game-tree example=expectimax_exercise -->", False),
        ("<!-- generated:mcts-tree example=mcts_exercise -->", False),
        ("<!-- generated:mcts-tree example=mcts_worked show=after -->", False),
    ],
)
def test_chance_and_mcts_blocks_that_reveal_part_a_are_refused(tmp_path, marker, refused):
    lesson = tmp_path / "modules/03/07/README.pl.md"
    answers = tmp_path / "solutions/03/07/answers.pl.md"
    for page in (lesson, answers):
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(marker + "\n<!-- /generated -->\n")
    problems = process_file(lesson, check=False, repo_root=tmp_path)
    assert any("would reveal Part A answers" in p for p in problems) == refused
    assert process_file(answers, check=False, repo_root=tmp_path) == []
