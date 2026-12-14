"""Lesson 9.1: generative and language models.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: bigram probabilities, temperature and perplexity, by hand.
Part B: implement ngram_counts, next_word_probs, with_temperature, generate and perplexity.

Check your work from the repository root:

    uv run pytest modules/09_modern_ai/01_language_models
"""

import math

# ---------------------------------------------------------------------------------------
# Part A: the exercises in "Your turn". Numbers rounded to three decimal places, e.g.
# 0.123.
# ---------------------------------------------------------------------------------------

P_DOCK_AFTER_PICK: float | None = None  # P(dock | pick) in the exercise logs, no smoothing
P_PICK_AFTER_CHARGE_SMOOTHED: float | None = None  # P(pick | charge) with add-1 smoothing

P_PICK_COLD: float | None = None  # P(pick) after start at temperature 0.5
P_PICK_HOT: float | None = None  # P(pick) after start at temperature 2

PERPLEXITY: float | None = None  # perplexity of the first test log, without smoothing
PERPLEXITY_SMOOTHED: float | None = None  # perplexity of the second test log, with add-1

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
    raise NotImplementedError(
        "TODO: implement ngram_counts in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def next_word_probs(counts: dict, context, vocabulary: list, k: float = 0.0) -> dict:
    """{word: P(word | context)} for every word of vocabulary, in its order.

    P = (count + k) / (total of the context + k · len(vocabulary)). A context never seen,
    with k = 0, raises a ValueError; with k > 0 it gives the uniform distribution.
    """
    raise NotImplementedError(
        "TODO: implement next_word_probs in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def with_temperature(probs: dict, temperature: float) -> dict:
    """p ** (1 / temperature) for every word, normalized to sum to 1, in the same order.

    Zeros stay zero. A temperature of 0 or below raises a ValueError.
    """
    raise NotImplementedError(
        "TODO: implement with_temperature in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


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
    raise NotImplementedError(
        "TODO: implement generate in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def perplexity(counts: dict, n: int, sentences: list, vocabulary: list, k: float = 0.0) -> float:
    """exp(−(1/N) · Σ ln P) over every token after the padding, END included, START never.

    It returns math.inf as soon as a probability is 0. A word outside vocabulary, or an
    empty list of sentences, raises a ValueError.
    """
    raise NotImplementedError(
        "TODO: implement perplexity in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
