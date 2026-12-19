import nbformat
import pytest

from introai.authoring.content import check_repository, check_version, main

EN_SWITCH = "**English** | [Polski]({}.pl.md)\n\n"
PL_SWITCH = "[English]({}.md) | **Polski**\n\n"


def write(root, relative, text):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def write_pair(root, stem, en_body="# Title\n\n## Part\n", pl_body="# Tytuł\n\n## Część\n"):
    name = stem.split("/")[-1]
    write(root, f"{stem}.md", EN_SWITCH.format(name) + en_body)
    write(root, f"{stem}.pl.md", PL_SWITCH.format(name) + pl_body)


def write_notebook(root, relative, code_cells, outputs=False):
    nb = nbformat.v4.new_notebook()
    nb.cells = [nbformat.v4.new_markdown_cell("text")]
    for source in code_cells:
        cell = nbformat.v4.new_code_cell(source)
        if outputs:
            cell.outputs = [nbformat.v4.new_output("stream", text="hi")]
            cell.execution_count = 1
        nb.cells.append(cell)
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(nb, path)


def test_clean_tree_has_no_problems(tmp_path):
    write_pair(tmp_path, "README", en_body="# T\n\nSee [map](docs/MAP.md#top).\n")
    write_pair(tmp_path, "docs/MAP")
    write(
        tmp_path,
        "README.pl.md",
        PL_SWITCH.format("README") + "# T\n\nZob. [mapa](docs/MAP.pl.md).\n",
    )
    write(tmp_path, "LICENSE-CONTENT.md", "License text\n")
    write_notebook(tmp_path, "modules/a/experiments.ipynb", ["x = 1"])
    write_notebook(tmp_path, "modules/a/experiments.pl.ipynb", ["x = 1"])
    assert check_repository(tmp_path) == []


def test_missing_polish_pair(tmp_path):
    write(tmp_path, "README.md", EN_SWITCH.format("README") + "# T\n")
    assert any("README.md" in p and "missing Polish pair" in p for p in check_repository(tmp_path))


def test_missing_english_pair(tmp_path):
    write(tmp_path, "README.pl.md", PL_SWITCH.format("README") + "# T\n")
    problems = check_repository(tmp_path)
    assert any("README.pl.md" in p and "missing English pair" in p for p in problems)


def test_wrong_language_switch(tmp_path):
    write_pair(tmp_path, "README")
    write(tmp_path, "README.md", "# Title\n\n## Part\n")
    problems = check_repository(tmp_path)
    assert any("README.md" in p and "first line must be" in p for p in problems)


def test_heading_structure_mismatch(tmp_path):
    write_pair(tmp_path, "README", en_body="# T\n\n## A\n\n## B\n", pl_body="# T\n\n## A\n")
    assert any("heading structure differs" in p for p in check_repository(tmp_path))


def test_headings_inside_code_fences_are_ignored(tmp_path):
    write_pair(tmp_path, "README", en_body="# T\n\n```\n# comment\n```\n", pl_body="# T\n")
    assert check_repository(tmp_path) == []


def test_broken_link(tmp_path):
    write_pair(tmp_path, "README", en_body="# T\n\nSee [x](nope.md).\n", pl_body="# T\n")
    assert any("broken link 'nope.md'" in p for p in check_repository(tmp_path))


def test_external_anchor_and_fenced_links_are_ignored(tmp_path):
    body = "# T\n\n[a](https://example.com) [b](#top) [c](mailto:x@y.z)\n\n```\n[d](nope.md)\n```\n"
    write_pair(tmp_path, "README", en_body=body, pl_body="# T\n")
    assert check_repository(tmp_path) == []


def test_unpaired_license_is_allowed(tmp_path):
    write(tmp_path, "LICENSE-CONTENT.md", "License\n")
    assert check_repository(tmp_path) == []


def test_private_and_hidden_directories_are_skipped(tmp_path):
    write(tmp_path, "decisions/notes.md", "private\n")
    write(tmp_path, ".superpowers/sdd/progress.md", "ledger\n")
    write(tmp_path, ".github/PULL_REQUEST_TEMPLATE.md", "template\n")
    assert check_repository(tmp_path) == []


def test_notebook_missing_pair(tmp_path):
    write_notebook(tmp_path, "modules/a/experiments.ipynb", ["x = 1"])
    assert any("missing Polish pair" in p for p in check_repository(tmp_path))


def test_notebook_code_cells_must_match(tmp_path):
    write_notebook(tmp_path, "modules/a/experiments.ipynb", ["x = 1", "y = 2"])
    write_notebook(tmp_path, "modules/a/experiments.pl.ipynb", ["x = 1", "y = 3"])
    problems = check_repository(tmp_path)
    assert any("code cells differ" in p and "code cell 2" in p for p in problems)


def test_notebook_outputs_must_be_cleared(tmp_path):
    write_notebook(tmp_path, "modules/a/experiments.ipynb", ["x = 1"], outputs=True)
    write_notebook(tmp_path, "modules/a/experiments.pl.ipynb", ["x = 1"])
    problems = check_repository(tmp_path)
    assert any("experiments.ipynb" in p and "clear outputs" in p for p in problems)


def test_main_exit_codes(tmp_path, capsys):
    assert main(["--repo-root", str(tmp_path)]) == 0
    write(tmp_path, "README.md", "# T\n")
    assert main(["--repo-root", str(tmp_path)]) == 1
    assert "missing Polish pair" in capsys.readouterr().out


def write_cells(root, relative, cells):
    """cells: list of ("md" | "code", source)."""
    nb = nbformat.v4.new_notebook()
    nb.cells = [
        nbformat.v4.new_markdown_cell(s) if kind == "md" else nbformat.v4.new_code_cell(s)
        for kind, s in cells
    ]
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(nb, path)


def test_notebook_cell_structure_must_match(tmp_path):
    write_cells(tmp_path, "modules/a/e.ipynb", [("md", "Intro"), ("code", "x = 1"), ("md", "Bye")])
    write_cells(tmp_path, "modules/a/e.pl.ipynb", [("md", "Wstęp"), ("code", "x = 1")])
    problems = check_repository(tmp_path)
    assert any("cell structure differs" in p and "cell 3" in p for p in problems)


# --- lesson headers name their prerequisites as in course.toml ----------------------------

from pathlib import Path  # noqa: E402

from introai.authoring.content import check_lesson_headers  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

COURSE = """\
[[module]]
id = "M1"
dir = "modules/01_m"
title = { pl = "Moduł", en = "Module" }

[[module.lesson]]
id = "1.1"
dir = "01_a"
title = { pl = "Pierwsza lekcja", en = "First lesson" }
kind = "core"
status = "ready"

[[module.lesson]]
id = "1.2"
dir = "02_b"
title = { pl = "Druga lekcja", en = "Second lesson" }
kind = "core"
status = "ready"
requires = ["1.1"]

[[module.lesson]]
id = "1.3"
dir = "03_c"
title = { pl = "Trzecia lekcja", en = "Third lesson" }
kind = "optional"
status = "ready"
requires = ["1.2", "1.1"]
"""

GOOD = {
    "01_a": ("**Core** · Wymagania: brak. To pierwsza lekcja kursu.",
             "**Core** · Prerequisites: none. This is the first lesson of the course."),
    "02_b": ("**Core** · Wymagania: 1.1 Pierwsza lekcja (zobacz [mapę kursu](x)).",
             "**Core** · Prerequisites: 1.1 First lesson (see the [course map](x))."),
    "03_c": ("**Opcjonalna** · Wymagania: 1.2 Druga lekcja i 1.1 Pierwsza lekcja (zobacz [mapę "
             "kursu](x)).",
             "**Optional** · Prerequisites: 1.2 Second lesson and 1.1 First lesson (see the "
             "[course map](x))."),
}  # fmt: skip


def course_repo(root, headers=GOOD):
    write(root, "course.toml", COURSE)
    for lesson, (pl, en) in headers.items():
        base = f"modules/01_m/{lesson}/README"
        write(root, base + ".pl.md", PL_SWITCH.format("README") + f"# Lekcja\n\n{pl}\n\n## A\n")
        write(root, base + ".md", EN_SWITCH.format("README") + f"# Lesson\n\n{en}\n\n## A\n")
    return root


def test_header_names_every_prerequisite(tmp_path):
    assert check_lesson_headers(course_repo(tmp_path / "good")) == []
    bad = dict(GOOD)
    bad["02_b"] = ("**Core** · Wymagania: 1.1 Pierwsza (zobacz [mapę kursu](x)).", GOOD["02_b"][1])
    bad["03_c"] = (
        GOOD["03_c"][0],
        "**Optional** · Requires: 1.2 Second lesson and 1.1 First lesson (see x).",
    )
    problems = check_lesson_headers(course_repo(tmp_path / "bad", bad))
    assert len(problems) == 2
    assert "02_b/README.pl.md" in problems[0] and "1.1 Pierwsza lekcja" in problems[0]
    assert "03_c/README.md" in problems[1] and "Prerequisites: 1.2 Second lesson" in problems[1]
    kind = dict(GOOD)
    kind["02_b"] = ("**Opcjonalna** · Wymagania: 1.1 Pierwsza lekcja (zobacz x).", GOOD["02_b"][1])
    assert len(check_lesson_headers(course_repo(tmp_path / "kind", kind))) == 1
    missing = dict(GOOD)
    missing["03_c"] = ("**Opcjonalna** · Wymagania: 1.2 Druga lekcja (zobacz x).", GOOD["03_c"][1])
    assert len(check_lesson_headers(course_repo(tmp_path / "missing", missing))) == 1


@pytest.mark.parametrize(
    ("lesson", "lang", "header"),
    [
        ("02_b", "en", "**Core** · Prerequisites: 1.1 First (see the [course map](x))."),
        ("02_b", "en", "**Optional** · Prerequisites: 1.1 First lesson (see x)."),
        ("03_c", "en", "**Optional** · Prerequisites: 1.2 Second lesson (see x)."),
        ("02_b", "pl", "**Core** · Wymagane: 1.1 Pierwsza lekcja (zobacz x)."),
    ],
    ids=["en-short-title", "en-wrong-kind", "en-missing", "pl-wrong-label"],
)
def test_header_defects_in_either_language(tmp_path, lesson, lang, header):
    bad = dict(GOOD)
    pl, en = GOOD[lesson]
    bad[lesson] = (header, en) if lang == "pl" else (pl, header)
    problems = check_lesson_headers(course_repo(tmp_path, bad))
    name = "README.pl.md" if lang == "pl" else "README.md"
    assert len(problems) == 1 and f"{lesson}/{name}" in problems[0]


def test_header_without_prerequisites(tmp_path):
    other = dict(GOOD)
    other["01_a"] = ("**Core** · Wymagania: brak (zobacz x).", "**Core** · Prerequisites: none.")
    assert check_lesson_headers(course_repo(tmp_path, other)) == []


def test_headers_are_checked_with_the_repository(tmp_path):
    bad = dict(GOOD)
    bad["02_b"] = ("**Core** · Wymagania: 1.1 Pierwsza (zobacz x).", GOOD["02_b"][1])
    assert any("02_b/README.pl.md" in p for p in check_repository(course_repo(tmp_path, bad)))


def test_real_lesson_headers_match_the_course():
    assert check_lesson_headers(REPO) == []


def test_header_separators(tmp_path):
    joined = dict(GOOD)
    joined["03_c"] = (
        "**Opcjonalna** · Wymagania: 1.2 Druga lekcja oraz 1.1 Pierwsza lekcja (zobacz x).",
        "**Optional** · Prerequisites: 1.2 Second lesson, and 1.1 First lesson (see x).",
    )
    assert check_lesson_headers(course_repo(tmp_path / "a", joined)) == []
    commas = dict(GOOD)
    commas["03_c"] = (
        "**Opcjonalna** · Wymagania: 1.2 Druga lekcja, 1.1 Pierwsza lekcja (zobacz x).",
        GOOD["03_c"][1],
    )
    assert check_lesson_headers(course_repo(tmp_path / "b", commas)) == []
    extra = dict(GOOD)
    extra["02_b"] = (
        "**Core** · Wymagania: 1.3 Trzecia lekcja, 1.1 Pierwsza lekcja (zobacz x).",
        GOOD["02_b"][1],
    )
    assert len(check_lesson_headers(course_repo(tmp_path / "c", extra))) == 1


# --- every lesson that teaches a method describes its limitations --------------------------

from introai.authoring.content import check_limitations  # noqa: E402


def test_limitations_section_is_required(tmp_path):
    root = course_repo(tmp_path)
    for lesson in ("01_a", "02_b", "03_c"):
        write(root, f"modules/01_m/{lesson}/task.py", "X = None\n")
    problems = check_limitations(root)
    # 1.1 is exempt (the first lesson); 1.2 and 1.3 lack the section in both languages
    assert len(problems) == 4 and all("01_a" not in p for p in problems)
    for lesson in ("02_b", "03_c"):
        base = f"modules/01_m/{lesson}/README"
        pl, en = (root / f"{base}.pl.md").read_text(), (root / f"{base}.md").read_text()
        write(root, f"{base}.pl.md", pl + "\n## Ograniczenia\n\n- **A.** B.\n")
        write(root, f"{base}.md", en + "\n## Limitations\n\n- **A.** B.\n")
    assert check_limitations(root) == []


def test_limitations_as_a_subsection_or_with_properties(tmp_path):
    root = course_repo(tmp_path)
    for lesson in ("02_b", "03_c"):
        write(root, f"modules/01_m/{lesson}/task.py", "X = None\n")
    base = "modules/01_m/02_b/README"
    write(root, f"{base}.pl.md", (root / f"{base}.pl.md").read_text() + "\n### Ograniczenia A\n")
    write(root, f"{base}.md", (root / f"{base}.md").read_text() + "\n### Limitations of A\n")
    base = "modules/01_m/03_c/README"
    write(
        root,
        f"{base}.pl.md",
        (root / f"{base}.pl.md").read_text() + "\n## Własności i ograniczenia\n",
    )
    write(
        root, f"{base}.md", (root / f"{base}.md").read_text() + "\n## Properties and limitations\n"
    )
    assert check_limitations(root) == []


def test_lessons_without_a_task_need_no_limitations(tmp_path):
    assert check_limitations(course_repo(tmp_path)) == []


def test_real_lessons_have_limitations():
    assert check_limitations(REPO) == []


CHANGELOG_EN = "# Changelog\n\n## [1.2.3] - 2026-01-02\n\n- First.\n"
CHANGELOG_PL = "# Dziennik zmian\n\n## [1.2.3] - 2026-01-02\n\n- Pierwsze.\n"
README_EN = "# T\n\nVersion 1.2.3; see the [changelog](CHANGELOG.md).\n"
README_PL = "# T\n\nWersja 1.2.3; zob. [dziennik zmian](CHANGELOG.pl.md).\n"


def write_release(
    root,
    version="1.2.3",
    en_changelog=CHANGELOG_EN,
    pl_changelog=CHANGELOG_PL,
    en_readme=README_EN,
    pl_readme=README_PL,
):
    write(root, "pyproject.toml", f'[project]\nname = "x"\nversion = "{version}"\n')
    write(root, "CHANGELOG.md", EN_SWITCH.format("CHANGELOG") + en_changelog)
    write(root, "CHANGELOG.pl.md", PL_SWITCH.format("CHANGELOG") + pl_changelog)
    write(root, "README.md", EN_SWITCH.format("README") + en_readme)
    write(root, "README.pl.md", PL_SWITCH.format("README") + pl_readme)
    return root


def test_consistent_release_has_no_problems(tmp_path):
    assert check_repository(write_release(tmp_path)) == []


OLDER_EN = "\n## [1.2.2] - 2025-12-01\n\n- Older.\n"
OLDER_PL = "\n## [1.2.2] - 2025-12-01\n\n- Starsze.\n"


def two_releases(tmp_path, **kwargs):
    en, pl = CHANGELOG_EN + OLDER_EN, CHANGELOG_PL + OLDER_PL
    return write_release(tmp_path, en_changelog=en, pl_changelog=pl, **kwargs)


def test_changelog_newest_release_must_match_pyproject(tmp_path):
    problems = check_repository(two_releases(tmp_path, version="1.2.4"))
    assert any(p.startswith("CHANGELOG.md:") and "1.2.3" in p and "1.2.4" in p for p in problems)


def test_newest_of_several_releases_is_the_one_compared(tmp_path):
    assert check_repository(two_releases(tmp_path)) == []


def test_changelog_languages_list_the_same_dates(tmp_path):
    pl = CHANGELOG_PL.replace("2026-01-02", "2026-01-03")
    problems = check_repository(write_release(tmp_path, pl_changelog=pl))
    assert "CHANGELOG.pl.md: releases differ from CHANGELOG.md" in problems


def test_release_headings_in_code_fences_are_ignored(tmp_path):
    fence = "```\n## [9.9.9] - 2030-01-01\n```\n\n"
    en = CHANGELOG_EN.replace("## [1.2.3]", fence + "## [1.2.3]")
    pl = CHANGELOG_PL.replace("## [1.2.3]", fence + "## [1.2.3]")
    assert check_repository(write_release(tmp_path, en_changelog=en, pl_changelog=pl)) == []


def test_changelog_links_in_code_fences_do_not_count(tmp_path):
    readme = "# T\n\n```\nVersion 1.2.3; see the [changelog](CHANGELOG.md).\n```\n"
    problems = check_repository(write_release(tmp_path, en_readme=readme))
    assert "README.md: no link to CHANGELOG.md" in problems


@pytest.mark.parametrize(
    "heading",
    ["## [1.2.4] \u2013 2026-02-01", "## 1.2.4 - 2026-02-01", "## [1.2.4]"],
    ids=["en-dash", "no-brackets", "no-date"],
)
def test_changelog_headings_must_be_releases(tmp_path, heading):
    en = CHANGELOG_EN.replace("## [1.2.3]", heading + "\n\n- New.\n\n## [1.2.3]")
    pl = CHANGELOG_PL.replace("## [1.2.3]", heading + "\n\n- Nowe.\n\n## [1.2.3]")
    problems = check_repository(write_release(tmp_path, en_changelog=en, pl_changelog=pl))
    for name in ("CHANGELOG.md", "CHANGELOG.pl.md"):
        assert any(p.startswith(f"{name}: '{heading}' is not a release heading") for p in problems)


def test_changelog_releases_go_from_newest_to_oldest(tmp_path):
    later_en, later_pl = (
        "\n## [1.2.4] - 2026-02-01\n\n- Later.\n",
        "\n## [1.2.4] - 2026-02-01\n\n- P.\n",
    )
    en, pl = CHANGELOG_EN + later_en, CHANGELOG_PL + later_pl
    problems = check_repository(write_release(tmp_path, en_changelog=en, pl_changelog=pl))
    assert "CHANGELOG.md: releases must go from newest to oldest" in problems


def test_check_version_without_changelog(tmp_path):
    write(tmp_path, "pyproject.toml", '[project]\nname = "x"\nversion = "1.2.3"\n')
    assert check_version(tmp_path) == ["CHANGELOG.md: missing"]


def test_changelog_without_release_heading(tmp_path):
    body = "# Changes\n\n## Next\n"
    problems = check_repository(write_release(tmp_path, en_changelog=body, pl_changelog=body))
    assert any(p.startswith("CHANGELOG.md:") and "no release heading" in p for p in problems)


def test_changelog_languages_list_the_same_releases(tmp_path):
    two = CHANGELOG_EN + "\n## [1.2.2] - 2025-12-01\n\n- Older.\n"
    problems = check_repository(write_release(tmp_path, en_changelog=two))
    assert any(p.startswith("CHANGELOG.pl.md: releases differ") for p in problems)


def test_unreleased_section_is_ignored(tmp_path):
    en = CHANGELOG_EN.replace("## [1.2.3]", "## [Unreleased]\n\n- Soon.\n\n## [1.2.3]")
    pl = CHANGELOG_PL.replace("## [1.2.3]", "## [Niewydane]\n\n- Wkrótce.\n\n## [1.2.3]")
    assert check_repository(write_release(tmp_path, en_changelog=en, pl_changelog=pl)) == []


@pytest.mark.parametrize(
    ("key", "readme", "body"),
    [
        ("en_readme", "README.md", README_EN.replace("1.2.3", "1.2.2")),
        ("pl_readme", "README.pl.md", README_PL.replace("1.2.3", "1.2.2")),
        ("en_readme", "README.md", "# T\n\nVersion 1.2.3.\n\nSee the [changelog](CHANGELOG.md).\n"),
        ("en_readme", "README.md", README_EN.replace("1.2.3", "11.2.3")),
        ("en_readme", "README.md", README_EN.replace("1.2.3", "1.2.3.1")),
    ],
    ids=[
        "en-old-version",
        "pl-old-version",
        "en-version-on-another-line",
        "en-longer-major",
        "en-extra-part",
    ],
)
def test_readme_must_name_the_version_next_to_the_changelog_link(tmp_path, key, readme, body):
    problems = check_repository(write_release(tmp_path, **{key: body}))
    assert any(p.startswith(f"{readme}:") and "1.2.3" in p for p in problems)


def test_readme_must_link_the_changelog(tmp_path):
    problems = check_repository(write_release(tmp_path, en_readme="# T\n\nVersion 1.2.3.\n"))
    assert "README.md: no link to CHANGELOG.md" in problems


def test_missing_pyproject_version(tmp_path):
    write_release(tmp_path)
    write(tmp_path, "pyproject.toml", '[project]\nname = "x"\n')
    assert "pyproject.toml: no [project] version" in check_repository(tmp_path)


def test_no_changelog_means_no_version_check(tmp_path):
    write(tmp_path, "pyproject.toml", '[project]\nname = "x"\nversion = "1.2.3"\n')
    assert check_repository(tmp_path) == []


def test_course_version_is_consistent():
    assert (REPO / "CHANGELOG.md").exists()
    assert check_version(REPO) == []
