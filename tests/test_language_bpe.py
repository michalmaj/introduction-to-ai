"""The package's fast BPE, checked against the reference functions of lesson 9.3."""

from collections import Counter

import pytest

from introai.language import reference
from introai.language.bpe import END_OF_WORD, Tokenizer, is_word, learn, word_counts
from introai.language.reports import reports_test, reports_train
from introai.language.text import words
from introai.language.texts import course_sentences, split

W = END_OF_WORD


@pytest.fixture(scope="module")
def report_words():
    """{language: Counter of the words of every report}."""
    every = reports_train() + reports_test()
    return {lang: word_counts(words(getattr(r, lang)) for r in every) for lang in ("pl", "en")}


@pytest.fixture(scope="module")
def course():
    """{language: (training word counts, every word type of the text, 1000 rules)}."""
    out = {}
    for lang in ("pl", "en"):
        sentences = course_sentences(lang)
        train, _ = split(sentences)
        counts = word_counts(train)
        out[lang] = (counts, sorted(word_counts(sentences)), learn(counts, 1000))
    return out


def test_is_word():
    assert is_word("robot") and is_word("robot's") and is_word("żółw")
    assert not is_word(".") and not is_word("?") and not is_word("r-0102")


def test_word_counts_skips_punctuation_and_ids():
    sentences = [["robot", "r-0102", ".", "robot", "jedzie", "."], ["stop", "!"]]
    assert word_counts(sentences) == Counter({"robot": 2, "jedzie": 1, "stop": 1})


def test_learn_matches_the_reference_on_the_report_words(report_words):
    for counts in report_words.values():
        rules = learn(counts, 100_000)
        assert rules == reference.learn_bpe(counts, 100_000)
        assert len(rules) > 100  # it ran until every word was one symbol


def test_learn_matches_the_reference_on_a_course_sample():
    for lang in ("pl", "en"):
        train, _ = split(course_sentences(lang))
        counts = word_counts(train[:1000])
        assert learn(counts, 200) == reference.learn_bpe(counts, 200)


def test_learn_hand_cases():
    assert learn({"pick": 4, "picked": 3, "dock": 3, "docked": 2}, 3) == [
        ("c", "k"), ("ck", W), ("p", "i"),
    ]  # fmt: skip
    assert learn({"bca": 1}, 1) == [("a", W)]
    assert learn({"aba": 1}, 3) == [("a", W), ("a", "b"), ("ab", "a" + W)]
    assert learn({"ab": 1}, 10) == [("a", "b"), ("ab", W)]
    assert learn({"aaaa": 1, "aa": 2}, 10) == reference.learn_bpe({"aaaa": 1, "aa": 2}, 10)
    assert learn({}, 5) == []
    with pytest.raises(ValueError):
        learn({"a": 1}, -1)


def test_learn_leaves_its_input_unchanged():
    counts = Counter({"pick": 4, "dock": 3})
    learn(counts, 5)
    assert counts == Counter({"pick": 4, "dock": 3})


def test_encode_matches_the_reference(report_words, course):
    for lang in ("pl", "en"):
        _, types, rules = course[lang]
        tokenizer = Tokenizer(rules)
        every = sorted(set(report_words["pl"]) | set(report_words["en"]) | set(types))
        for word in every:
            assert tokenizer.encode(word) == reference.encode(word, rules), word


def test_encode_continues_after_the_last_rule_applied():
    # (abc, </w>) comes before (ab, c), so in order it is tried while there is no abc yet.
    # Taking the lowest rank present at every step would apply it after (ab, c) as well.
    rules = [("a", "b"), ("b", "c"), ("a", "bc"), ("abc", W), ("ab", "c")]
    assert reference.encode("abc", rules) == ["abc", W]
    assert Tokenizer(rules).encode("abc") == ["abc", W]


def test_encode_applies_a_repeated_rule_again():
    rules = [("a", "b"), ("b", "c"), ("a", "b")]
    assert Tokenizer(rules).encode("abc") == reference.encode("abc", rules) == ["ab", "c", W]


def test_encode_hand_cases():
    tokenizer = Tokenizer([("c", "k"), ("ck", W), ("p", "i")])
    assert tokenizer.encode("picking") == ["pi", "ck", "i", "n", "g", W]
    assert tokenizer.encode("dock") == ["d", "o", "ck" + W]
    assert tokenizer.encode("żck") == ["ż", "ck" + W]
    assert Tokenizer([]).encode("ab") == ["a", "b", W]
    assert Tokenizer([("b", "c"), ("a", "b")]).encode("abc") == ["a", "bc", W]
    tokenizer.encode("dock").append("x")  # a copy: the cache stays as it was
    assert tokenizer.encode("dock") == ["d", "o", "ck" + W]


def test_pieces_give_the_word_back(course):
    for lang in ("pl", "en"):
        _, types, rules = course[lang]
        tokenizer = Tokenizer(rules)
        for word in types:
            pieces = tokenizer.encode(word)
            assert "".join(pieces)[: -len(W)] == word
            assert pieces[-1].endswith(W)
            assert not any(p.endswith(W) for p in pieces[:-1])


def test_tokens_and_words_round_trip():
    tokenizer = Tokenizer([("c", "k"), ("ck", W), ("p", "i")])
    sentence = ["robot", "r-0102", "picks", "a", "dock", ",", "stop", "."]
    tokens = tokenizer.tokens(sentence)
    assert tokens[:4] == ["r", "o", "b", "o"]
    assert "r-0102" in tokens and tokens[-1] == "."
    assert tokenizer.words(tokens) == sentence
    assert tokenizer.tokens(sentence) == tokens


def test_words_closes_an_unfinished_word():
    tokenizer = Tokenizer([])
    assert tokenizer.words(["d", "o", ".", "c", "k"]) == ["do", ".", "ck"]
    assert tokenizer.words([W, "a" + W]) == ["a"]  # a marker alone ends no word


def test_tokens_per_word():
    tokenizer = Tokenizer([("c", "k"), ("ck", W)])
    # dock: d, o, ck</w> (3); ab: a, b, </w> (3); pick: p, i, ck</w> (3); a: a, </w> (2)
    assert tokenizer.tokens_per_word(Counter({"dock": 2, "a": 2})) == 2.5
    assert Tokenizer([]).tokens_per_word({"ab": 1}) == 3.0
    with pytest.raises(ValueError):
        tokenizer.tokens_per_word({})


def test_rules_are_kept_in_order():
    rules = [("c", "k"), ("ck", W)]
    tokenizer = Tokenizer(rules)
    rules.append(("p", "i"))
    assert tokenizer.rules == [("c", "k"), ("ck", W)]
