"""Find Part A answers in the files a student reads before solving Part A.

A lesson's Part A answers are the UPPERCASE module-level names that are ``None`` in its
starter ``task.py``, with the values the solution gives them. They are read with
``ast.literal_eval``, so no solution code ever runs.

The check searches ``README.md``, ``README.pl.md``, ``task.py``, ``test_task.py`` and the
cell sources of the notebooks (outputs are never stored, so never read). Worked examples
are searched through the generated blocks in the READMEs.

Only values specific enough to mean something are searched, because ordinary numbers such
as 0.3 or 1.5 occur in the course for other reasons:

- a float that keeps at least two decimal digits when rounded to three (0.667, 0.25), in
  both decimal notations and with either minus sign;
- an integer of at least 100, also with thousands separators;
- a sequence (a list, tuple or the values of a dict) of at least three strings or six
  characters, or one that contains a searched number, as its items in order.

Other answers are protected by the lesson tests (``pytrace=False``) and by review;
``--verbose`` lists them. Coincidences that are not leaks, e.g. a different quantity with
the same value, go into an allowlist with a reason; entries that no longer match are
problems too.

Run ``uv run python tools/leak_check.py``.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import tomllib
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from introai.authoring.gate import discover_lessons

_FILES = ("README.md", "README.pl.md", "task.py", "test_task.py")
_SEPARATOR = r"[^\w.]{1,8}"


@dataclass(frozen=True)
class Leak:
    """An answer found in a lesson file (``lesson`` is relative to ``modules/``)."""

    lesson: str
    answer: str
    file: str
    line: int
    text: str


# --- answers ---------------------------------------------------------------------------


def _assignments(path: Path) -> dict[str, ast.expr | None]:
    out: dict[str, ast.expr | None] = {}
    for node in ast.parse(Path(path).read_bytes()).body:
        if isinstance(node, ast.Assign):
            targets, value = node.targets, node.value
        elif isinstance(node, ast.AnnAssign):
            targets, value = [node.target], node.value
        else:
            continue
        for target in targets:
            if isinstance(target, ast.Name) and target.id.isupper():
                out[target.id] = value
    return out


def part_a_answers(starter: Path, solution: Path) -> dict[str, object]:
    """``{name: value}`` for every UPPERCASE name bound to None in the starter.

    Values are read from the solution with ``ast.literal_eval``; a value that is not a
    literal raises a ValueError naming the constant.
    """
    in_starter = _assignments(starter)
    in_solution = _assignments(solution)
    answers = {}
    for name, value in in_starter.items():
        if not (isinstance(value, ast.Constant) and value.value is None):
            continue
        if name not in in_solution or in_solution[name] is None:
            continue
        try:
            answers[name] = ast.literal_eval(in_solution[name])
        except ValueError:
            raise ValueError(f"{name} in {solution} is not a literal value") from None
    return answers


# --- what to search for ----------------------------------------------------------------


def _is_whole(x: object) -> bool:
    return isinstance(x, int) or (isinstance(x, float) and x.is_integer())


def _is_number(x: object) -> bool:
    return isinstance(x, int | float) and not isinstance(x, bool)


def _searched(x: object) -> bool:
    if not _is_number(x):
        return False
    if _is_whole(x):
        return abs(x) >= 100
    digits = f"{x:.3f}".rstrip("0").split(".")[1]
    return len(digits) >= 2


def _signs(texts: set[str]) -> set[str]:
    return texts | {"−" + t[1:] for t in texts if t.startswith("-")}


def _forms(x: float) -> list[str]:
    """Every way the course might write the number x."""
    if _is_whole(x):
        n = int(x)
        texts = {str(n)}
        if abs(n) >= 1000:
            grouped = f"{n:,}"
            texts |= {grouped, grouped.replace(",", " "), grouped.replace(",", " ")}
    else:
        text = f"{x:.3f}".rstrip("0").rstrip(".")
        texts = {text, text.replace(".", ",")}
    return sorted(_signs(texts), key=len, reverse=True)


def _number(x: float) -> str:
    alternatives = "|".join(re.escape(f) for f in _forms(x))
    return rf"(?<![\d.,])(?:{alternatives})(?!\d)"


def _flatten(value: object) -> list[object]:
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list | tuple):
        return [item for part in value for item in _flatten(part)]
    return [value]


def search_patterns(value: object) -> list[re.Pattern[str]]:
    """The patterns that find ``value`` in a text; empty when it is not searched."""
    if isinstance(value, list | tuple | dict):
        items = _flatten(value)
        if any(not (isinstance(i, str) or _is_number(i)) for i in items) or len(items) < 2:
            return []
        strings = all(isinstance(i, str) for i in items)
        if strings and len(items) < 3 and sum(len(i) for i in items) < 6:
            return []
        if not strings and not any(_searched(i) for i in items):
            return []
        parts = [
            rf"(?<!\w){re.escape(i)}(?!\w)" if isinstance(i, str) else _number(i) for i in items
        ]
        return [re.compile(_SEPARATOR.join(parts))]
    if _searched(value):
        return [re.compile(_number(value))]
    return []


# --- where to search -------------------------------------------------------------------


def lesson_texts(lesson_dir: Path) -> dict[str, str]:
    """``{file name: text}`` of the files a student reads; notebooks as cell sources."""
    lesson_dir = Path(lesson_dir)
    texts = {}
    for name in _FILES:
        path = lesson_dir / name
        if path.exists():
            texts[name] = path.read_text(encoding="utf-8")
    for path in sorted(lesson_dir.glob("experiments*.ipynb")):
        cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
        texts[path.name] = "\n".join("".join(c["source"]).rstrip("\n") for c in cells)
    return texts


def find_leaks(repo_root: Path) -> list[Leak]:
    """Every searched Part A answer found in the files of its own lesson."""
    repo_root = Path(repo_root)
    leaks = []
    for lesson_dir in discover_lessons(repo_root):
        lesson = lesson_dir.relative_to(repo_root / "modules").as_posix()
        solution = repo_root / "solutions" / lesson / "task.py"
        starter = lesson_dir / "task.py"
        if not (solution.exists() and starter.exists()):
            continue
        answers = part_a_answers(starter, solution)
        for file, text in lesson_texts(lesson_dir).items():
            for name, value in answers.items():
                for pattern in search_patterns(value):
                    for match in pattern.finditer(text):
                        line = text.count("\n", 0, match.start()) + 1
                        start = text.rfind("\n", 0, match.start()) + 1
                        end = text.find("\n", match.end())
                        snippet = text[start : end if end >= 0 else len(text)].strip()[:120]
                        leaks.append(Leak(lesson, name, file, line, snippet))
    return leaks


def _not_searched(repo_root: Path) -> list[str]:
    out = []
    for lesson_dir in discover_lessons(repo_root):
        lesson = lesson_dir.relative_to(repo_root / "modules").as_posix()
        solution = repo_root / "solutions" / lesson / "task.py"
        if solution.exists() and (lesson_dir / "task.py").exists():
            answers = part_a_answers(lesson_dir / "task.py", solution)
            names = [name for name, value in answers.items() if not search_patterns(value)]
            if names:
                out.append(f"{lesson}: not searched: {', '.join(names)}")
    return out


# --- the allowlist and the check -------------------------------------------------------


def check(repo_root: Path, allowlist: Path) -> list[str]:
    """Leaks not on the allowlist, stale allowlist entries and entries without a reason."""
    repo_root = Path(repo_root)
    entries = tomllib.loads(Path(allowlist).read_text(encoding="utf-8")).get("allowed", [])
    allowed: set[tuple[str, str, str]] = set()
    problems = []
    for entry in entries:
        if not str(entry.get("reason", "")).strip():
            problems.append(
                f"allowlist entry without a reason: {entry['lesson']} {entry['answer']}"
            )
        for file in entry["files"]:
            allowed.add((entry["lesson"], entry["answer"], file))
    leaks = find_leaks(repo_root)
    seen = {(leak.lesson, leak.answer, leak.file) for leak in leaks}
    for leak in leaks:
        if (leak.lesson, leak.answer, leak.file) not in allowed:
            problems.append(
                f"modules/{leak.lesson}/{leak.file}:{leak.line}: {leak.answer} appears: {leak.text}"
            )
    for lesson, answer, file in sorted(allowed - seen):
        problems.append(f"stale allowlist entry: {lesson} {answer} {file}")
    return problems


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Find Part A answers in lesson files.")
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--allowlist", type=Path, default=None)
    parser.add_argument("--verbose", action="store_true", help="list answers not searched")
    args = parser.parse_args(argv)
    allowlist = args.allowlist or args.repo_root / "tools" / "leak_allowlist.toml"
    problems = check(args.repo_root, allowlist)
    for problem in problems:
        print(problem)
    if args.verbose:
        for line in _not_searched(args.repo_root):
            print(line)
    lessons = sum(
        1
        for d in discover_lessons(args.repo_root)
        if (args.repo_root / "solutions" / d.relative_to(args.repo_root / "modules")).exists()
    )
    print(f"leak check: {lessons} lesson(s), {len(problems)} problem(s)")
    return 1 if problems else 0
