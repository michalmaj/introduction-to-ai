"""Self-check for lesson 9.3: tokenization.

Run from the repository root:

    uv run pytest modules/09_modern_ai/03_tokenization

Part A answers are compared with the course's: the merges and the tokens exactly, the
ratio within ±0.002. Part B is compared with hand-made cases for every rule, and then with
the course's byte pair encoding on the words of the service reports: the learned rules and
the tokens of every word must be the same.
"""

import pytest

from introai.language.bpe import END_OF_WORD, Tokenizer, learn, word_counts
from introai.language.examples import (
    TOKEN_RATIO_EXERCISE,
    bpe_exercise,
    bpe_worked,
    encode_exercise,
    encode_worked,
)
from introai.language.reports import reports_train
from introai.language.text import words
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 5_000_000  # lines executed in task.py during one call

W = "</w>"


def guarded(impl, name, thunk):
    """Run thunk() (which calls impl.<name>). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return thunk()
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except (IndexError, KeyError, TypeError, ValueError, AttributeError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}) on an ordinary case. words is a "
            "dict {tuple of symbols: count}, word_counts a dict {word: count}, a pair or a "
            "rule a tuple of two strings, and rules a list of them."
        )
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). "
            "Either a loop never ends, or the function repeats far more work than it needs: "
            "merge_pair moves forward by two symbols after a merge and by one otherwise, and "
            "learn_bpe stops when pair_counts finds no pair."
        )
    pytest.fail(failure, pytrace=False)


def run(impl, name, *args):
    return guarded(impl, name, lambda: getattr(impl, name)(*args))


def raises_value_error(impl, name, *args):
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = getattr(impl, name)(*args)
    except ValueError:
        return True
    except NotImplementedError as error:
        pytest.fail(str(error), pytrace=False)
    except Exception as error:  # noqa: BLE001 — any other crash becomes the hint
        pytest.fail(f"{name} raised {type(error).__name__} ({error}): raise a ValueError",
                    pytrace=False)  # fmt: skip
    return got


def as_symbols(got, name):
    """A tuple or list of strings, as a tuple; anything else fails with a hint."""
    if not isinstance(got, tuple | list) or not all(isinstance(s, str) for s in got):
        pytest.fail(f"{name} returned {got!r:.80}: return the symbols as a tuple (or a list) "
                    "of strings", pytrace=False)  # fmt: skip
    return tuple(got)


def as_rules(got):
    """A list of pairs of strings, as a list of tuples; anything else fails with a hint."""
    if not isinstance(got, list | tuple) or not all(
        isinstance(rule, tuple | list) and len(rule) == 2 and all(isinstance(s, str) for s in rule)
        for rule in got
    ):
        pytest.fail(f"learn_bpe returned {got!r:.80}: return a list of rules, each a tuple of "
                    'two strings such as ("c", "k")', pytrace=False)  # fmt: skip
    return [tuple(rule) for rule in got]


# --- Part A -----------------------------------------------------------------------------


def a_pair(value):
    return (isinstance(value, tuple | list) and len(value) == 2
            and all(isinstance(s, str) for s in value))  # fmt: skip


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    merges = impl.MERGES
    if merges is None:
        pytest.fail("Part A: fill in MERGES", pytrace=False)
    if not isinstance(merges, tuple | list) or not all(a_pair(m) for m in merges):
        pytest.fail('Part A: MERGES is a tuple of pairs of strings, e.g. (("x", "y"), '
                    '("xy", "z")) for two merges', pytrace=False)  # fmt: skip
    expected = [tuple(rule) for rule in bpe_exercise().rules()]
    if len(merges) != len(expected):
        pytest.fail(f"Part A: MERGES has {len(expected)} merges, the first ones learned",
                    pytrace=False)  # fmt: skip
    wrong = sum(tuple(m) != e for m, e in zip(merges, expected))
    tokens = impl.TOKENS
    if tokens is None:
        pytest.fail("Part A: fill in TOKENS", pytrace=False)
    if not isinstance(tokens, tuple | list) or not all(isinstance(t, str) for t in tokens):
        pytest.fail('Part A: TOKENS is a tuple of strings, e.g. ("ab", "c</w>"); keep the end '
                    "of word marker </w> where it is", pytrace=False)  # fmt: skip
    ex = encode_exercise()
    wrong += tuple(tokens) != tuple(ex.encodings()[0])
    ratio = impl.TOKEN_RATIO
    if ratio is None:
        pytest.fail("Part A: fill in TOKEN_RATIO", pytrace=False)
    if isinstance(ratio, bool) or not isinstance(ratio, int | float):
        pytest.fail("Part A: TOKEN_RATIO is a number such as 1.234", pytrace=False)
    pl_words, pl_rate, en_words, en_rate = TOKEN_RATIO_EXERCISE
    wrong += abs(ratio - pl_words * pl_rate / (en_words * en_rate)) > 0.002
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 5 answers are not right yet (each of the three merges "
            "counts as one). Count each pair as many times as its word occurs, count again "
            "after every merge, break ties by the smallest pair, and remember </w>; encode "
            "with the rules in their order, each over the whole word; the number of tokens "
            "is the number of words times tokens per word.",
            pytrace=False,
        )


# --- Part B: END_OF_WORD and pair_counts --------------------------------------------------


def test_end_of_word_matches_the_course(impl):
    if getattr(impl, "END_OF_WORD", None) != END_OF_WORD:
        pytest.fail(f"END_OF_WORD must be {END_OF_WORD!r}, as in the lesson", pytrace=False)


def check_pairs(impl, words_, expected, why):
    got = run(impl, "pair_counts", words_)
    if not isinstance(got, dict):
        pytest.fail(f"pair_counts returned {got!r:.60}: return a dict {{(left, right): count}}",
                    pytrace=False)  # fmt: skip
    got = {tuple(pair): count for pair, count in got.items() if count}
    if got != expected:
        pytest.fail(f"pair_counts({words_}) returned {got}; expected {expected}: {why}",
                    pytrace=False)  # fmt: skip


def test_pair_counts_examples(impl):
    check_pairs(impl, {("a", "b", "c"): 2, ("b", "c"): 3}, {("a", "b"): 2, ("b", "c"): 5},
                "each pair counts as many times as its word occurs, and the same pair in two "
                "words adds up")  # fmt: skip
    check_pairs(impl, {("a", "a", "a"): 1}, {("a", "a"): 2},
                "a word a a a has two neighbouring pairs (a, a)")  # fmt: skip
    check_pairs(impl, {("ab" + W,): 4, ("x", W): 1}, {("x", W): 1},
                "a word of one symbol has no pairs")  # fmt: skip
    worked = bpe_worked().start()
    got = run(impl, "pair_counts", worked)
    if not isinstance(got, dict) or got.get(("c", "k")) != 12 or got.get(("p", "i")) != 7:
        pytest.fail("on the words of the worked example pair_counts must give (c, k) 12 and "
                    "(p, i) 7: pick 4 + picked 3 + dock 3 + docked 2 = 12",
                    pytrace=False)  # fmt: skip


# --- Part B: merge_pair -------------------------------------------------------------------


def check_merge(impl, symbols, pair, expected, why):
    got = as_symbols(run(impl, "merge_pair", symbols, pair), "merge_pair")
    if got != expected:
        pytest.fail(f"merge_pair({symbols}, {pair}) returned {got}; expected {expected}: {why}",
                    pytrace=False)  # fmt: skip


def test_merge_pair_examples(impl):
    check_merge(impl, ("a", "b", "c", "a", "b"), ("a", "b"), ("ab", "c", "ab"),
                "join every occurrence of the pair")  # fmt: skip
    check_merge(impl, ("a", "a", "a"), ("a", "a"), ("aa", "a"),
                "scan from the left: the first two a are joined, the third has no partner "
                "left")  # fmt: skip
    check_merge(impl, ("a", "a", "a", "a"), ("a", "a"), ("aa", "aa"),
                "occurrences never overlap")  # fmt: skip
    check_merge(impl, ("ca", "b"), ("a", "b"), ("ca", "b"),
                "compare whole symbols: the symbol ca is not the symbol a, even though the "
                "text ca ends with a")  # fmt: skip
    check_merge(impl, ("d", "o", "ck" + W), ("c", "k"), ("d", "o", "ck" + W),
                "the pair is not in the word, so nothing changes")  # fmt: skip
    check_merge(impl, ["p", "i", "ck", W], ("ck", W), ("p", "i", "ck" + W),
                "a list of symbols works the same as a tuple")  # fmt: skip


# --- Part B: learn_bpe --------------------------------------------------------------------


def check_learn(impl, counts, merges, expected, why):
    got = as_rules(run(impl, "learn_bpe", counts, merges))
    if got != expected:
        pytest.fail(f"learn_bpe({counts}, {merges}) returned {got}; expected {expected}: {why}",
                    pytrace=False)  # fmt: skip


def test_learn_bpe_examples(impl):
    test_pair_counts_examples(impl)
    test_merge_pair_examples(impl)
    check_learn(impl, {"ab": 2, "b": 3}, 1, [("b", W)],
                "every word ends with </w>: the word b has the pair (b, </w>) too, and it "
                "occurs 2 + 3 = 5 times")  # fmt: skip
    check_learn(impl, {"bca": 1}, 1, [("a", W)],
                "all three pairs occur once; the tie goes to the smallest pair (a, </w>), not "
                "the first one seen (b, c) nor the largest (c, a)")  # fmt: skip
    check_learn(impl, {"aba": 1}, 3, [("a", W), ("a", "b"), ("ab", "a" + W)],
                "count the pairs again after every merge: after two merges the word is "
                "ab a</w>, and its only pair is (ab, a</w>)")  # fmt: skip
    check_learn(impl, bpe_worked().counts, 3, [("c", "k"), ("ck", W), ("p", "i")],
                "the worked example of the lesson; in step 2 three pairs have 7")  # fmt: skip
    check_learn(impl, {"pick": 1}, 0, [], "0 merges learn no rule")
    got = raises_value_error(impl, "learn_bpe", {"pick": 1}, -1)
    if got is not True:
        pytest.fail(f"learn_bpe({{'pick': 1}}, -1) returned {got!r:.60}: a negative number of "
                    "merges raises a ValueError", pytrace=False)  # fmt: skip


def test_learn_bpe_stops(impl):
    check_learn(impl, {"ab": 1}, 10, [("a", "b"), ("ab", W)],
                "after two merges the word is one symbol ab</w> and there is no pair left: "
                "stop early")  # fmt: skip
    check_learn(impl, {"a": 3, "b": 1}, 5, [("a", W), ("b", W)],
                "one-letter words have one pair each, with </w>")  # fmt: skip


# --- Part B: encode -----------------------------------------------------------------------


def check_encode(impl, word, rules, expected, why):
    got = as_symbols(run(impl, "encode", word, rules), "encode")
    if got != tuple(expected):
        pytest.fail(f"encode({word!r}, {rules}) returned {list(got)}; expected {expected}: "
                    f"{why}", pytrace=False)  # fmt: skip


def test_encode_examples(impl):
    test_merge_pair_examples(impl)
    worked = encode_worked()
    rules = list(worked.rules)
    for word, expected in zip(worked.words, worked.encodings(), strict=True):
        check_encode(impl, word, rules, expected, "the worked example of the lesson")
    check_encode(impl, "żck", [("c", "k"), ("ck", W)], ["ż", "ck" + W],
                 "a character no rule mentions stays a token of its own")  # fmt: skip
    check_encode(impl, "ab", [], ["a", "b", W], "without rules a word is its characters and </w>")
    check_encode(impl, "abc", [("b", "c"), ("a", "b")], ["a", "bc", W],
                 "apply the rules in their order: (b, c) comes first, and then a and bc are no "
                 "longer the pair (a, b). Do not look for the longest known piece")  # fmt: skip


def test_encode_round_trip(impl):
    test_encode_examples(impl)
    reports = reports_train()
    counts = word_counts(words(r.pl) for r in reports) + word_counts(words(r.en) for r in reports)
    rules = learn(counts, 100)
    got = guarded(impl, "encode", lambda: {w: impl.encode(w, rules) for w in counts})
    for word, pieces in got.items():
        pieces = as_symbols(pieces, "encode")
        if "".join(pieces) != word + W or not pieces[-1].endswith(W):
            pytest.fail(f"encode({word!r}, …) returned {list(pieces)}: joined together, the "
                        "tokens must give the word followed by </w>", pytrace=False)  # fmt: skip


# --- Part B: the tokenizer on the service reports -----------------------------------------


def test_tokenizer_on_reports(impl):
    test_pair_counts_examples(impl)
    test_merge_pair_examples(impl)
    test_encode_examples(impl)
    for language in ("pl", "en"):
        counts = word_counts(words(getattr(r, language)) for r in reports_train())
        expected = learn(counts, 100)
        got = as_rules(run(impl, "learn_bpe", dict(counts), 100))
        if got != expected:
            same = [a == b for a, b in zip(got, expected)] + [False]
            first = same.index(False)
            pytest.fail(f"on the words of the {language} reports learn_bpe differs from the "
                        f"course's from merge {first + 1}: {got[first:first + 1]} against "
                        f"{expected[first:first + 1]}", pytrace=False)  # fmt: skip
        tokenizer = Tokenizer(expected)
        got = guarded(impl, "encode", lambda: {w: impl.encode(w, expected) for w in counts})  # noqa: B023
        for word, pieces in got.items():
            if tuple(as_symbols(pieces, "encode")) != tuple(tokenizer.encode(word)):
                pytest.fail(f"encode({word!r}, the 100 rules of the {language} reports) "
                            f"returned {list(pieces)}; the course's tokenizer gives "
                            f"{tokenizer.encode(word)}", pytrace=False)  # fmt: skip


def test_inputs_unchanged(impl):
    words_ = {("a", "b", "c"): 2, ("b", "c"): 3}
    symbols = ["a", "b", "a", "b"]
    counts = {"pick": 4, "dock": 3}
    rules = [("c", "k"), ("ck", W)]
    run(impl, "pair_counts", words_)
    run(impl, "merge_pair", symbols, ("a", "b"))
    run(impl, "learn_bpe", counts, 5)
    run(impl, "encode", "dock", rules)
    if (
        words_ != {("a", "b", "c"): 2, ("b", "c"): 3}
        or symbols != ["a", "b", "a", "b"]
        or counts != {"pick": 4, "dock": 3}
        or rules != [("c", "k"), ("ck", W)]
    ):
        pytest.fail("a function changed a list or dict it was given: build new tuples, lists "
                    "and dicts instead of changing the ones you get", pytrace=False)  # fmt: skip


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
