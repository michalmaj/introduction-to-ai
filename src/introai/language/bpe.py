"""Byte pair encoding on characters, fast enough for the course texts (lesson 9.3).

A word is split into its characters followed by :data:`END_OF_WORD`. Learning repeats one
step: count every pair of neighbouring symbols, weighted by how often each word occurs,
take the most frequent pair (ties: the smallest pair in Python's order of tuples of
strings) and merge it in every word. The list of merged pairs, in the order learned, is the
tokenizer.

:func:`learn` gives exactly the rules of :func:`~introai.language.reference.learn_bpe`,
but it keeps the pair counts between steps and updates only the words that contain the
merged pair, so 2000 merges on a course text take about a second.

:class:`Tokenizer` encodes words like :func:`~introai.language.reference.encode`: the rules
in their order, each over the whole word. It gets there faster by applying, step by step,
the earliest rule after the last one applied whose pair is in the word. Rules with no pair
in the word change nothing, and a merge leaves no occurrence of its own pair, so the result
is the same.
"""

from __future__ import annotations

import bisect
import re
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence

END_OF_WORD = "</w>"

_NOT_WORDS = frozenset(".,:;!?")
_ID = re.compile(r"r-\d+\Z")

Pair = tuple[str, str]


def is_word(token: str) -> bool:
    """True for a token of :func:`~introai.language.text.words` that is neither
    punctuation nor a robot id."""
    return token not in _NOT_WORDS and not _ID.match(token)


def word_counts(sentences: Iterable[Sequence[str]]) -> Counter[str]:
    """How often each word (see :func:`is_word`) occurs in ``sentences``."""
    return Counter(t for sentence in sentences for t in sentence if is_word(t))


def _merge(symbols: Sequence[str], left: str, right: str) -> list[str]:
    out, i = [], 0
    while i < len(symbols):
        if i + 1 < len(symbols) and symbols[i] == left and symbols[i + 1] == right:
            out.append(left + right)
            i += 2
        else:
            out.append(symbols[i])
            i += 1
    return out


def learn(counts: Mapping[str, int], merges: int) -> list[Pair]:
    """The first ``merges`` rules of BPE on ``{word: count}`` (fewer when every word
    becomes one symbol earlier). ``merges < 0`` raises a ValueError."""
    if merges < 0:
        raise ValueError(f"the number of merges must not be negative, got {merges}")
    words = [[*word, END_OF_WORD] for word in counts]
    weights = list(counts.values())
    pairs: Counter[Pair] = Counter()
    where: dict[Pair, set[int]] = {}
    for i, symbols in enumerate(words):
        for pair in zip(symbols, symbols[1:]):
            pairs[pair] += weights[i]
            where.setdefault(pair, set()).add(i)
    rules: list[Pair] = []
    while len(rules) < merges:
        best = min(((-count, pair) for pair, count in pairs.items() if count > 0), default=None)
        if best is None:
            break
        pair = best[1]
        rules.append(pair)
        for i in where.pop(pair):
            symbols, weight = words[i], weights[i]
            for old in zip(symbols, symbols[1:]):
                pairs[old] -= weight
            words[i] = symbols = _merge(symbols, *pair)
            for new in zip(symbols, symbols[1:]):
                pairs[new] += weight
                where.setdefault(new, set()).add(i)
        del pairs[pair]
    return rules


class Tokenizer:
    """Encodes words with BPE rules learned by :func:`learn` (or written by hand)."""

    def __init__(self, rules: Iterable[Pair]) -> None:
        self.rules: list[Pair] = [tuple(rule) for rule in rules]
        self._ranks: dict[Pair, list[int]] = {}
        for rank, rule in enumerate(self.rules):
            self._ranks.setdefault(rule, []).append(rank)
        self._cache: dict[str, tuple[str, ...]] = {}

    def encode(self, word: str) -> list[str]:
        """The pieces of ``word``; the last one ends with :data:`END_OF_WORD`."""
        pieces = self._cache.get(word)
        if pieces is None:
            pieces = self._cache[word] = tuple(self._encode(word))
        return list(pieces)

    def _encode(self, word: str) -> list[str]:
        symbols = [*word, END_OF_WORD]
        last = -1
        while len(symbols) > 1:
            next_rank = None
            for pair in zip(symbols, symbols[1:]):
                ranks = self._ranks.get(pair)
                if ranks is None:
                    continue
                k = bisect.bisect_right(ranks, last)
                if k < len(ranks) and (next_rank is None or ranks[k] < next_rank):
                    next_rank = ranks[k]
            if next_rank is None:
                break
            symbols = _merge(symbols, *self.rules[next_rank])
            last = next_rank
        return symbols

    def tokens(self, sentence: Sequence[str]) -> list[str]:
        """The sentence with every word replaced by its pieces; other tokens stay."""
        out: list[str] = []
        for token in sentence:
            if is_word(token):
                out += self.encode(token)
            else:
                out.append(token)
        return out

    def words(self, tokens: Sequence[str]) -> list[str]:
        """The pieces joined back into words, without :data:`END_OF_WORD`.

        A word ends at a piece that ends with the marker. Pieces left unfinished before
        punctuation, an id or the end are joined into a word too; a marker with nothing
        before it gives no word.
        """
        out: list[str] = []
        current = ""
        for token in tokens:
            if not is_word(token):
                if current:
                    out.append(current)
                    current = ""
                out.append(token)
            elif token.endswith(END_OF_WORD):
                current += token[: -len(END_OF_WORD)]
                if current:
                    out.append(current)
                current = ""
            else:
                current += token
        if current:
            out.append(current)
        return out

    def tokens_per_word(self, counts: Mapping[str, int]) -> float:
        """The mean number of pieces per word, weighted by ``{word: count}``."""
        total = sum(counts.values())
        if total == 0:
            raise ValueError("tokens per word needs at least one word")
        return sum(len(self.encode(w)) * c for w, c in counts.items()) / total
