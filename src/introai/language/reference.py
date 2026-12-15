"""Reference versions of what the student writes in lessons 9.1–9.4.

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

Lesson 9.3, byte pair encoding on characters:

- :func:`pair_counts` counts neighbouring symbols, weighted by the count of each word;
- :func:`merge_pair` joins every occurrence of one pair in a word;
- :func:`learn_bpe` learns the merge rules;
- :func:`encode` splits a word with the rules.

Lesson 9.4, checking answers against a source of truth:

- :func:`exact_match` and :func:`token_f1` compare an answer with the reference answer;
- :func:`penalized_score` scores outcomes with a penalty for wrong answers;
- :func:`calibration_table` compares confidence with accuracy, bin by bin.

The conventions (tokens, :data:`~introai.language.text.START`,
:data:`~introai.language.text.END`, vocabularies) are in :mod:`introai.language.text`.
"""

from __future__ import annotations

import math
import random
from collections.abc import Mapping, Sequence

from introai.language.bpe import END_OF_WORD
from introai.language.text import END, PUNCTUATION, START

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


# --- lesson 9.3 ---------------------------------------------------------------------------


def pair_counts(words: Mapping[tuple[str, ...], int]) -> dict[tuple[str, str], int]:
    """``{(left, right): count}`` over every pair of neighbouring symbols of every word
    of ``{word as a tuple of symbols: count}``, each weighted by the word's count."""
    counts: dict[tuple[str, str], int] = {}
    for symbols, count in words.items():
        for pair in zip(symbols, symbols[1:]):
            counts[pair] = counts.get(pair, 0) + count
    return counts


def merge_pair(symbols: Sequence[str], pair: tuple[str, str]) -> tuple[str, ...]:
    """``symbols`` with each occurrence of ``pair`` joined into one symbol.

    The scan goes left to right and occurrences never overlap: ``("a", "a", "a")`` with
    ``("a", "a")`` gives ``("aa", "a")``. Symbols are compared whole.
    """
    left, right = pair
    out: list[str] = []
    i = 0
    while i < len(symbols):
        if i + 1 < len(symbols) and symbols[i] == left and symbols[i + 1] == right:
            out.append(left + right)
            i += 2
        else:
            out.append(symbols[i])
            i += 1
    return tuple(out)


def learn_bpe(word_counts: Mapping[str, int], merges: int) -> list[tuple[str, str]]:
    """The merge rules of BPE on ``{word: count}``, in the order learned.

    Every word starts as its characters followed by END_OF_WORD. Each step counts the
    pairs again, takes the most frequent (ties: the smallest pair), records it and merges
    it in every word. It stops after ``merges`` steps, or earlier when no word has two
    symbols. ``merges < 0`` raises a ValueError.
    """
    if merges < 0:
        raise ValueError(f"the number of merges must not be negative, got {merges}")
    words = {(*word, END_OF_WORD): count for word, count in word_counts.items()}
    rules: list[tuple[str, str]] = []
    for _ in range(merges):
        counts = pair_counts(words)
        if not counts:
            break
        best = min(counts, key=lambda pair: (-counts[pair], pair))
        rules.append(best)
        merged: dict[tuple[str, ...], int] = {}
        for symbols, count in words.items():
            new = merge_pair(symbols, best)
            merged[new] = merged.get(new, 0) + count
        words = merged
    return rules


def encode(word: str, rules: Sequence[tuple[str, str]]) -> list[str]:
    """The pieces of ``word``: its characters and END_OF_WORD, then each rule in order,
    merged with :func:`merge_pair` over the whole word."""
    symbols: tuple[str, ...] = (*word, END_OF_WORD)
    for rule in rules:
        symbols = merge_pair(symbols, tuple(rule))
    return list(symbols)


# --- lesson 9.4 ---------------------------------------------------------------------------


def _without_punctuation(tokens: Sequence[str]) -> list[str]:
    return [t for t in tokens if t not in PUNCTUATION]


def exact_match(answer: Sequence[str], reference: Sequence[str]) -> bool:
    """True when the two token lists are equal once punctuation is dropped."""
    return _without_punctuation(answer) == _without_punctuation(reference)


def token_f1(answer: Sequence[str], reference: Sequence[str]) -> float:
    """F1 of the tokens (punctuation dropped), with common tokens counted as a multiset.

    precision = common / len(answer), recall = common / len(reference),
    F1 = 2PR / (P + R). Both empty give 1.0; one empty or nothing in common gives 0.0.
    """
    answer, reference = _without_punctuation(answer), _without_punctuation(reference)
    if not answer and not reference:
        return 1.0
    left: dict[str, int] = {}
    for token in reference:
        left[token] = left.get(token, 0) + 1
    common = 0
    for token in answer:
        if left.get(token, 0) > 0:
            left[token] -= 1
            common += 1
    if common == 0:
        return 0.0
    precision, recall = common / len(answer), common / len(reference)
    return 2 * precision * recall / (precision + recall)


_OUTCOMES = ("correct", "wrong", "abstained")


def penalized_score(outcomes: Sequence[str], penalty: float) -> float:
    """(correct − penalty · wrong) / number of outcomes; an abstention scores 0.

    An empty list, an outcome other than "correct", "wrong" or "abstained", or a negative
    penalty raise a ValueError.
    """
    if not outcomes:
        raise ValueError("the score needs at least one outcome")
    if penalty < 0:
        raise ValueError(f"the penalty must not be negative, got {penalty}")
    for outcome in outcomes:
        if outcome not in _OUTCOMES:
            raise ValueError(f"an outcome is correct, wrong or abstained, got {outcome!r}")
    correct = sum(1 for o in outcomes if o == "correct")
    wrong = sum(1 for o in outcomes if o == "wrong")
    return (correct - penalty * wrong) / len(outcomes)


def calibration_table(
    confidences: Sequence[float], correct: Sequence[bool], bins: int
) -> list[tuple[float, float, int] | None]:
    """One entry per bin, in order: (mean confidence, accuracy, count), or None when empty.

    A confidence *c* goes to bin ``min(int(c * bins), bins - 1)``, so 1.0 is in the last
    bin. Unequal lengths, a confidence outside [0, 1] or ``bins < 1`` raise a ValueError.
    """
    if bins < 1:
        raise ValueError(f"at least one bin is needed, got {bins}")
    if len(confidences) != len(correct):
        raise ValueError("confidences and correct must have the same length")
    sums = [[0.0, 0, 0] for _ in range(bins)]
    for c, ok in zip(confidences, correct):
        if not 0 <= c <= 1:
            raise ValueError(f"a confidence is between 0 and 1, got {c}")
        row = sums[min(int(c * bins), bins - 1)]
        row[0] += c
        row[1] += bool(ok)
        row[2] += 1
    return [(s / n, k / n, n) if n else None for s, k, n in sums]
