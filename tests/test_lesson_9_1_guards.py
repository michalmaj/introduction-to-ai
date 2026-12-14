"""Regression guards for lesson 9.1: what a student sees when perplexity mishandles a zero."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
LESSON = Path("09_modern_ai") / "01_language_models"


def run_lesson(root: Path, task_source: str, *selectors: str) -> str:
    """Run the lesson's tests on the given task.py in a minimal repository; return the output."""
    target = root / "modules" / LESSON
    target.mkdir(parents=True)
    shutil.copy(REPO / "modules" / LESSON / "test_task.py", target / "test_task.py")
    (target / "task.py").write_text(task_source)
    (root / "pyproject.toml").write_text(
        '[tool.pytest.ini_options]\naddopts = ["--import-mode=importlib"]\n'
    )
    (root / "conftest.py").write_text('pytest_plugins = ["introai.testing.plugin"]\n')
    paths = [f"{target}/test_task.py::{s}" for s in selectors]
    result = subprocess.run(
        [sys.executable, "-m", "pytest", *paths, "-p", "no:cacheprovider"],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=300,
    )
    return result.stdout + result.stderr


@pytest.mark.parametrize("mutant", ["log_of_zero", "zero_found_at_the_end"])
def test_a_zero_in_perplexity_gets_the_rule_as_a_hint(tmp_path, mutant):
    source = (REPO / "solutions" / LESSON / "mutants" / f"{mutant}.py").read_text()
    output = run_lesson(tmp_path, source, "test_perplexity_examples")
    assert "1 failed" in output
    assert "return math.inf at once" in output
    assert "Contexts are tuples" not in output
