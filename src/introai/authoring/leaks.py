"""Find Part A answers in the files a student reads before solving Part A.

A lesson's Part A answers are the UPPERCASE module-level names whose value in the starter
``task.py`` is ``None`` or a container of ``None`` only (``{"A": None, …}``,
``[None] * 8``), with the values the solution gives them. They are read with
``ast.literal_eval``, so no solution code ever runs.

The check searches ``README.md``, ``README.pl.md``, ``task.py``, ``test_task.py`` and the
cell sources of the notebooks (outputs are never stored, so never read). Worked examples
are searched through the generated blocks in the READMEs.

Only values specific enough to mean something are searched, because ordinary numbers such
as 0.3 or 1.5 occur in the course for other reasons:

- a float that keeps at least two decimal digits when rounded to three (0.667, 0.25). It
  is compared by value with every decimal number in the text, written with a point or a
  comma, with either minus sign, with more digits (0.6667) or as a percentage (66.7%);
- an integer of at least 100, also with thousands separators (6,620; 6 620);
- a sequence (a list, tuple or the values of a dict) of at least three strings or six
  characters, or one that contains a searched number, as its items in order, separated
  by a few characters that are not letters, digits or points. A searched number inside a
  sequence is also looked for on its own.

Not searched: booleans, sets, single strings, small integers, floats with one decimal
digit, and sequences of such values; a sequence written as prose ("3 and 8") or as a
numbered list is not recognised either. These answers are protected by the lesson tests
(``pytrace=False``) and by review; ``--verbose`` lists them per lesson.

Coincidences that are not leaks, e.g. a different quantity with the same value, go into an
allowlist with a reason; entries that no longer match are problems too.

Run ``uv run python tools/leak_check.py``.
"""

from __future__ import annotations

import argparse
import ast
import json
import math
import re
import tomllib
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from introai.authoring.gate import discover_lessons

_FILES = ("README.md", "README.pl.md", "task.py", "test_task.py")
_SEPARATOR = r"[^\w.]{1,8}"
_DECIMAL = re.compile(r"(?<![\d.])([-−]?)(\d+)[.,](\d+)(\s?%)?")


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


def _literal(expr: ast.expr):
    """The value of a literal, or of a literal list or tuple times an integer."""
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Mult):
        return ast.literal_eval(expr.left) * ast.literal_eval(expr.right)
    return ast.literal_eval(expr)


def _placeholder(value: object) -> bool:
    """None, or a non-empty container whose leaves are all None."""
    if value is None:
        return True
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list | tuple):
        return bool(value) and all(_placeholder(v) for v in value)
    return False


def part_a_answers(starter: Path, solution: Path) -> dict[str, object]:
    """``{name: value}`` for every UPPERCASE name whose starter value is a placeholder.

    Values are read from the solution with ``ast.literal_eval``; a value that is not a
    literal raises a ValueError naming the constant.
    """
    in_starter = _assignments(starter)
    in_solution = _assignments(solution)
    answers = {}
    for name, value in in_starter.items():
        try:
            if value is None or not _placeholder(_literal(value)):
                continue
        except (ValueError, TypeError, SyntaxError):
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


def _specific(x: object) -> bool:
    if not _is_number(x):
        return False
    if _is_whole(x):
        return abs(x) >= 100
    digits = f"{x:.3f}".rstrip("0").split(".")[1]
    return len(digits) >= 2


def _signs(texts: set[str]) -> set[str]:
    return texts | {"−" + t[1:] for t in texts if t.startswith("-")}


def _forms(x: float) -> list[str]:
    """The ways the course writes the number x in a sequence (and a whole number alone)."""
    if _is_whole(x):
        n = int(x)
        texts = {str(n)}
        if abs(n) >= 1000:
            grouped = f"{n:,}"
            texts |= {grouped.replace(",", sep) for sep in (",", " ", "\u00a0", "\u202f")}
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


def _sequence_pattern(value: object) -> re.Pattern[str] | None:
    if not isinstance(value, list | tuple | dict):
        return None
    items = _flatten(value)
    if len(items) < 2 or any(not (isinstance(i, str) or _is_number(i)) for i in items):
        return None
    strings = all(isinstance(i, str) for i in items)
    if strings and len(items) < 3 and sum(len(i) for i in items) < 6:
        return None
    if not strings and not any(_specific(i) for i in items):
        return None
    parts = [rf"(?<!\w){re.escape(i)}(?!\w)" if isinstance(i, str) else _number(i) for i in items]
    return re.compile(_SEPARATOR.join(parts))


def _numbers(value: object) -> list[float]:
    """The specific numbers of an answer: the answer itself, or the items of a sequence."""
    items = _flatten(value) if isinstance(value, list | tuple | dict) else [value]
    return [x for x in items if _specific(x)]


def searched(value: object) -> bool:
    """Whether the check looks for ``value`` at all."""
    return bool(_numbers(value)) or _sequence_pattern(value) is not None


def _decimal_spans(x: float, text: str) -> list[tuple[int, int]]:
    target = round(x, 3)
    spans = []
    for match in _DECIMAL.finditer(text):
        sign, whole, fraction, percent = match.groups()
        y = float(f"{whole}.{fraction}") * (-1 if sign else 1)
        if percent:
            y /= 100
        if math.isclose(round(y, 3), target, abs_tol=1e-9):
            spans.append(match.span())
    return spans


def occurrences(value: object, text: str) -> list[tuple[int, int]]:
    """Where ``value`` appears in ``text``, as (start, end) spans; empty when not searched."""
    spans = []
    pattern = _sequence_pattern(value)
    if pattern is not None:
        spans += [m.span() for m in pattern.finditer(text)]
    for x in _numbers(value):
        if _is_whole(x):
            spans += [m.span() for m in re.finditer(_number(x), text)]
        else:
            spans += _decimal_spans(x, text)
    return sorted(set(spans))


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
                lines = sorted({text.count("\n", 0, a) + 1 for a, _ in occurrences(value, text)})
                rows = text.splitlines()
                for line in lines:
                    leaks.append(Leak(lesson, name, file, line, rows[line - 1].strip()[:120]))
    return leaks


def _not_searched(repo_root: Path) -> list[str]:
    out = []
    for lesson_dir in discover_lessons(repo_root):
        lesson = lesson_dir.relative_to(repo_root / "modules").as_posix()
        solution = repo_root / "solutions" / lesson / "task.py"
        if solution.exists() and (lesson_dir / "task.py").exists():
            answers = part_a_answers(lesson_dir / "task.py", solution)
            names = [name for name, value in answers.items() if not searched(value)]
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
    try:
        problems = check(args.repo_root, allowlist)
    except ValueError as error:
        print(f"leak check: {error}")
        return 1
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
