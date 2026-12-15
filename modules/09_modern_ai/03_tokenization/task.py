"""Lesson 9.3: tokenization.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: the merges, the tokens of a word and the language tax, by hand.
Part B: implement pair_counts, merge_pair, learn_bpe and encode.

Check your work from the repository root:

    uv run pytest modules/09_modern_ai/03_tokenization
"""

# ---------------------------------------------------------------------------------------
# Part A: the exercises in "Your turn". A merge is a pair of strings and the merges are a
# tuple of them in the order learned, e.g. (("x", "y"), ("xy", "z")); tokens are a tuple
# of strings, e.g. ("ab", "c</w>"); the ratio is a number rounded to three decimal
# places, e.g. 1.234.
# ---------------------------------------------------------------------------------------

MERGES: tuple | None = None  # the first three merges learned in exercise 1

TOKENS: tuple | None = None  # the tokens of the word in exercise 2

TOKEN_RATIO: float | None = None  # Polish tokens / English tokens in exercise 3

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
    raise NotImplementedError(
        "TODO: implement pair_counts in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def merge_pair(symbols, pair: tuple) -> tuple:
    """symbols with every occurrence of pair joined into one symbol, as a tuple.

    Scan from left to right; occurrences never overlap, so ("a", "a", "a") with ("a", "a")
    gives ("aa", "a"). Compare whole symbols: ("ca", "b") does not contain ("a", "b").
    """
    raise NotImplementedError(
        "TODO: implement merge_pair in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def learn_bpe(word_counts: dict, merges: int) -> list:
    """The merge rules of byte pair encoding, in the order learned.

    Start from every word split into its characters and END_OF_WORD. In each step count
    the pairs again, take the most frequent one (ties: the smallest pair, as Python orders
    tuples of strings), record it and merge it in every word. Stop after merges steps, or
    earlier when no word has two symbols. merges < 0 raises a ValueError.
    """
    raise NotImplementedError(
        "TODO: implement learn_bpe in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def encode(word: str, rules: list) -> list:
    """The tokens of word: split it into its characters and END_OF_WORD, then apply the
    rules one by one, in their order, each with merge_pair over the whole word."""
    raise NotImplementedError(
        "TODO: implement encode in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
