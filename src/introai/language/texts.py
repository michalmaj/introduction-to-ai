"""The course's own lesson texts as a natural-language corpus (Polish and English).

``data/texts/course_pl.txt`` and ``course_en.txt`` are a frozen snapshot of the lesson
pages of modules 0–8 (``modules/*/*/README.pl.md`` and ``README.md``): the same content in
two languages. They were written once by :func:`write_course_text`; the header lines
(starting with ``#``) name the commit, the licence and the cleaning rules. Then comes one
sentence per line.

Cleaning (:func:`extract_course_text`):

- fenced code blocks and ``$$`` blocks are dropped;
- lines that start with ``|``, ``#``, ``<``, ``!``, ``[`` or ``>`` are dropped (tables,
  headings, comments, images, links, quotes);
- inline maths (``$…$``), inline code, parentheses with their content, ``*`` and ``_``
  are removed;
- the rest is split into sentences after ``.``, ``?`` and ``!``;
- sentences with at least 4 tokens (:func:`~introai.language.text.words`) are kept.
"""

from __future__ import annotations

import random
import re
from collections.abc import Sequence
from pathlib import Path

from introai.language.text import words

TEXTS_DIR = Path(__file__).resolve().parents[3] / "data" / "texts"

_PATTERNS = {"pl": "modules/*/*/README.pl.md", "en": "modules/*/*/README.md"}
_DROPPED_LINES = ("|", "#", "<", "!", "[", ">")
_INLINE = re.compile(r"\$[^$]*\$|`[^`]*`|\([^)]*\)|\*|_")


def extract_course_text(root: str | Path, language: str) -> list[str]:
    """The cleaned sentences of the lesson pages under ``root`` in ``language``."""
    if language not in _PATTERNS:
        raise ValueError(f"language must be pl or en, got {language!r}")
    out = []
    for path in sorted(Path(root).glob(_PATTERNS[language])):
        text = path.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", " ", text, flags=re.S)
        text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith(_DROPPED_LINES):
                continue
            line = _INLINE.sub(" ", line)
            for sentence in re.split(r"(?<=[.?!])\s+", line):
                sentence = " ".join(sentence.split())
                if len(words(sentence)) >= 4:
                    out.append(sentence)
    return out


def write_course_text(root: str | Path, language: str, commit: str, path: str | Path) -> None:
    """Write the snapshot file: the header lines, then one sentence per line."""
    source = _PATTERNS[language] if language in _PATTERNS else "?"
    header = [
        f"# The lesson pages of the course ({source}) at commit {commit}, one sentence per line.",
        "# Licence: CC BY-SA 4.0, the licence of the course's content (LICENSE-CONTENT.md).",
        "# Cleaning: fenced code and $$ blocks dropped; lines starting with | # < ! [ > dropped;",
        "# inline maths, inline code, parentheses, * and _ removed; sentences split after . ? !;",
        "# sentences with at least 4 tokens kept (introai.language.texts).",
    ]
    lines = header + extract_course_text(root, language)
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def course_sentences(language: str) -> list[list[str]]:
    """The sentences of the frozen course text in ``language``, as lists of tokens."""
    if language not in _PATTERNS:
        raise ValueError(f"language must be pl or en, got {language!r}")
    lines = (TEXTS_DIR / f"course_{language}.txt").read_text(encoding="utf-8").splitlines()
    return [words(line) for line in lines if line and not line.startswith("#")]


def split(sentences: Sequence, test_share: float = 0.1, seed: int = 0) -> tuple[list, list]:
    """(training, test): the sentences in an order shuffled with ``seed``, cut at
    ``1 − test_share``."""
    order = list(range(len(sentences)))
    random.Random(seed).shuffle(order)
    cut = int(len(order) * (1 - test_share))
    return [sentences[i] for i in order[:cut]], [sentences[i] for i in order[cut:]]
