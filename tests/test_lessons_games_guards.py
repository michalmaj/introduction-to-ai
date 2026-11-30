"""Regression guards for the optional game lessons: what a student sees when something fails."""

import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MODULE = "03_games_and_csp"


def run_lesson(root: Path, lesson: str, task_source: str, *selectors: str) -> str:
    """Run one lesson's tests on the given task.py in a minimal repository; return the output."""
    target = root / "modules" / MODULE / lesson
    target.mkdir(parents=True)
    shutil.copy(REPO / "modules" / MODULE / lesson / "test_task.py", target / "test_task.py")
    (target / "task.py").write_text(task_source)
    (root / "pyproject.toml").write_text(
        '[tool.pytest.ini_options]\naddopts = ["--import-mode=importlib"]\n'
    )
    (root / "conftest.py").write_text('pytest_plugins = ["introai.testing.plugin"]\n')
    paths = [f"{target}/test_task.py::{s}" for s in selectors] or [str(target)]
    result = subprocess.run(
        [sys.executable, "-m", "pytest", *paths, "-p", "no:cacheprovider"],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=300,
    )
    return result.stdout + result.stderr


def solutions(lesson: str, name: str = "task.py") -> str:
    return (REPO / "solutions" / MODULE / lesson / name).read_text()


def section(output: str, test: str) -> str:
    """The failure report of one test."""
    part = output.split(f"_ {test} _", 1)[1]
    return part.split("\n___", 1)[0].split("\n===", 1)[0]


def test_lesson_3_7_value_errors_mention_a_table_kept_between_calls(tmp_path):
    source = solutions("07_expectimax", "mutants/table_shared_between_calls.py")
    output = run_lesson(
        tmp_path, "07_expectimax", source, "test_values_on_chance_trees[worked_chance_tree]"
    )
    report = section(output, "test_values_on_chance_trees[worked_chance_tree]")
    assert "test_table_is_new_for_every_call" in report


def test_lesson_3_8_stats_after_points_to_the_path_first(tmp_path):
    source = solutions("08_mcts")
    start = source.index("SELECTED_PATH: list[str] | None")
    end = source.index("# ----", start)
    wrong = (
        source[:start]
        + 'SELECTED_PATH: list[str] | None = ["A", "D", "J"]\n\n'
        + "STATS_AFTER: dict[str, tuple[float, int]] | None = {\n"
        + '    "B": (6, 8), "C": (2, 5), "D": (2, 4), "I": (1, 1), "J": (0, 2), "U": (1, 1),\n'
        + "}\n\n\n"
        + source[end:]
    )
    output = run_lesson(tmp_path, "08_mcts", wrong, "test_part_a_stats_after")
    report = section(output, "test_part_a_stats_after")
    assert "fix SELECTED_PATH first" in report
