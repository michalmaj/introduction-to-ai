"""Alternative: learn_bpe keeps the pair counts between steps.

After a merge only the words that contained the pair change, so it subtracts their old
pairs and adds their new ones instead of counting every word again. The rules are the
same; on a large text it is much faster. The package's introai.language.bpe.learn works
this way.
"""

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
    counts = pair_counts(words)
    rules = []
    for _ in range(merges):
        live = [pair for pair, count in counts.items() if count > 0]
        if not live:
            break
        best = min(live, key=lambda pair: (-counts[pair], pair))
        rules.append(best)
        changed = {}
        for symbols, count in words.items():
            if best not in zip(symbols, symbols[1:]):
                changed[symbols] = count
                continue
            for pair in zip(symbols, symbols[1:]):
                counts[pair] -= count
            merged = merge_pair(symbols, best)
            for pair in zip(merged, merged[1:]):
                counts[pair] = counts.get(pair, 0) + count
            changed[merged] = count
        words = changed
    return rules


def encode(word: str, rules: list) -> list:
    """The tokens of word: split it into its characters and END_OF_WORD, then apply the
    rules one by one, in their order, each with merge_pair over the whole word."""
    symbols = tuple(word) + (END_OF_WORD,)
    for rule in rules:
        symbols = merge_pair(symbols, rule)
    return list(symbols)
