"""The leak check: Part A answers must not appear in lesson files."""

import json
from pathlib import Path

import pytest

from introai.authoring.leaks import (
    check,
    find_leaks,
    lesson_texts,
    main,
    occurrences,
    part_a_answers,
    searched,
)

REPO = Path(__file__).resolve().parents[1]
LESSON = "99_fake/01_lesson"

STARTER = """\
F1: float | None = None
SCORE: float | None = None
WHOLE: int | None = None
SMALL: int | None = None
VERDICTS: tuple | None = None
SIZES: dict = {"A": None, "B": None}
ROWS: list = [None] * 3
EMPTY: list = []
END_OF_WORD = "</w>"


def f():
    raise NotImplementedError("TODO")
"""

SOLUTION = """\
F1: float | None = 0.667
SCORE: float | None = -0.25
WHOLE: int | None = 6620
SMALL: int | None = 99
VERDICTS: tuple | None = ("consistent", "contradicted", "unverifiable")
SIZES: dict = {"A": 0.135, "B": 2}
ROWS: list = [0.25, 0.5, 0.75]
EMPTY: list = [1]
END_OF_WORD = "</w>"
"""


def notebook(*sources, output=""):
    outputs = [{"output_type": "stream", "name": "stdout", "text": [output]}] if output else []
    cells = [
        {"cell_type": "code", "id": f"c{i}", "metadata": {}, "source": [s],
         "execution_count": None, "outputs": outputs}
        for i, s in enumerate(sources)
    ]  # fmt: skip
    return json.dumps({"cells": cells, "metadata": {}, "nbformat": 4, "nbformat_minor": 5})


def make_repo(root: Path, files: dict[str, str], solution: str = SOLUTION) -> Path:
    lesson = root / "modules" / LESSON
    lesson.mkdir(parents=True)
    (lesson / "task.py").write_text(STARTER)
    (lesson / "test_task.py").write_text("def test_x():\n    pass\n")
    (lesson / "README.md").write_text("# Lesson\n")
    (lesson / "README.pl.md").write_text("# Lekcja\n")
    for name, text in files.items():
        (lesson / name).write_text(text)
    solved = root / "solutions" / LESSON
    solved.mkdir(parents=True)
    (solved / "task.py").write_text(solution)
    return root


def found(root: Path) -> list[tuple[str, str, int]]:
    return [(leak.answer, leak.file, leak.line) for leak in find_leaks(root)]


def matches(value, text: str) -> bool:
    return bool(occurrences(value, text))


def test_answers_come_from_the_starter_and_the_solution(tmp_path):
    root = make_repo(tmp_path, {})
    answers = part_a_answers(root / "modules" / LESSON / "task.py",
                             root / "solutions" / LESSON / "task.py")  # fmt: skip
    assert answers == {
        "F1": 0.667, "SCORE": -0.25, "WHOLE": 6620, "SMALL": 99,
        "VERDICTS": ("consistent", "contradicted", "unverifiable"),
        "SIZES": {"A": 0.135, "B": 2}, "ROWS": [0.25, 0.5, 0.75],
    }  # fmt: skip
    # a container placeholder counts when every leaf is None; an empty one does not


def test_non_literal_answer_is_reported(tmp_path):
    solution = "raise SystemExit('the solution must never be run')\nF1 = 1 / 3\n"
    root = make_repo(tmp_path, {}, solution=solution)
    with pytest.raises(ValueError, match="F1"):
        part_a_answers(root / "modules" / LESSON / "task.py",
                       root / "solutions" / LESSON / "task.py")  # fmt: skip


def test_number_forms():
    assert matches(0.667, "F1 = 0.667 here") and matches(0.667, "F1 ≈ 0,667.")
    assert matches(0.667, "≈ 0.667") and matches(0.667, "0.6670")
    assert matches(0.667, "0,6667") and matches(2.571, "2.5714") and matches(0.667, "66.7%")
    assert matches(0.421, "[0.053,0.421]")
    assert not matches(0.667, "10.667") and not matches(0.667, "0.67")
    assert not searched(-0.2) and not searched(0.3) and not searched(1.5)
    assert matches(-0.25, "wynik −0,25") and matches(-0.25, "score -0.25")
    assert not matches(-0.25, "score 0.25")
    for text in ("6620", "6,620", "6 620", "6\u00a0620", "6\u202f620"):
        assert matches(6620, f"took {text} checks"), text
    assert not matches(6620, "66200")
    assert not searched(99) and not searched(True) and not searched(None)
    assert searched(-150.0) and matches(-150.0, "reward −150")


def test_sequence_separators():
    verdicts = ("consistent", "contradicted", "unverifiable")
    assert matches(verdicts, "| `consistent`, `contradicted` | `unverifiable` |")
    assert not matches(verdicts, "consistent, unverifiable, contradicted")
    merges = (("c", "k"), ("o", "ck"))
    assert matches(merges, "rules (`c`, `k`), (`o`, `ck`) then")
    assert not searched(["g", "d"]) and not searched((1.0, 0.0, 0.0))
    assert not searched({"a", "b", "c"}) and not searched("ramp")
    assert matches({"A": 0.125, "B": 3}, "sizes 0,125; 3")
    # a specific number inside a sequence answer is found on its own too
    assert matches({"A": 0.125, "B": 3}, "the first is 0.125") and matches([0.25, 0.5], "0,25")


def test_notebook_sources_are_searched_and_outputs_are_not(tmp_path):
    nb = notebook("x = 1\n", "# F1 is 0.667\n", output="0.667 and -0.25\n")
    root = make_repo(tmp_path, {"experiments.ipynb": nb})
    texts = lesson_texts(root / "modules" / LESSON)
    assert "0.667" in texts["experiments.ipynb"] and "-0.25" not in texts["experiments.ipynb"]
    assert found(root) == [("F1", "experiments.ipynb", 2)]


def test_every_lesson_file_is_searched(tmp_path):
    root = make_repo(tmp_path, {
        "README.md": "# Lesson\n\nThe answer is 0.667.\n",
        "README.pl.md": "# Lekcja\n\nWynik: 6 620 sprawdzeń.\n",
        "test_task.py": "def test_x():\n    assert f() == -0.25\n",
    })  # fmt: skip
    assert sorted(found(root)) == [
        ("F1", "README.md", 3), ("SCORE", "test_task.py", 2), ("WHOLE", "README.pl.md", 3),
    ]  # fmt: skip


def allowlist(path: Path, *entries: tuple[str, list[str], str]) -> Path:
    lines = []
    for answer, files, reason in entries:
        lines += ["[[allowed]]", f'lesson = "{LESSON}"', f'answer = "{answer}"',
                  f"files = {json.dumps(files)}", f"reason = {json.dumps(reason)}", ""]  # fmt: skip
    path.write_text("\n".join(lines))
    return path


def test_allowlist_is_exact(tmp_path):
    root = make_repo(tmp_path, {"README.md": "0.667\n", "test_task.py": "x = 0.667\n"})
    listed = allowlist(tmp_path / "allow.toml", ("F1", ["README.md"], "a different quantity"))
    problems = check(root, listed)
    assert len(problems) == 1
    assert problems[0].startswith(f"modules/{LESSON}/test_task.py:1: F1 appears")


def test_stale_allowlist_entry(tmp_path):
    root = make_repo(tmp_path, {})
    listed = allowlist(tmp_path / "allow.toml", ("F1", ["README.md"], "a different quantity"))
    assert check(root, listed) == [f"stale allowlist entry: {LESSON} F1 README.md"]


def test_empty_reason_is_a_problem(tmp_path):
    root = make_repo(tmp_path, {"README.md": "0.667\n"})
    listed = allowlist(tmp_path / "allow.toml", ("F1", ["README.md"], " "))
    assert check(root, listed) == [f"allowlist entry without a reason: {LESSON} F1"]


def test_main_reports_a_non_literal_answer(tmp_path, capsys):
    root = make_repo(tmp_path, {}, solution="F1 = 1 / 3\n")
    empty = allowlist(tmp_path / "empty.toml")
    assert main(["--repo-root", str(root), "--allowlist", str(empty)]) == 1
    out = capsys.readouterr().out
    assert "F1" in out and "not a literal" in out and "Traceback" not in out


def test_main_exit_codes(tmp_path, capsys):
    clean = make_repo(tmp_path / "clean", {})
    empty = allowlist(tmp_path / "empty.toml")
    assert main(["--repo-root", str(clean), "--allowlist", str(empty)]) == 0
    assert "leak check: 1 lesson(s), 0 problem(s)" in capsys.readouterr().out
    leaky = make_repo(tmp_path / "leaky", {"README.md": "0.667\n"})
    assert main(["--repo-root", str(leaky), "--allowlist", str(empty)]) == 1
    assert "F1 appears" in capsys.readouterr().out
    assert main(["--repo-root", str(clean), "--allowlist", str(empty), "--verbose"]) == 0
    assert "SMALL" in capsys.readouterr().out  # not searched, listed with --verbose


def test_repository_is_clean():
    assert check(REPO, REPO / "tools" / "leak_allowlist.toml") == []
