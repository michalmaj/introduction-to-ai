"""A fast n-gram model for the experiments of module 9.

:class:`NgramModel` counts like :func:`~introai.language.reference.ngram_counts` and
samples like :func:`~introai.language.reference.generate`, but keeps per-context tables of
the words seen, so thousands of samples or a perplexity over the whole course text take
well under a second. The notebooks first check it against the student's functions.

Two things the lesson functions do not have:

- **backoff** (``sample(..., backoff=True)``): when a context was never seen, drop its
  oldest token until a shorter context has been seen (the empty context always has);
- **unknown words** in :meth:`NgramModel.perplexity`: test words never seen in training
  count as ``<unk>``, one more word of the vocabulary.

:func:`copy_lengths` measures copying for many samples at once.
"""

from __future__ import annotations

import bisect
import math
import random
from collections.abc import Sequence

from introai.language.text import END, START, UNKNOWN, vocabulary_of


class _Table:
    """The words seen after one context, in vocabulary order, with their counts."""

    __slots__ = ("words", "counts", "total", "best", "_cumulative")

    def __init__(self, following: dict[str, int]) -> None:
        self.words = sorted(following, key=lambda w: (w == END, w))
        self.counts = [following[w] for w in self.words]
        self.total = sum(self.counts)
        top = max(self.counts)
        self.best = self.words[self.counts.index(top)]
        self._cumulative: dict[float, list[float]] = {}

    def draw(self, rng: random.Random, temperature: float) -> str:
        if temperature == 0:
            return self.best
        cumulative = self._cumulative.get(temperature)
        if cumulative is None:
            top = max(self.counts)
            weights = [(c / top) ** (1 / temperature) for c in self.counts]
            cumulative, total = [], 0.0
            for w in weights:
                total += w
                cumulative.append(total)
            self._cumulative[temperature] = cumulative
        r = rng.random() * cumulative[-1]
        return self.words[min(bisect.bisect_right(cumulative, r), len(self.words) - 1)]


class NgramModel:
    """An n-gram model of ``sentences`` (lists of tokens), with every order up to ``n``.

    ``counts`` equals ``ngram_counts(sentences, n)``; ``vocabulary`` equals
    ``vocabulary_of(sentences)``.
    """

    def __init__(self, sentences: Sequence[Sequence[str]], n: int) -> None:
        if n < 1:
            raise ValueError(f"n must be at least 1, got {n}")
        self.n = n
        self.vocabulary = vocabulary_of(sentences)
        self._known = frozenset(self.vocabulary)
        self._orders: list[dict[tuple[str, ...], dict[str, int]]] = []
        for order in range(1, n + 1):
            counts: dict[tuple[str, ...], dict[str, int]] = {}
            for sentence in sentences:
                tokens = [START] * (order - 1) + list(sentence) + [END]
                for i in range(order - 1, len(tokens)):
                    following = counts.setdefault(tuple(tokens[i - order + 1 : i]), {})
                    following[tokens[i]] = following.get(tokens[i], 0) + 1
            self._orders.append(counts)
        self._tables: list[dict[tuple[str, ...], _Table]] = [{} for _ in range(n)]

    @property
    def counts(self) -> dict[tuple[str, ...], dict[str, int]]:
        """``{context: {word: count}}`` of order ``n``."""
        return self._orders[-1]

    def _table(self, context: tuple[str, ...]) -> _Table | None:
        order = len(context) + 1
        tables = self._tables[order - 1]
        table = tables.get(context)
        if table is None:
            following = self._orders[order - 1].get(context)
            if following is None:
                return None
            table = tables[context] = _Table(following)
        return table

    def sample(
        self,
        rng: random.Random,
        temperature: float = 1.0,
        prompt: Sequence[str] = (),
        max_words: int = 50,
        backoff: bool = False,
    ) -> list[str]:
        """The prompt followed by new words, as in ``generate`` (temperature 0 is greedy).

        An unseen context raises a ValueError, or with ``backoff`` drops its oldest tokens
        until a shorter context has been seen.
        """
        if temperature < 0:
            raise ValueError(f"the temperature must not be negative, got {temperature}")
        n = self.n
        history = [START] * (n - 1) + list(prompt)
        out = list(prompt)
        for _ in range(max_words):
            context = tuple(history[len(history) - n + 1 :]) if n > 1 else ()
            table = self._table(context)
            while table is None and backoff:
                context = context[1:]
                table = self._table(context)
            if table is None:
                raise ValueError(f"the context {context!r} was never seen in training")
            word = table.draw(rng, temperature)
            if word == END:
                break
            out.append(word)
            history.append(word)
        return out

    def _log_probabilities(self, sentence: Sequence[str], k: float, size: int):
        known = self._known
        n = self.n
        tokens = [START] * (n - 1) + [t if t in known else UNKNOWN for t in sentence] + [END]
        counts = self._orders[-1]
        for i in range(n - 1, len(tokens)):
            context = tuple(tokens[i - n + 1 : i])
            table = self._table(context)
            following = counts.get(context, {})
            total = table.total if table is not None else 0
            numerator = following.get(tokens[i], 0) + k
            if numerator == 0:
                yield -math.inf
            else:
                yield math.log(numerator / (total + k * size))

    def log_probability(self, sentence: Sequence[str], k: float = 0.0) -> float:
        """ln P(sentence) with add-k smoothing, END included; −inf when a probability is 0."""
        size = len(self.vocabulary) + 1
        total = 0.0
        for value in self._log_probabilities(sentence, k, size):
            if value == -math.inf:
                return -math.inf
            total += value
        return total

    def perplexity(self, sentences: Sequence[Sequence[str]], k: float = 0.0) -> float:
        """Perplexity with add-k smoothing; words never seen in training count as ``<unk>``.

        The vocabulary is the model's plus ``<unk>``. A probability 0 gives ``math.inf``.
        """
        if not sentences:
            raise ValueError("perplexity needs at least one sentence")
        size = len(self.vocabulary) + 1
        log_sum, count = 0.0, 0
        for sentence in sentences:
            for value in self._log_probabilities(sentence, k, size):
                if value == -math.inf:
                    return math.inf
                log_sum += value
                count += 1
        return math.exp(-log_sum / count)

    def unseen_share(self, sentences: Sequence[Sequence[str]]) -> float:
        """The share of tokens (END included) whose n-gram was never seen in training."""
        known = self._known
        n = self.n
        counts = self._orders[-1]
        unseen = total = 0
        for sentence in sentences:
            tokens = [START] * (n - 1) + [t if t in known else UNKNOWN for t in sentence] + [END]
            for i in range(n - 1, len(tokens)):
                total += 1
                unseen += tokens[i] not in counts.get(tuple(tokens[i - n + 1 : i]), {})
        return unseen / total if total else 0.0


def copy_lengths(samples: Sequence[Sequence[str]], training: Sequence[Sequence[str]]) -> list[int]:
    """``longest_copy`` of every sample, using the set of all runs in the training sentences."""
    runs: set[tuple[str, ...]] = set()
    for sentence in training:
        sentence = tuple(sentence)
        for i in range(len(sentence)):
            for j in range(i + 1, len(sentence) + 1):
                runs.add(sentence[i:j])
    out = []
    for sample in samples:
        sample = tuple(sample)
        best = 0
        for i in range(len(sample)):
            j = i + best + 1  # only a longer run can change the answer
            while j <= len(sample) and sample[i:j] in runs:
                best = j - i
                j += 1
        out.append(best)
    return out
