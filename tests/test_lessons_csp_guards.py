"""Regression guards for the CSP lessons' tests: what a student sees when something fails."""

import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MODULE = "03_games_and_csp"


def run_lesson(root: Path, lesson: str, task_source: str) -> str:
    """Run one lesson's tests on the given task.py in a minimal repository; return the output."""
    target = root / "modules" / MODULE / lesson
    target.mkdir(parents=True)
    shutil.copy(REPO / "modules" / MODULE / lesson / "test_task.py", target / "test_task.py")
    (target / "task.py").write_text(task_source)
    shutil.copytree(REPO / "data", root / "data")
    (root / "pyproject.toml").write_text(
        '[tool.pytest.ini_options]\naddopts = ["--import-mode=importlib"]\n'
    )
    (root / "conftest.py").write_text('pytest_plugins = ["introai.testing.plugin"]\n')
    result = subprocess.run(
        [sys.executable, "-m", "pytest", str(target), "-p", "no:cacheprovider"],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=300,
    )
    return result.stdout + result.stderr


def solution(lesson: str) -> str:
    return (REPO / "solutions" / MODULE / lesson / "task.py").read_text()


def test_lesson_3_4_starter_failures_are_not_chained(tmp_path):
    starter = (REPO / "modules" / MODULE / "04_csp_modelling" / "task.py").read_text()
    output = run_lesson(tmp_path, "04_csp_modelling", starter)
    assert "delivery_csp is not written yet" in output
    assert "During handling of the above exception" not in output


def test_lesson_3_5_part_a_feedback_does_not_count_the_right_choice(tmp_path):
    source = solution("05_backtracking")
    wrong = source.replace('MRV_CHOICE: str | None = "LD"', 'MRV_CHOICE: str | None = "LU"')
    start = wrong.index("DOMAINS_AFTER_FC")
    end = wrong.index("}\n", start) + 2
    wrong = (
        wrong[:start]
        + 'DOMAINS_AFTER_FC: dict[str, set[str]] | None = {"PK": {"red"}, "PD": {"green"}}\n'
        + wrong[end:]
    )
    assert wrong != source
    output = run_lesson(tmp_path, "05_backtracking", wrong)
    section = output.split("test_part_a_domains_after_fc", 1)[1].split("\n___", 1)[0]
    section = section.split("\n===", 1)[0]
    assert "MRV_CHOICE first" in section
    assert "4" not in section.replace("_fc", "")


def test_lesson_3_5_no_solution_message_has_a_hint(tmp_path):
    source = solution("05_backtracking")
    start = source.index("def backtracking_search")
    plain = (
        source[:start]
        + '''def backtracking_search(csp: CSP) -> dict | None:
    """Plain backtracking: no heuristics, no forward checking."""

    def backtrack(assignment):
        if len(assignment) == len(csp.variables):
            return dict(assignment)
        var = next(v for v in csp.variables if v not in assignment)
        for value in csp.domains[var]:
            if csp.consistent(var, value, assignment):
                assignment[var] = value
                result = backtrack(assignment)
                if result is not None:
                    return result
                del assignment[var]
        return None

    return backtrack({})
'''
    )
    output = run_lesson(tmp_path, "05_backtracking", plain)
    section = output.split("test_backtracking_reports_no_solution[day_overbooked]", 1)[1]
    section = section.split("\n___", 1)[0].split("\n===", 1)[0]
    assert "constraint checks" in section
    assert "forward checking" in section
