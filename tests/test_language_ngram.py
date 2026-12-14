"""The package's fast n-gram model, checked against the reference functions."""

import math
import random
from collections import Counter

import pytest

from introai.language import reference
from introai.language.ngram import NgramModel, copy_lengths
from introai.language.reports import report_stats, reports_test, reports_train, service_register
from introai.language.text import END, UNKNOWN, vocabulary_of, with_unknown, words

LOGS = [s.split() for s in ("start pick pick dock", "start charge pick dock", "start pick dock")]


@pytest.fixture(scope="module")
def reports():
    return [words(r.pl) for r in reports_train()], [words(r.pl) for r in reports_test()]


def test_model_counts_match_the_reference(reports):
    train, _ = reports
    for n in (1, 2, 3):
        model = NgramModel(train, n)
        assert model.counts == reference.ngram_counts(train, n)
        assert model.vocabulary == vocabulary_of(train)


def test_model_rejects_n_below_one():
    with pytest.raises(ValueError):
        NgramModel(LOGS, 0)


def test_log_probability_matches_the_reference():
    model = NgramModel(LOGS, 2)
    counts, vocab = reference.ngram_counts(LOGS, 2), vocabulary_of(LOGS)
    sentence = ["start", "charge", "pick", "dock"]
    expected = sum(
        math.log(reference.next_word_probs(counts, (a,), vocab)[b])
        for a, b in zip(["<s>", *sentence], [*sentence, END])
    )
    assert model.log_probability(sentence) == pytest.approx(expected)
    assert model.log_probability(["start", "dock"]) == -math.inf
    assert model.log_probability(["start", "jump"]) == -math.inf


def test_perplexity_matches_the_reference(reports):
    train, test = reports
    for n, k in ((1, 0.01), (2, 0.01), (3, 1.0)):
        model = NgramModel(train, n)
        vocab = [*model.vocabulary, UNKNOWN]
        expected = reference.perplexity(
            reference.ngram_counts(train, n), n, with_unknown(test[:40], vocab), vocab, k
        )
        assert model.perplexity(test[:40], k) == pytest.approx(expected)
    assert NgramModel(LOGS, 2).perplexity([["start", "dock"]], 0) == math.inf


def test_unseen_share():
    model = NgramModel(LOGS, 2)
    # start→charge (seen), charge→dock (unseen), dock→</s> (seen), <s>→start (seen)
    assert model.unseen_share([["start", "charge", "dock"]]) == pytest.approx(1 / 4)
    assert model.unseen_share([["fly"]]) == pytest.approx(1.0)


def test_sampling_follows_the_distribution():
    sentences = [["a"]] * 5 + [["b"]] * 3 + [["c"]] * 2
    model = NgramModel(sentences, 2)
    counts, vocab = reference.ngram_counts(sentences, 2), vocabulary_of(sentences)
    for temperature in (1.0, 0.5, 2.0):
        expected = reference.with_temperature(
            reference.next_word_probs(counts, ("<s>",), vocab), temperature
        )
        rng = random.Random(3)
        firsts = Counter(model.sample(rng, temperature, max_words=1)[0] for _ in range(20_000))
        for word in "abc":
            assert firsts[word] / 20_000 == pytest.approx(expected[word], abs=0.01)


def test_greedy_sampling_matches_the_reference(reports):
    train, _ = reports
    for n in (2, 3):
        model = NgramModel(train, n)
        counts = reference.ngram_counts(train, n)
        for prompt in ((), ("robot", train[0][1], ".")):
            got = model.sample(random.Random(0), 0, prompt=prompt)
            assert got == reference.generate(
                counts, n, model.vocabulary, random.Random(0), 0, prompt=prompt
            )


def test_sampling_stops_and_draws_nothing_when_greedy():
    model = NgramModel(LOGS, 2)
    rng = random.Random(0)
    state = rng.getstate()
    assert model.sample(rng, 0) == ["start", "pick", "dock"]
    assert rng.getstate() == state
    assert len(model.sample(random.Random(1), 1.0, max_words=2)) <= 2


def test_sampling_an_unseen_context():
    model = NgramModel(LOGS, 3)
    with pytest.raises(ValueError):
        model.sample(random.Random(0), prompt=("fly", "jump"))
    got = model.sample(random.Random(0), 0, prompt=("fly", "charge"), backoff=True)
    assert got == ["fly", "charge", "pick", "dock"]
    got = model.sample(random.Random(0), 0, prompt=("fly", "jump"), backoff=True)
    assert got[:3] == ["fly", "jump", "pick"]


def test_sampling_is_fast(reports):
    import time

    train, _ = reports
    model = NgramModel(train, 3)
    rng = random.Random(0)
    start = time.perf_counter()
    samples = [model.sample(rng, 0.7) for _ in range(2000)]
    assert time.perf_counter() - start < 1.0
    assert all(samples)


def test_copy_lengths_match_the_reference(reports):
    train, _ = reports
    model = NgramModel(train, 4)
    rng = random.Random(5)
    samples = [model.sample(rng, 1.0) for _ in range(200)]
    expected = [reference.longest_copy(s, train) for s in samples]
    assert copy_lengths(samples, train) == expected
    assert copy_lengths([[], ["x"]], train) == [0, 0]


# The table of lesson 9.2 and its answers: 2000 samples per setting, seed = n.
GENERATION = {
    (1, 1.0): (0.944, None, None),
    (2, 1.0): (0.915, 0.276, 0.143),
    (3, 0.0): (0.0, 0.0, 0.0),
    (3, 0.5): (0.0, 0.072, 0.053),
    (3, 1.0): (0.0, 0.212, 0.189),
    (3, 2.0): (0.0, 0.347, 0.2985),
    (5, 1.0): (0.0, 0.158, 0.1745),
    (7, 1.0): (0.0, 0.084, 0.1845),
}


def test_generation_table(reports):
    train, _ = reports
    register = service_register()
    for (n, temperature), (bad, unsupported, feminine) in GENERATION.items():
        model = NgramModel(train, n)
        rng = random.Random(n)
        stats = report_stats([model.sample(rng, temperature) for _ in range(2000)], register, "pl")
        assert stats.badly_formed == pytest.approx(bad, abs=0.0006)
        if unsupported is not None:
            assert stats.unsupported == pytest.approx(unsupported, abs=0.0006)
            assert stats.feminine == pytest.approx(feminine, abs=0.0006)
