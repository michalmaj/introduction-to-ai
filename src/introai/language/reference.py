"""Reference versions of what the student writes in lessons 9.1 and 9.2.

Lesson 9.1, an n-gram language model:

- :func:`ngram_counts` counts which word follows which *n* − 1 tokens;
- :func:`next_word_probs` turns the counts into P(word | context), with add-k smoothing;
- :func:`with_temperature` sharpens or flattens a distribution, p^(1/T) normalized;
- :func:`generate` writes a sentence word by word;
- :func:`perplexity` measures how surprised the model is by a text.

Lesson 9.2, measuring what the model says:

- :func:`check_report` compares the facts of a report with the service register;
- :func:`form_shares` counts which group of word forms the samples use;
- :func:`longest_copy` finds the longest run copied from one training sentence.

The conventions (tokens, :data:`~introai.language.text.START`,
:data:`~introai.language.text.END`, vocabularies) are in :mod:`introai.language.text`.
"""

from __future__ import annotations

import math
import random
from collections.abc import Mapping, Sequence

from introai.language.text import END, START

Counts = dict[tuple[str, ...], dict[str, int]]


# --- lesson 9.1 ---------------------------------------------------------------------------


def ngram_counts(sentences: Sequence[Sequence[str]], n: int) -> Counts:
    """``{context: {word: count}}``: a context is the tuple of the *n* − 1 tokens before.

    Each sentence is padded with *n* − 1 START tokens in front and one END at the back;
    every token after the padding is counted once, END included. ``n < 1`` raises a
    ValueError.
    """
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")
    counts: Counts = {}
    for sentence in sentences:
        tokens = [START] * (n - 1) + list(sentence) + [END]
        for i in range(n - 1, len(tokens)):
            context = tuple(tokens[i - n + 1 : i])
            following = counts.setdefault(context, {})
            following[tokens[i]] = following.get(tokens[i], 0) + 1
    return counts


def next_word_probs(
    counts: Mapping, context: Sequence[str], vocabulary: Sequence[str], k: float = 0.0
) -> dict[str, float]:
    """``{word: P(word | context)}`` for every word of ``vocabulary``, in its order.

    P = (count + k) / (total of the context + k · |vocabulary|). A context never seen with
    k = 0 raises a ValueError; with k > 0 it gives the uniform distribution.
    """
    following = counts.get(tuple(context), {})
    total = sum(following.values())
    if total == 0 and k == 0:
        raise ValueError(f"the context {tuple(context)!r} was never seen in training")
    denominator = total + k * len(vocabulary)
    return {word: (following.get(word, 0) + k) / denominator for word in vocabulary}


def with_temperature(probs: Mapping[str, float], temperature: float) -> dict[str, float]:
    """p^(1/T) normalized, in the same order; zeros stay zero. T ≤ 0 raises a ValueError.

    Dividing by the largest probability first keeps very small temperatures from
    underflowing to zero everywhere.
    """
    if temperature <= 0:
        raise ValueError(f"the temperature must be positive, got {temperature}")
    top = max(probs.values())
    powered = {w: (p / top) ** (1 / temperature) if p > 0 else 0.0 for w, p in probs.items()}
    total = sum(powered.values())
    return {w: v / total for w, v in powered.items()}


def generate(
    counts: Mapping,
    n: int,
    vocabulary: Sequence[str],
    rng: random.Random,
    temperature: float = 1.0,
    prompt: Sequence[str] = (),
    max_words: int = 50,
) -> list[str]:
    """The prompt followed by new words, drawn one at a time.

    The context starts as *n* − 1 START tokens followed by the prompt; only its last *n* − 1
    tokens count. Each step takes ``next_word_probs(counts, context, vocabulary)``. With
    temperature 0 it chooses the most probable word (ties: the first in ``vocabulary``) and
    draws nothing; otherwise it draws one word from ``with_temperature(...)`` with one
    ``rng.random()``. It stops at END (not returned) or after ``max_words`` new words.
    """
    history = [START] * (n - 1) + list(prompt)
    out = list(prompt)
    for _ in range(max_words):
        context = tuple(history[len(history) - n + 1 :]) if n > 1 else ()
        probs = next_word_probs(counts, context, vocabulary)
        if temperature == 0:
            word = max(vocabulary, key=lambda w: probs[w])
        else:
            word = _draw(with_temperature(probs, temperature), rng)
        if word == END:
            break
        out.append(word)
        history.append(word)
    return out


def _draw(probs: Mapping[str, float], rng: random.Random) -> str:
    """One word: the first whose cumulative probability exceeds ``rng.random()``."""
    r = rng.random()
    cumulative = 0.0
    last = None
    for word, p in probs.items():
        if p <= 0:
            continue
        cumulative += p
        last = word
        if r < cumulative:
            return word
    return last  # rounding left r just above the total


def perplexity(
    counts: Mapping,
    n: int,
    sentences: Sequence[Sequence[str]],
    vocabulary: Sequence[str],
    k: float = 0.0,
) -> float:
    """exp(−(1/N) Σ ln P) over every token after the padding, END included, START never.

    It returns ``math.inf`` at the first probability 0 (and asks nothing after it). A word
    outside ``vocabulary`` or an empty list of sentences raises a ValueError.
    """
    if not sentences:
        raise ValueError("perplexity needs at least one sentence")
    known = set(vocabulary)
    for sentence in sentences:
        for word in sentence:
            if word not in known:
                raise ValueError(f"the word {word!r} is not in the vocabulary")
    log_sum, size = 0.0, 0
    for sentence in sentences:
        tokens = [START] * (n - 1) + list(sentence) + [END]
        for i in range(n - 1, len(tokens)):
            p = next_word_probs(counts, tokens[i - n + 1 : i], vocabulary, k)[tokens[i]]
            if p == 0:
                return math.inf
            log_sum += math.log(p)
            size += 1
    return math.exp(-log_sum / size)


# --- lesson 9.2 ---------------------------------------------------------------------------


def check_report(facts, register: Mapping) -> str:
    """``"consistent"``, ``"contradicted"`` or ``"unverifiable"``.

    Unverifiable when ``facts.robot`` is None or not in ``register``. Consistent when the
    symptoms equal the register's and ``facts.repairs`` is exactly the register's repair,
    once. Anything else contradicts the register.
    """
    if facts.robot is None or facts.robot not in register:
        return "unverifiable"
    record = register[facts.robot]
    same = set(facts.symptoms) == set(record.symptoms) and list(facts.repairs) == [record.repair]
    return "consistent" if same else "contradicted"


def form_shares(samples: Sequence[Sequence[str]], groups: Mapping[str, set]) -> dict[str, float]:
    """``{group: share}`` over the samples that use the words of exactly one group.

    Samples with no such word, or with words of two groups, are skipped. Every group gets a
    share, 0.0 included. No counted sample raises a ValueError.
    """
    tally = dict.fromkeys(groups, 0)
    for sample in samples:
        tokens = set(sample)
        used = [name for name, forms in groups.items() if tokens & set(forms)]
        if len(used) == 1:
            tally[used[0]] += 1
    counted = sum(tally.values())
    if counted == 0:
        raise ValueError("no sample uses the words of exactly one group")
    return {name: count / counted for name, count in tally.items()}


def longest_copy(generated: Sequence[str], training: Sequence[Sequence[str]]) -> int:
    """The length of the longest run of consecutive tokens of ``generated`` that appears,
    consecutively, inside one training sentence (runs never join two sentences)."""
    best = 0
    for sentence in training:
        # run[j] = the length of the common run ending at generated[i] and sentence[j]
        previous = [0] * (len(sentence) + 1)
        for token in generated:
            current = [0] * (len(sentence) + 1)
            for j, word in enumerate(sentence, 1):
                if word == token:
                    current[j] = previous[j - 1] + 1
                    best = max(best, current[j])
            previous = current
    return best
