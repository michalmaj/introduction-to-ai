"""Alternative: with_temperature as a softmax of ln p / T, with the largest value subtracted.

exp(ln p / T − m) / Σ exp(ln q / T − m) is p ** (1/T) / Σ q ** (1/T); subtracting the
largest m keeps very small temperatures from underflowing to 0 everywhere.
"""

import math

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

P_DOCK_AFTER_PICK: float | None = 0.6
P_PICK_AFTER_CHARGE_SMOOTHED: float | None = 0.25

P_PICK_COLD: float | None = 0.9
P_PICK_HOT: float | None = 0.634

PERPLEXITY: float | None = 1.821
PERPLEXITY_SMOOTHED: float | None = 3.078


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a sentence is a list of tokens (strings) without START or END;
#   - a vocabulary is a list: the training words in sorted order, then END (never START);
#   - counts is a dict {context: {word: count}}, where a context is a tuple of n − 1 tokens;
#   - all randomness comes from the rng you are given;
#   - no function changes its arguments.
# ---------------------------------------------------------------------------------------

START = "<s>"  # the token before the first word: a context, never predicted
END = "</s>"  # the token after the last word: predicted like a word


def ngram_counts(sentences: list, n: int) -> dict:
    """{context: {word: count}} for n-grams of the sentences.

    Each sentence is padded with n − 1 START tokens in front and one END at the back. Every
    token after the padding is counted once, END included, under the tuple of the n − 1
    tokens before it (the empty tuple for n = 1). n < 1 raises a ValueError.
    """
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")
    counts = {}
    for sentence in sentences:
        tokens = [START] * (n - 1) + list(sentence) + [END]
        for i in range(n - 1, len(tokens)):
            context = tuple(tokens[i - n + 1 : i])
            following = counts.setdefault(context, {})
            following[tokens[i]] = following.get(tokens[i], 0) + 1
    return counts


def next_word_probs(counts: dict, context, vocabulary: list, k: float = 0.0) -> dict:
    """{word: P(word | context)} for every word of vocabulary, in its order.

    P = (count + k) / (total of the context + k · len(vocabulary)). A context never seen,
    with k = 0, raises a ValueError; with k > 0 it gives the uniform distribution.
    """
    following = counts.get(tuple(context), {})
    total = sum(following.values())
    if total == 0 and k == 0:
        raise ValueError(f"the context {tuple(context)} was never seen")
    denominator = total + k * len(vocabulary)
    return {word: (following.get(word, 0) + k) / denominator for word in vocabulary}


def with_temperature(probs: dict, temperature: float) -> dict:
    """p ** (1 / temperature) for every word, normalized to sum to 1, in the same order.

    Zeros stay zero. A temperature of 0 or below raises a ValueError.
    """
    if temperature <= 0:
        raise ValueError(f"the temperature must be positive, got {temperature}")
    logs = {word: math.log(p) / temperature for word, p in probs.items() if p > 0}
    top = max(logs.values())
    powered = {word: math.exp(logs[word] - top) if word in logs else 0.0 for word in probs}
    total = sum(powered.values())
    return {word: value / total for word, value in powered.items()}


def generate(
    counts: dict,
    n: int,
    vocabulary: list,
    rng,
    temperature: float = 1.0,
    prompt=(),
    max_words: int = 50,
) -> list:
    """The prompt followed by new words, one at a time.

    The context starts as n − 1 START tokens followed by the prompt; only its last n − 1
    tokens count. Each step takes next_word_probs(counts, context, vocabulary) (k = 0).
    With temperature 0 it takes the most probable word, a tie going to the first in
    vocabulary, and draws nothing; otherwise it draws one word from
    with_temperature(probs, temperature) with rng. It stops at END (not returned) or after
    max_words new words. rng is a random.Random.
    """
    history = [START] * (n - 1) + list(prompt)
    words = list(prompt)
    for _ in range(max_words):
        context = history[len(history) - (n - 1) :] if n > 1 else []
        probs = next_word_probs(counts, context, vocabulary)
        if temperature == 0:
            word = max(vocabulary, key=lambda w: probs[w])
        else:
            tempered = with_temperature(probs, temperature)
            word = draw(tempered, rng)
        if word == END:
            break
        words.append(word)
        history.append(word)
    return words


def draw(probs: dict, rng) -> str:
    """One word: the first whose running total of probabilities passes rng.random()."""
    r = rng.random()
    total = 0.0
    last = None
    for word, p in probs.items():
        if p > 0:
            total += p
            last = word
            if r < total:
                return word
    return last


def perplexity(counts: dict, n: int, sentences: list, vocabulary: list, k: float = 0.0) -> float:
    """exp(−(1/N) · Σ ln P) over every token after the padding, END included, START never.

    It returns math.inf as soon as a probability is 0. A word outside vocabulary, or an
    empty list of sentences, raises a ValueError.
    """
    if not sentences:
        raise ValueError("perplexity needs at least one sentence")
    known = set(vocabulary)
    for sentence in sentences:
        for word in sentence:
            if word not in known:
                raise ValueError(f"the word {word!r} is not in the vocabulary")
    log_sum = 0.0
    size = 0
    for sentence in sentences:
        tokens = [START] * (n - 1) + list(sentence) + [END]
        for i in range(n - 1, len(tokens)):
            p = next_word_probs(counts, tokens[i - n + 1 : i], vocabulary, k)[tokens[i]]
            if p == 0:
                return math.inf
            log_sum += math.log(p)
            size += 1
    return math.exp(-log_sum / size)
