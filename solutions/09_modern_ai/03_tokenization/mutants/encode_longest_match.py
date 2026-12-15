"""Mutant: encode cuts the word into the longest pieces the rules can make, from the left.

Violated requirement: the rules are applied one by one, in the order learned.
Common mistake in the lesson: "The longest known piece".
"""

CAUGHT_BY = ("test_encode_examples",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

MERGES: tuple | None = (("c", "k"), ("o", "ck"), ("ock", "</w>"))

TOKENS: tuple | None = ("d", "ock", "s", "</w>")

TOKEN_RATIO: float | None = 2.571


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a word is split into its characters followed by END_OF_WORD, e.g.
#     "dock" -> ("d", "o", "c", "k", "</w>"); every element is a symbol;
#   - words is a dict {tuple of symbols: count}; word_counts is a dict {word: count};
#   - a pair and a rule are tuples of two symbols, e.g. ("c", "k"); rules are a list of
#     them, in the order learned;
#   - no function changes its arguments.
# ---------------------------------------------------------------------------------------

END_OF_WORD = "</w>"


def pair_counts(words: dict) -> dict:
    """{(left, right): count} over every pair of neighbouring symbols in every word.

    Each pair counts as many times as its word occurs. A word of one symbol has no pairs.
    """
    counts = {}
    for symbols, count in words.items():
        for pair in zip(symbols, symbols[1:]):
            counts[pair] = counts.get(pair, 0) + count
    return counts


def merge_pair(symbols, pair: tuple) -> tuple:
    """symbols with every occurrence of pair joined into one symbol, as a tuple.

    Scan from left to right; occurrences never overlap, so ("a", "a", "a") with ("a", "a")
    gives ("aa", "a"). Compare whole symbols: ("ca", "b") does not contain ("a", "b").
    """
    left, right = pair
    out = []
    i = 0
    while i < len(symbols):
        if i + 1 < len(symbols) and symbols[i] == left and symbols[i + 1] == right:
            out.append(left + right)
            i += 2
        else:
            out.append(symbols[i])
            i += 1
    return tuple(out)


def learn_bpe(word_counts: dict, merges: int) -> list:
    """The merge rules of byte pair encoding, in the order learned.

    Start from every word split into its characters and END_OF_WORD. In each step count
    the pairs again, take the most frequent one (ties: the smallest pair, as Python orders
    tuples of strings), record it and merge it in every word. Stop after merges steps, or
    earlier when no word has two symbols. merges < 0 raises a ValueError.
    """
    if merges < 0:
        raise ValueError(f"the number of merges must not be negative, got {merges}")
    words = {tuple(word) + (END_OF_WORD,): count for word, count in word_counts.items()}
    rules = []
    for _ in range(merges):
        counts = pair_counts(words)
        if not counts:
            break
        best = min(counts, key=lambda pair: (-counts[pair], pair))
        rules.append(best)
        words = {merge_pair(symbols, best): count for symbols, count in words.items()}
    return rules


def encode(word: str, rules: list) -> list:
    """The tokens of word: split it into its characters and END_OF_WORD, then apply the
    rules one by one, in their order, each with merge_pair over the whole word."""
    known = {left + right for left, right in rules}
    symbols = list(word) + [END_OF_WORD]
    out = []
    i = 0
    while i < len(symbols):
        end = i + 1
        for j in range(i + 2, len(symbols) + 1):
            if "".join(symbols[i:j]) in known:
                end = j
        out.append("".join(symbols[i:end]))
        i = end
    return out
