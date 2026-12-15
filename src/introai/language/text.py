"""Tokens of module 9: words, the special tokens and vocabularies.

:func:`words` turns a text into lower-case tokens:

- a robot id (``r-`` followed by digits) is one token, e.g. ``r-0005``;
- a word is a run of letters with an optional apostrophe part, e.g. ``robot's``;
- each of ``. , : ; ! ?`` is a token of its own;
- digits and every other character are dropped.

A sentence is a list of tokens without :data:`START` or :data:`END`. A vocabulary is a
list: the training words in sorted order, then :data:`END` (never :data:`START`, which is
only ever a context and never predicted).
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence

START = "<s>"
END = "</s>"
UNKNOWN = "<unk>"

PUNCTUATION = (".", ",", ":", ";", "!", "?")
"""The punctuation tokens of :func:`words`."""

_TOKEN = re.compile(r"r-\d+|[^\W\d_]+(?:'[^\W\d_]+)?|[.,:;!?]")
_ID = re.compile(r"r-\d+\Z")
_PUNCTUATION = frozenset(PUNCTUATION)
_SENTENCE_END = frozenset(".!?")


def words(text: str) -> list[str]:
    """The lower-case tokens of ``text`` (see the module docstring)."""
    out: list[str] = []
    for token in _TOKEN.findall(text.lower().replace("’", "'")):
        if token.isalpha() or token in _PUNCTUATION or _ID.match(token):
            out.append(token)
        elif all(part.isalpha() for part in token.split("'")):
            out.append(token)
        else:  # Python counts superscripts and fractions (², ½) as word characters
            out += "".join(c if c.isalpha() else " " for c in token).split()
    return out


def detokenize(tokens: Sequence[str]) -> str:
    """Tokens as readable text: no space before punctuation, a capital after a sentence end.

    For display only: ``detokenize(words(text))`` gives back ``text`` up to letter case
    when the text uses single spaces and the characters :func:`words` keeps.
    """
    out: list[str] = []
    capital = True
    for token in tokens:
        if token in _PUNCTUATION:
            out.append(token)
            capital = token in _SENTENCE_END
            continue
        word = token[0].upper() + token[1:] if capital and not _ID.match(token) else token
        out.append(" " + word if out else word)
        capital = False
    return "".join(out)


def vocabulary_of(sentences: Iterable[Sequence[str]]) -> list[str]:
    """The words of ``sentences`` in sorted order, then :data:`END`."""
    return sorted({token for sentence in sentences for token in sentence}) + [END]


def with_unknown(sentences: Iterable[Sequence[str]], vocabulary: Iterable[str]) -> list[list[str]]:
    """Copies of ``sentences`` with every word outside ``vocabulary`` replaced by UNKNOWN."""
    known = set(vocabulary)
    return [[t if t in known else UNKNOWN for t in sentence] for sentence in sentences]
