"""Repository content checks: bilingual pairs, links and clean notebooks.

Rules (decision D-011):

- every Markdown file ``X.md`` (English) has a Polish pair ``X.pl.md`` and vice
  versa, except files in ``UNPAIRED_ALLOWED``;
- the first non-empty line is the language switch,
  ``**English** | [Polski](X.pl.md)`` or ``[English](X.md) | **Polski**``;
- both files of a pair have the same sequence of heading levels;
- relative links point to existing files;
- notebooks come in pairs ``X.ipynb`` / ``X.pl.ipynb`` with identical code cells
  and are committed without outputs;
- when the repository has a ``course.toml``, the header line of every lesson README
  (the first line after the title) names the lesson's kind and its prerequisites with
  their full titles, as in ``course.toml`` (:func:`check_lesson_headers`);
- every lesson with a ``task.py`` except the first one has a section on the limitations of
  its method: a heading (``##`` or ``###``) that starts with ``Ograniczenia`` /
  ``Limitations``, or ``## Własności i ograniczenia`` / ``## Properties and limitations``
  (:func:`check_limitations`);
- when the repository has a ``CHANGELOG.md``, its newest release heading
  (``## [X.Y.Z] - YYYY-MM-DD``) is the version in ``pyproject.toml``, ``CHANGELOG.pl.md``
  lists the same releases, and each README names that version in a line that links to the
  changelog of its language (:func:`check_version`).

Hidden directories (``.git``, ``.github``, ``.venv`` ...), ``decisions/`` and
``__pycache__`` are not checked.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import tomllib
from collections.abc import Iterator, Sequence
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

UNPAIRED_ALLOWED = frozenset({"LICENSE-CONTENT.md"})
_SKIPPED_DIRS = {"decisions", "__pycache__"}
_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_INLINE_CODE = re.compile(r"`[^`]*`")
_FENCE = re.compile(r"^\s*(```|~~~)")
_RELEASE_HEADING = re.compile(r"^## \[(\d+\.\d+\.\d+)\] - (\d{4}-\d{2}-\d{2})$")
_UNRELEASED = frozenset({"## [Unreleased]", "## [Niewydane]"})


def _files(repo_root: Path, suffix: str) -> Iterator[Path]:
    for directory, subdirs, files in os.walk(repo_root):
        subdirs[:] = sorted(d for d in subdirs if not d.startswith(".") and d not in _SKIPPED_DIRS)
        for name in sorted(files):
            if name.endswith(suffix):
                yield Path(directory) / name


def _pair(path: Path, suffix: str) -> tuple[Path, bool]:
    """Return the path of the other language version and whether ``path`` is Polish."""
    name = path.name
    polish_suffix = ".pl" + suffix
    if name.endswith(polish_suffix):
        return path.with_name(name[: -len(polish_suffix)] + suffix), True
    return path.with_name(name[: -len(suffix)] + polish_suffix), False


def _lines_outside_fences(text: str) -> Iterator[str]:
    in_fence = False
    for line in text.splitlines():
        if _FENCE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield line


def _heading_levels(text: str) -> list[int]:
    levels = []
    for line in _lines_outside_fences(text):
        match = re.match(r"^(#{1,6})\s", line)
        if match:
            levels.append(len(match.group(1)))
    return levels


def _first_nonempty_line(text: str) -> str:
    return next((line.strip() for line in text.splitlines() if line.strip()), "")


def _check_markdown(path: Path, repo_root: Path) -> list[str]:
    rel = path.relative_to(repo_root).as_posix()
    text = path.read_text(encoding="utf-8")
    problems: list[str] = []

    if path.name not in UNPAIRED_ALLOWED:
        pair, is_polish = _pair(path, ".md")
        if not pair.exists():
            language = "English" if is_polish else "Polish"
            problems.append(f"{rel}: missing {language} pair {pair.name}")
        else:
            expected = (
                f"[English]({pair.name}) | **Polski**"
                if is_polish
                else f"**English** | [Polski]({pair.name})"
            )
            if _first_nonempty_line(text) != expected:
                problems.append(f"{rel}: first line must be '{expected}'")
            if not is_polish:
                mine = _heading_levels(text)
                theirs = _heading_levels(pair.read_text(encoding="utf-8"))
                if mine != theirs:
                    problems.append(
                        f"{rel}: heading structure differs from {pair.name} "
                        f"(levels {mine} vs {theirs})"
                    )

    for line in _lines_outside_fences(text):
        for target in _LINK.findall(_INLINE_CODE.sub("", line)):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            file_part = unquote(target.split("#", 1)[0])
            if file_part and not (path.parent / file_part).exists():
                problems.append(f"{rel}: broken link '{target}'")
    return problems


def _cells(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8")).get("cells", [])


def _code_cells(path: Path) -> list[dict]:
    return [cell for cell in _cells(path) if cell.get("cell_type") == "code"]


def _first_difference(mine: list, theirs: list) -> int:
    """1-based index of the first differing element (or the first extra one)."""
    return next(
        (i for i, (a, b) in enumerate(zip(mine, theirs), start=1) if a != b),
        min(len(mine), len(theirs)) + 1,
    )


def _source(cell: dict) -> str:
    source = cell.get("source", "")
    return "".join(source) if isinstance(source, list) else source


def _check_notebook(path: Path, repo_root: Path) -> list[str]:
    rel = path.relative_to(repo_root).as_posix()
    problems: list[str] = []
    cells = _code_cells(path)
    for index, cell in enumerate(cells, start=1):
        if cell.get("outputs") or cell.get("execution_count") is not None:
            problems.append(
                f"{rel}: code cell {index} has outputs or an execution count; "
                "clear outputs before committing"
            )

    pair, is_polish = _pair(path, ".ipynb")
    if not pair.exists():
        language = "English" if is_polish else "Polish"
        problems.append(f"{rel}: missing {language} pair {pair.name}")
    elif not is_polish:
        my_types = [cell.get("cell_type") for cell in _cells(path)]
        their_types = [cell.get("cell_type") for cell in _cells(pair)]
        mine = [_source(cell) for cell in cells]
        theirs = [_source(cell) for cell in _code_cells(pair)]
        if my_types != their_types:
            first = _first_difference(my_types, their_types)
            problems.append(
                f"{rel}: cell structure differs from {pair.name} (first difference at cell {first})"
            )
        elif mine != theirs:
            first = _first_difference(mine, theirs)
            problems.append(
                f"{rel}: code cells differ from {pair.name} (first difference at code cell {first})"
            )
    return problems


_KIND = {"pl": {"core": "**Core**", "optional": "**Opcjonalna**"},
         "en": {"core": "**Core**", "optional": "**Optional**"}}  # fmt: skip
_LABEL = {"pl": ("Wymagania", "brak", " i "), "en": ("Prerequisites", "none", " and ")}


def _header_line(text: str) -> str:
    """The first non-empty line after the page title."""
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if line.startswith("# "):
            return next((rest for rest in lines[index + 1 :] if rest.strip()), "")
    return ""


_JOIN = r"(?:, and |, | i | oraz | and )"


def _expected_header(kind: str, requires: list[str], lang: str) -> str:
    """How the header should start, for messages."""
    label, nothing, last = _LABEL[lang]
    if not requires:
        names = nothing
    elif len(requires) == 1:
        names = requires[0]
    else:
        names = ", ".join(requires[:-1]) + last + requires[-1]
    return f"{_KIND[lang][kind]} · {label}: {names}"


def _header_pattern(kind: str, requires: list[str], lang: str) -> re.Pattern[str]:
    """The kind, the label and the prerequisites in order, joined by ", ", " i ", " oraz ",
    " and " or ", and", then " (" or "."."""
    label, nothing, _ = _LABEL[lang]
    names = _JOIN.join(re.escape(r) for r in requires) if requires else re.escape(nothing)
    return re.compile(rf"{re.escape(_KIND[lang][kind])} · {label}: {names}(?: \(|\.)")


def check_lesson_headers(repo_root: Path) -> list[str]:
    """Problems with the header lines of the lesson READMEs listed in ``course.toml``.

    A header starts with the kind and the prerequisites, each as ``<id> <full title>`` in
    the README's language, joined by ", " and " i " / " and "; then comes " (" or ".".
    """
    from introai.authoring.course import load_course

    repo_root = Path(repo_root)
    course = load_course(repo_root / "course.toml")
    lessons = {lesson.id: lesson for _, lesson in course.lessons()}
    problems = []
    for module, lesson in course.lessons():
        for lang, name in (("pl", "README.pl.md"), ("en", "README.md")):
            path = repo_root / module.dir / lesson.dir / name
            if not path.exists():
                continue
            requires = [f"{r} {lessons[r].title[lang]}" for r in lesson.requires if r in lessons]
            expected = _expected_header(lesson.kind, requires, lang)
            line = _header_line(path.read_text(encoding="utf-8"))
            if not _header_pattern(lesson.kind, requires, lang).match(line):
                rel = path.relative_to(repo_root).as_posix()
                problems.append(f"{rel}: the header should start with {expected!r}")
    return problems


_LIMITATIONS = {
    "README.pl.md": re.compile(r"#{2,3} (?:Ograniczenia\b.*|Własności i ograniczenia\s*)"),
    "README.md": re.compile(r"#{2,3} (?:Limitations\b.*|Properties and limitations\s*)"),
}


def check_limitations(repo_root: Path) -> list[str]:
    """Lessons with a ``task.py`` (all but the course's first lesson) whose README lacks the
    limitations section."""
    from introai.authoring.course import load_course

    repo_root = Path(repo_root)
    lessons = load_course(repo_root / "course.toml").lessons()
    problems = []
    for index, (module, lesson) in enumerate(lessons):
        directory = repo_root / module.dir / lesson.dir
        if index == 0 or not (directory / "task.py").exists():
            continue
        for name, heading in _LIMITATIONS.items():
            path = directory / name
            lines = _lines_outside_fences(path.read_text("utf-8")) if path.exists() else []
            if path.exists() and not any(heading.fullmatch(line) for line in lines):
                rel = path.relative_to(repo_root).as_posix()
                problems.append(f"{rel}: no section on the method's limitations")
    return problems


def _project_version(repo_root: Path) -> str | None:
    path = repo_root / "pyproject.toml"
    if not path.exists():
        return None
    with path.open("rb") as file:
        version = tomllib.load(file).get("project", {}).get("version")
    return version if isinstance(version, str) else None


def _changelog(path: Path) -> tuple[list[tuple[str, ...]], list[str]]:
    """Return the (version, date) release headings and the other ``##`` headings."""
    releases: list[tuple[str, ...]] = []
    others: list[str] = []
    for line in _lines_outside_fences(path.read_text(encoding="utf-8")):
        line = line.rstrip()
        if not line.startswith("## "):
            continue
        match = _RELEASE_HEADING.match(line)
        if match:
            releases.append(match.groups())
        elif line not in _UNRELEASED:
            others.append(line)
    return releases, others


def _heading_problems(name: str, others: list[str]) -> list[str]:
    return [
        f"{name}: '{heading}' is not a release heading like '## [1.0.0] - 2026-12-19' "
        "or '## [Unreleased]' / '## [Niewydane]'"
        for heading in others
    ]


def _links_to(line: str, name: str) -> bool:
    for target in _LINK.findall(_INLINE_CODE.sub("", line)):
        file_part = unquote(target.split("#", 1)[0])
        if file_part and PurePosixPath(file_part) == PurePosixPath(name):
            return True
    return False


def _names_version(line: str, version: str) -> bool:
    return re.search(rf"(?<![\d.]){re.escape(version)}(?!\.?\d)", line) is not None


def check_version(repo_root: Path) -> list[str]:
    """Check that ``pyproject.toml``, both changelogs and both READMEs name the same version.

    The changelogs' ``##`` headings are releases (``## [X.Y.Z] - YYYY-MM-DD``, newest first)
    or ``## [Unreleased]`` / ``## [Niewydane]``.
    """
    repo_root = Path(repo_root)
    version = _project_version(repo_root)
    if version is None:
        return ["pyproject.toml: no [project] version"]
    english = repo_root / "CHANGELOG.md"
    if not english.exists():
        return ["CHANGELOG.md: missing"]
    releases, others = _changelog(english)
    problems = _heading_problems("CHANGELOG.md", others)
    if not releases:
        problems.append("CHANGELOG.md: no release heading like '## [1.0.0] - 2026-12-19'")
    elif releases[0][0] != version:
        problems.append(
            f"CHANGELOG.md: newest release is {releases[0][0]}, but pyproject.toml has {version}"
        )
    numbers = [tuple(int(part) for part in number.split(".")) for number, _ in releases]
    if any(newer <= older for newer, older in zip(numbers, numbers[1:])):
        problems.append("CHANGELOG.md: releases must go from newest to oldest")
    polish = repo_root / "CHANGELOG.pl.md"
    if polish.exists():
        polish_releases, polish_others = _changelog(polish)
        problems += _heading_problems("CHANGELOG.pl.md", polish_others)
        if polish_releases != releases:
            problems.append("CHANGELOG.pl.md: releases differ from CHANGELOG.md")
    for readme, changelog in (("README.md", "CHANGELOG.md"), ("README.pl.md", "CHANGELOG.pl.md")):
        path = repo_root / readme
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        linking = [line for line in _lines_outside_fences(text) if _links_to(line, changelog)]
        if not linking:
            problems.append(f"{readme}: no link to {changelog}")
        elif not any(_names_version(line, version) for line in linking):
            problems.append(
                f"{readme}: the line that links to {changelog} must name version {version}"
            )
    return problems


def check_repository(repo_root: Path) -> list[str]:
    """Return every content problem in the repository (empty list when clean)."""
    repo_root = Path(repo_root)
    problems: list[str] = []
    for path in _files(repo_root, ".md"):
        problems += _check_markdown(path, repo_root)
    for path in _files(repo_root, ".ipynb"):
        problems += _check_notebook(path, repo_root)
    if (repo_root / "course.toml").exists():
        problems += check_lesson_headers(repo_root)
        problems += check_limitations(repo_root)
    if (repo_root / "CHANGELOG.md").exists():
        problems += check_version(repo_root)
    return problems


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check bilingual content and notebooks.")
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    problems = check_repository(args.repo_root)
    for problem in problems:
        print(problem)
    print(f"content check: {len(problems)} problem(s)")
    return 1 if problems else 0
