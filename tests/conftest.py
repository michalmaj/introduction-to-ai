"""Shared test setup: headless, isolated matplotlib that cleans up after itself."""

import atexit
import os
import shutil
import subprocess
import sys
import tempfile

_MPL_DIR = tempfile.mkdtemp(prefix="introai-mpl-")
atexit.register(shutil.rmtree, _MPL_DIR, ignore_errors=True)
os.environ["MPLBACKEND"] = "Agg"
os.environ["MPLCONFIGDIR"] = _MPL_DIR

from pathlib import Path  # noqa: E402

import pytest  # noqa: E402

_FAKE_FILES = {
    "pyproject.toml": (
        '[tool.pytest.ini_options]\ntestpaths = ["tests"]\naddopts = ["--import-mode=importlib"]\n'
    ),
    "tests/test_course_tools.py": "def test_tools_work():\n    assert True\n",
    "conftest.py": 'pytest_plugins = ["introai.testing.plugin"]\n',
    "modules/99_fake/01_add/test_task.py": (
        "def test_add(impl):\n"
        "    assert impl.add(2, 3) == 5\n\n\n"
        "def test_add_negative(impl):\n"
        "    assert impl.add(-1, -1) == -2\n"
    ),
    "modules/99_fake/01_add/task.py": (
        "def add(a, b):\n    raise NotImplementedError('TODO: implement add')\n"
    ),
    "solutions/99_fake/01_add/task.py": "def add(a, b):\n    return a + b\n",
    "solutions/99_fake/01_add/mutants/off_by_one.py": (
        '"""Adds one too many."""\n\n'
        'CAUGHT_BY = ("test_add", "test_add_negative")\n\n\n'
        "def add(a, b):\n    return a + b + 1\n"
    ),
    "solutions/99_fake/01_add/mutants/abs_bug.py": (
        '"""Ignores signs."""\n\n'
        'CAUGHT_BY = ("test_add_negative",)\n\n\n'
        "def add(a, b):\n    return abs(a) + abs(b)\n"
    ),
    "solutions/99_fake/01_add/alternatives/sum_list.py": (
        "def add(a, b):\n    return sum([a, b])\n"
    ),
}


@pytest.fixture
def fake_repo(tmp_path: Path) -> Path:
    """A tiny course repository with one lesson, its solution, mutants and an alternative."""
    for relative, content in _FAKE_FILES.items():
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    return tmp_path


REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def run_lesson(tmp_path):
    """Run a lesson's real test_task.py on a given task.py source; return pytest's output.

    The lesson (e.g. ``"05_knowledge_and_logic/01_propositional_logic"``) is copied into a
    minimal repository with the course's pytest plugin, so the output is what a student
    sees. Selectors are test names; none runs the whole file.
    """
    runs = iter(range(1_000))

    def run(lesson: str, task_source: str, *selectors: str) -> str:
        root = tmp_path / f"repo{next(runs)}"
        target = root / "modules" / lesson
        target.mkdir(parents=True)
        shutil.copy(REPO / "modules" / lesson / "test_task.py", target / "test_task.py")
        (target / "task.py").write_text(task_source, encoding="utf-8")
        (root / "pyproject.toml").write_text(
            '[tool.pytest.ini_options]\naddopts = ["--import-mode=importlib"]\n'
        )
        (root / "conftest.py").write_text('pytest_plugins = ["introai.testing.plugin"]\n')
        shutil.copytree(REPO / "data", root / "data")  # 1.6 MB; a link needs a privilege on Windows
        paths = [f"{target}/test_task.py::{s}" for s in selectors] or [f"{target}/test_task.py"]
        result = subprocess.run(
            [sys.executable, "-m", "pytest", *paths, "-p", "no:cacheprovider"],
            cwd=root, capture_output=True, text=True, timeout=600,
        )  # fmt: skip
        return result.stdout + result.stderr

    return run
