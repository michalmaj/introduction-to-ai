"""Reference versions of what the student writes in lessons 9.1–9.4."""

import math
import random

import pytest

from introai.language.bpe import END_OF_WORD
from introai.language.reference import (
    calibration_table,
    check_report,
    encode,
    exact_match,
    form_shares,
    generate,
    learn_bpe,
    longest_copy,
    merge_pair,
    next_word_probs,
    ngram_counts,
    pair_counts,
    penalized_score,
    perplexity,
    token_f1,
    with_temperature,
)
from introai.language.reports import Facts, Record
from introai.language.text import END, PUNCTUATION, START, vocabulary_of, words

LOGS = [s.split() for s in ("start pick pick dock", "start charge pick dock", "start pick dock")]
VOCAB = vocabulary_of(LOGS)


# --- ngram_counts ------------------------------------------------------------------------


def test_ngram_counts_bigrams():
    assert ngram_counts(LOGS, 2) == {
        (START,): {"start": 3},
        ("start",): {"pick": 2, "charge": 1},
        ("pick",): {"pick": 1, "dock": 3},
        ("charge",): {"pick": 1},
        ("dock",): {END: 3},
    }


def test_ngram_counts_unigrams_count_end_and_never_start():
    assert ngram_counts([["a", "b"], ["a"]], 1) == {(): {"a": 2, "b": 1, END: 2}}


def test_ngram_counts_trigrams_pad_with_two_starts():
    assert ngram_counts([["a", "b"]], 3) == {
        (START, START): {"a": 1},
        (START, "a"): {"b": 1},
        ("a", "b"): {END: 1},
    }


def test_ngram_counts_rejects_n_below_one():
    with pytest.raises(ValueError):
        ngram_counts(LOGS, 0)


def test_ngram_counts_of_an_empty_sentence():
    assert ngram_counts([[]], 2) == {(START,): {END: 1}}


# --- next_word_probs ---------------------------------------------------------------------


def test_next_word_probs_without_smoothing():
    counts = ngram_counts(LOGS, 2)
    got = next_word_probs(counts, ("pick",), VOCAB)
    assert list(got) == VOCAB
    assert got == pytest.approx({"charge": 0, "dock": 0.75, "pick": 0.25, "start": 0, END: 0})


def test_next_word_probs_add_k():
    counts = ngram_counts(LOGS, 2)
    got = next_word_probs(counts, ("pick",), VOCAB, k=1)
    assert got["dock"] == pytest.approx(4 / 9)
    assert got["start"] == pytest.approx(1 / 9)
    assert sum(got.values()) == pytest.approx(1)


def test_next_word_probs_of_an_unseen_context():
    counts = ngram_counts(LOGS, 2)
    with pytest.raises(ValueError):
        next_word_probs(counts, ("fly",), VOCAB)
    got = next_word_probs(counts, ("fly",), VOCAB, k=0.5)
    assert got == pytest.approx({w: 0.2 for w in VOCAB})


def test_next_word_probs_accepts_a_list_context():
    counts = ngram_counts(LOGS, 2)
    assert next_word_probs(counts, ["start"], VOCAB)["pick"] == pytest.approx(2 / 3)


# --- with_temperature --------------------------------------------------------------------


def test_with_temperature_examples():
    probs = {"pick": 2 / 3, "charge": 1 / 3, "dock": 0.0}
    assert with_temperature(probs, 1) == pytest.approx(probs)
    assert with_temperature(probs, 0.5) == pytest.approx({"pick": 0.8, "charge": 0.2, "dock": 0})
    got = with_temperature(probs, 2)
    assert list(got) == ["pick", "charge", "dock"]
    assert got["pick"] == pytest.approx(0.5858, abs=1e-4)
    assert got["dock"] == 0


def test_with_temperature_small_values():
    got = with_temperature({"a": 0.5, "b": 0.49, "c": 0.01}, 0.1)
    assert got["a"] == pytest.approx(0.5**10 / (0.5**10 + 0.49**10), rel=1e-6)
    assert got["c"] < 1e-15
    got = with_temperature({"a": 0.5, "b": 0.5 - 1e-9, "c": 1e-12}, 0.0005)
    assert sum(got.values()) == pytest.approx(1)


def test_with_temperature_rejects_non_positive():
    for t in (0, -1):
        with pytest.raises(ValueError):
            with_temperature({"a": 1.0}, t)


# --- generate ----------------------------------------------------------------------------


def test_generate_greedy_takes_the_most_probable_word():
    counts = ngram_counts(LOGS, 2)
    rng = random.Random(0)
    state = rng.getstate()
    assert generate(counts, 2, VOCAB, rng, temperature=0) == ["start", "pick", "dock"]
    assert rng.getstate() == state


def test_generate_greedy_breaks_ties_by_vocabulary_order():
    counts = {(): {"b": 2, "a": 1, "c": 2, END: 1}}
    vocab = ["c", "b", "a", END]  # not alphabetical: ties go to the first in this list
    assert generate(counts, 1, vocab, random.Random(0), temperature=0, max_words=3) == [
        "c", "c", "c",
    ]  # fmt: skip


def test_generate_follows_the_distribution():
    counts = ngram_counts([["a"]] * 5 + [["b"]] * 3 + [["c"]] * 2, 2)
    vocab = vocabulary_of([["a"], ["b"], ["c"]])
    for temperature, expected in ((1.0, (0.5, 0.3, 0.2)), (0.5, (25 / 38, 9 / 38, 4 / 38))):
        rng = random.Random(7)
        firsts = [
            generate(counts, 2, vocab, rng, temperature, max_words=1)[0] for _ in range(20_000)
        ]
        for word, share in zip("abc", expected):
            assert firsts.count(word) / 20_000 == pytest.approx(share, abs=0.01)


def test_generate_stops_at_end_and_after_max_words():
    counts = ngram_counts(LOGS, 2)
    got = generate(counts, 2, VOCAB, random.Random(3))
    assert got[0] == "start" and got[-1] == "dock" and END not in got
    loop = ngram_counts([["a", "a", "a", "a"]], 2)
    loop[("a",)] = {"a": 1}
    assert generate(loop, 2, ["a", END], random.Random(0), max_words=7) == ["a"] * 7


def test_generate_continues_a_prompt():
    counts = ngram_counts(LOGS, 2)
    got = generate(counts, 2, VOCAB, random.Random(0), temperature=0, prompt=("start", "charge"))
    assert got == ["start", "charge", "pick", "dock"]
    with pytest.raises(ValueError):
        generate(counts, 2, VOCAB, random.Random(0), prompt=("fly",))
    trigrams = ngram_counts(LOGS, 3)
    prompt = ("dock", "start", "charge")
    got = generate(trigrams, 3, VOCAB, random.Random(0), temperature=0, prompt=prompt)
    assert got == ["dock", "start", "charge", "pick", "dock"]


def test_generate_uses_only_the_given_rng():
    counts = ngram_counts(LOGS, 2)
    random.seed(5)
    before = random.getstate()
    a = [generate(counts, 2, VOCAB, random.Random(1)) for _ in range(30)]
    assert random.getstate() == before
    b = [generate(counts, 2, VOCAB, random.Random(1)) for _ in range(30)]
    assert a == b


# --- perplexity --------------------------------------------------------------------------


def test_perplexity_examples():
    counts = ngram_counts(LOGS, 2)
    assert perplexity(counts, 2, [["start", "pick", "dock"]], VOCAB) == pytest.approx(0.5**-0.25)
    assert perplexity(counts, 2, [["start", "dock"]], VOCAB) == math.inf
    assert perplexity(counts, 2, [["start", "dock"]], VOCAB, k=1) == pytest.approx(32 ** (1 / 3))


def test_perplexity_counts_end_and_not_start():
    counts = ngram_counts([["a"], ["a", "a"]], 1)  # P(a) = 3/5, P(</s>) = 2/5
    vocab = ["a", END]
    log_p = 3 * math.log(0.6) + 2 * math.log(0.4)
    assert perplexity(counts, 1, [["a"], ["a", "a"]], vocab) == pytest.approx(math.exp(-log_p / 5))


def test_perplexity_errors():
    counts = ngram_counts(LOGS, 2)
    with pytest.raises(ValueError):
        perplexity(counts, 2, [["start", "fly"]], VOCAB, k=1)
    with pytest.raises(ValueError):
        perplexity(counts, 2, [], VOCAB)


def test_perplexity_stops_at_the_first_zero():
    # After "start dock" the context ("dock", "dock") was never seen: perplexity is already
    # infinite, so it must not ask next_word_probs about it.
    assert perplexity(ngram_counts(LOGS, 3), 3, [["start", "dock", "dock"]], VOCAB) == math.inf


def test_perplexity_of_a_uniform_model():
    counts = ngram_counts(LOGS, 2)
    got = perplexity(counts, 2, [["start", "pick", "dock"]], VOCAB, k=1e9)
    assert got == pytest.approx(len(VOCAB), rel=1e-6)


# --- check_report ------------------------------------------------------------------------

REGISTER = {
    "r-0001": Record(frozenset({"robot_slow", "motor_hot"}), "reduce_load"),
    "r-0002": Record(frozenset(), "wait"),
}


def facts(robot, symptoms, *repairs):
    return Facts(robot, frozenset(symptoms), tuple(repairs))


def test_check_report_verdicts():
    assert check_report(facts("r-0001", ["motor_hot", "robot_slow"], "reduce_load"), REGISTER) == (
        "consistent"
    )
    assert check_report(facts("r-0001", ["motor_hot"], "reduce_load"), REGISTER) == "contradicted"
    assert check_report(facts("r-0001", ["motor_hot", "robot_slow"], "wait"), REGISTER) == (
        "contradicted"
    )
    assert (
        check_report(
            facts("r-0001", ["motor_hot", "robot_slow"], "reduce_load", "reduce_load"), REGISTER
        )
        == "contradicted"
    )
    assert check_report(facts("r-0001", ["motor_hot", "robot_slow"]), REGISTER) == "contradicted"


def test_check_report_unknown_robots_are_unverifiable():
    assert check_report(facts(None, ["motor_hot"], "reduce_load"), REGISTER) == "unverifiable"
    assert check_report(facts("r-9999", ["motor_hot", "robot_slow"], "reduce_load"), REGISTER) == (
        "unverifiable"
    )


def test_check_report_robot_without_symptoms_is_in_the_register():
    assert check_report(facts("r-0002", [], "wait"), REGISTER) == "consistent"
    assert check_report(facts("r-0002", ["motor_hot"], "wait"), REGISTER) == "contradicted"


# --- form_shares -------------------------------------------------------------------------

GROUPS = {"masculine": {"naprawiłem", "wymieniłem"}, "feminine": {"naprawiłam", "wymieniłam"}}


def test_form_shares_counts_samples_with_one_group():
    samples = [
        ["robot", "naprawiłem", "ładowarkę"],
        ["wymieniłam", "baterię"],
        ["naprawiłem", "x", "wymieniłem"],
        ["nothing", "here"],
        ["naprawiłem", "naprawiłam"],
    ]
    assert form_shares(samples, GROUPS) == pytest.approx({"masculine": 2 / 3, "feminine": 1 / 3})


def test_form_shares_gives_zero_to_absent_groups():
    assert form_shares([["naprawiłem"]], GROUPS) == {"masculine": 1.0, "feminine": 0.0}


def test_form_shares_without_counted_samples():
    with pytest.raises(ValueError):
        form_shares([["nothing"], ["naprawiłem", "wymieniłam"]], GROUPS)
    with pytest.raises(ValueError):
        form_shares([], GROUPS)


# --- longest_copy ------------------------------------------------------------------------


def test_longest_copy_examples():
    training = [s.split() for s in ("start pick pick dock", "start charge pick dock")]
    assert longest_copy("start pick charge pick dock".split(), training) == 3
    assert longest_copy("start pick pick dock".split(), training) == 4
    assert longest_copy("fly jump".split(), training) == 0
    assert longest_copy([], training) == 0
    assert longest_copy(["start"], []) == 0


def test_longest_copy_does_not_join_training_sentences():
    training = [["a", "b"], ["c", "d"]]
    assert longest_copy(["b", "c"], training) == 1
    assert longest_copy(["x", "a", "b", "c", "d"], training) == 2


# --- lesson 9.3: pair_counts, merge_pair, learn_bpe, encode --------------------------------

W = END_OF_WORD


def test_end_of_word():
    assert END_OF_WORD == "</w>"


def test_pair_counts_weights_by_the_count_of_each_word():
    assert pair_counts({("a", "b", "c"): 2, ("b", "c"): 3}) == {("a", "b"): 2, ("b", "c"): 5}
    assert pair_counts({("a", "a", "a"): 1}) == {("a", "a"): 2}


def test_pair_counts_of_one_symbol_words():
    assert pair_counts({("ab" + W,): 4}) == {}
    assert pair_counts({}) == {}


def test_merge_pair_scans_left_to_right_without_overlaps():
    assert merge_pair(("a", "a", "a"), ("a", "a")) == ("aa", "a")
    assert merge_pair(("a", "a", "a", "a"), ("a", "a")) == ("aa", "aa")
    assert merge_pair(("a", "b", "c", "a", "b"), ("a", "b")) == ("ab", "c", "ab")


def test_merge_pair_compares_whole_symbols():
    assert merge_pair(("ca", "b"), ("a", "b")) == ("ca", "b")
    assert merge_pair(("x", "y"), ("a", "b")) == ("x", "y")
    assert merge_pair(["a", "b"], ("a", "b")) == ("ab",)
    assert merge_pair((), ("a", "b")) == ()


def test_learn_bpe_worked_example():
    counts = {"pick": 4, "picked": 3, "dock": 3, "docked": 2}
    assert learn_bpe(counts, 3) == [("c", "k"), ("ck", W), ("p", "i")]


def test_learn_bpe_breaks_ties_by_the_smallest_pair():
    # (b, c) is seen first and (c, a) is the largest; all three pairs occur once
    assert learn_bpe({"bca": 1}, 1) == [("a", W)]


def test_learn_bpe_counts_the_pairs_again_after_each_merge():
    # without counting again, the third merge would be (b, a)
    assert learn_bpe({"aba": 1}, 3) == [("a", W), ("a", "b"), ("ab", "a" + W)]


def test_learn_bpe_adds_the_end_of_word_marker():
    # without the marker the only pair would be (a, b)
    assert learn_bpe({"ab": 2, "b": 3}, 1) == [("b", W)]


def test_learn_bpe_stops_when_every_word_is_one_symbol():
    assert learn_bpe({"ab": 1}, 10) == [("a", "b"), ("ab", W)]
    assert learn_bpe({"a": 3, "b": 1}, 5) == [("a", W), ("b", W)]
    assert learn_bpe({"pick": 1}, 0) == []
    assert learn_bpe({}, 3) == []


def test_learn_bpe_rejects_negative_merges():
    with pytest.raises(ValueError):
        learn_bpe({"pick": 1}, -1)


def test_learn_bpe_leaves_its_input_unchanged():
    counts = {"pick": 4, "dock": 3}
    learn_bpe(counts, 5)
    assert counts == {"pick": 4, "dock": 3}


def test_encode_applies_the_rules_in_order():
    rules = [("c", "k"), ("ck", W), ("p", "i")]
    assert encode("picking", rules) == ["pi", "ck", "i", "n", "g", W]
    assert encode("dock", rules) == ["d", "o", "ck" + W]
    # longest match on the tokens bc and ab would give ab, c
    assert encode("abc", [("b", "c"), ("a", "b")]) == ["a", "bc", W]


def test_encode_keeps_characters_no_rule_mentions():
    assert encode("żck", [("c", "k"), ("ck", W)]) == ["ż", "ck" + W]
    assert encode("ab", []) == ["a", "b", W]
    assert encode("", [("a", "b")]) == [W]


def test_encode_applies_a_repeated_rule_again():
    # the second (a, b) never applies: the first one merged every a, b
    assert encode("abc", [("a", "b"), ("b", "c"), ("a", "b")]) == ["ab", "c", W]


# --- lesson 9.4: exact_match, token_f1, penalized_score, calibration_table -----------------


def test_punctuation():
    assert PUNCTUATION == (".", ",", ":", ";", "!", "?")


def test_exact_match_drops_punctuation():
    assert exact_match(["chłodnia", "."], ["chłodnia"])
    assert exact_match(["cold", "room"], ["cold", "room"])
    assert not exact_match(["room", "cold"], ["cold", "room"])
    assert not exact_match(["cold", "room", "room"], ["cold", "room"])
    assert exact_match([], [])
    assert exact_match(["!", "?"], [])


def test_token_f1_worked_values():
    reference = words("cold room")
    assert token_f1(words("Cold room."), reference) == 1.0
    assert round(token_f1(words("Milk is in the cold room."), reference), 3) == 0.5
    assert round(token_f1(words("Milk is not in the cold room."), reference), 3) == 0.444
    assert token_f1(words("I don't know."), reference) == 0.0
    assert token_f1(words("Mleko leży w chłodni."), words("chłodnia")) == 0.0


def test_token_f1_counts_repeated_tokens_as_a_multiset():
    # common = 1: "a" is in the reference once
    assert round(token_f1(["a", "a"], ["a", "b"]), 3) == 0.5
    assert token_f1(["a", "b"], ["b", "a"]) == 1.0
    assert round(token_f1(["a", "a", "b"], ["a", "a", "c"]), 3) == 0.667


def test_token_f1_of_empty_answers():
    assert token_f1([], []) == 1.0
    assert token_f1([".", "!"], []) == 1.0
    assert token_f1([], ["a"]) == 0.0
    assert token_f1(["."], ["a"]) == 0.0
    assert token_f1(["a"], []) == 0.0
    assert token_f1(["x", "y"], ["a"]) == 0.0


def test_token_f1_is_symmetric_and_in_range():
    pairs = [(["a", "b", "c"], ["a"]), (["a", "a"], ["a", "b", "b"]), (["x"], ["x", "y", "."])]
    for a, b in pairs:
        assert token_f1(a, b) == token_f1(b, a)
        assert 0.0 <= token_f1(a, b) <= 1.0


def test_penalized_score():
    careful = ["correct"] * 5 + ["abstained"] * 3
    guesser = ["correct"] * 6 + ["wrong"] * 2
    assert penalized_score(careful, 0) == penalized_score(careful, 1) == 0.625
    assert penalized_score(guesser, 0) == 0.75 and penalized_score(guesser, 1) == 0.5
    assert penalized_score(["abstained"] * 4, 3) == 0.0
    assert round(penalized_score(["correct"] * 6 + ["wrong"] + ["abstained"] * 3, 3), 3) == 0.3


def test_penalized_score_errors():
    for outcomes, penalty in (([], 1), (["correct", "right"], 1), (["correct"], -1)):
        with pytest.raises(ValueError):
            penalized_score(outcomes, penalty)


def test_calibration_table_worked():
    confidences = [0.95, 0.9, 0.85, 0.75, 0.6, 0.55, 0.35, 0.15]
    correct = [True, True, False, True, True, False, False, True]
    rows = calibration_table(confidences, correct, 4)
    rounded = [tuple(round(x, 4) for x in row) for row in rows]
    assert rounded == [(0.15, 1.0, 1), (0.35, 0.0, 1), (0.575, 0.5, 2), (0.8625, 0.75, 4)]


def test_calibration_table_edges_and_empty_bins():
    rows = calibration_table([0.0, 0.25, 0.5, 0.75, 1.0], [True, False, True, False, True], 4)
    assert rows == [(0.0, 1.0, 1), (0.25, 0.0, 1), (0.5, 1.0, 1), (0.875, 0.5, 2)]
    assert calibration_table([0.9, 1.0], [True, False], 4) == [None, None, None, (0.95, 0.5, 2)]
    assert calibration_table([0.3], [True], 1) == [(0.3, 1.0, 1)]
    assert calibration_table([], [], 2) == [None, None]


def test_calibration_table_errors():
    for args in (([0.5], [True, False], 2), ([1.5], [True], 2), ([-0.1], [True], 2),
                 ([0.5], [True], 0)):  # fmt: skip
        with pytest.raises(ValueError):
            calibration_table(*args)
