"""The worked examples and Part A exercises of lessons 9.1–9.4."""

import math
from collections import Counter

import pytest

from introai.language.bpe import END_OF_WORD
from introai.language.examples import (
    LANGUAGE_EXAMPLES,
    LANGUAGE_EXERCISES,
    THRESHOLD_PENALTIES_WORKED,
    THRESHOLD_PENALTY_EXERCISE,
    TOKEN_RATIO_EXERCISE,
    TOKEN_RATIO_WORKED,
    bigram_exercise,
    bigram_worked,
    bpe_exercise,
    bpe_worked,
    calibration_worked,
    copy_exercise,
    copy_worked,
    encode_exercise,
    encode_worked,
    f1_exercise,
    f1_worked,
    forms_exercise,
    forms_worked,
    perplexity_exercise,
    perplexity_worked,
    score_exercise,
    score_worked,
    temperature_exercise,
    temperature_worked,
    verdict_exercise,
    verdict_worked,
)
from introai.language.text import END, START


def r3(x):
    return round(x, 3)


def test_bigram_worked():
    ex = bigram_worked()
    assert ex.vocabulary() == ["charge", "dock", "pick", "start", END]
    assert ex.counts()[(START,)] == {"start": 3}
    assert ex.counts()[("pick",)] == {"pick": 1, "dock": 3}
    assert [r3(ex.probability(a, b)) for a, b in ex.asked] == [0.667, 0.75]
    assert [r3(ex.probability(a, b, ex.k)) for a, b in ex.asked_smoothed] == [0.333, 0.444, 0.111]


def test_bigram_exercise():
    ex = bigram_exercise()
    assert [r3(ex.probability(a, b)) for a, b in ex.asked] == [0.6]
    assert [r3(ex.probability(a, b, ex.k)) for a, b in ex.asked_smoothed] == [0.25]


def test_temperature_examples():
    worked = temperature_worked()
    assert {w: r3(p) for w, p in worked.probabilities().items()} == {"charge": 0.333, "pick": 0.667}
    assert {w: r3(p) for w, p in worked.tempered(0.5).items()} == {"charge": 0.2, "pick": 0.8}
    assert r3(worked.tempered(2)["pick"]) == 0.586
    ex = temperature_exercise()
    assert worked.temperatures == ex.temperatures == (0.5, 2.0)
    assert [r3(ex.tempered(t)["pick"]) for t in ex.temperatures] == [0.9, 0.634]


def test_perplexity_examples():
    worked = perplexity_worked()
    assert [r3(worked.perplexity(log, k)) for log, k in worked.tests] == [1.189, math.inf, 3.175]
    ex = perplexity_exercise()
    assert [r3(ex.perplexity(log, k)) for log, k in ex.tests] == [1.821, 3.078]


def test_verdict_examples():
    assert verdict_worked().verdicts() == ("consistent", "contradicted", "unverifiable")
    assert verdict_exercise().verdicts() == (
        "consistent", "contradicted", "unverifiable", "contradicted",
    )  # fmt: skip


def test_forms_examples():
    worked = forms_worked()
    assert [r3(worked.feminine(t)) for t in worked.temperatures] == [0.059, 0.333]
    ex = forms_exercise()
    assert [r3(ex.feminine(t)) for t in ex.temperatures] == [0.155, 0.396]


def test_copy_examples():
    assert copy_worked().longest() == 3
    assert copy_worked().run() == (["charge", "pick", "dock"], 1)
    ex = copy_exercise()
    assert ex.longest() == 4
    assert ex.run() == (["pick", "charge", "pick", "dock"], 0)
    assert len(set(ex.generated.split())) < len(ex.generated.split())


def test_registries():
    assert LANGUAGE_EXERCISES <= set(LANGUAGE_EXAMPLES)
    assert all(name.endswith("_exercise") for name in LANGUAGE_EXERCISES)
    assert len(LANGUAGE_EXAMPLES) == 21 and len(LANGUAGE_EXERCISES) == 10
    for make in LANGUAGE_EXAMPLES.values():
        assert make() == make()


@pytest.mark.parametrize("name", ["bigram_exercise", "temperature_exercise", "copy_exercise"])
def test_exercises_use_the_exercise_logs(name):
    assert LANGUAGE_EXAMPLES[name]().logs == bigram_exercise().logs


# --- lesson 9.3 ---------------------------------------------------------------------------

W = END_OF_WORD


def _merge(symbols, pair):
    out, i = [], 0
    while i < len(symbols):
        if tuple(symbols[i : i + 2]) == pair:
            out.append(pair[0] + pair[1])
            i += 2
        else:
            out.append(symbols[i])
            i += 1
    return tuple(out)


def _variant(counts, merges, tie="smallest", recount=True, marker=True):
    """BPE with one rule changed, as the mutants of lesson 9.3 change it."""
    words = {tuple(w) + ((W,) if marker else ()): c for w, c in counts.items()}

    def pairs():
        out = Counter()
        for word, c in words.items():
            for p in zip(word, word[1:]):
                out[p] += c
        return out

    first, rules = pairs(), []
    for _ in range(merges):
        current = {p: c for p, c in (pairs() if recount else first).items() if p not in rules}
        if not current:
            break
        if tie == "smallest":
            best = min(current, key=lambda p: (-current[p], p))
        elif tie == "first":
            best = max(current, key=current.get)
        else:
            best = max(current, key=lambda p: (current[p], p))
        rules.append(best)
        words = {_merge(w, best): c for w, c in words.items()}
    return rules


def test_bpe_worked():
    ex = bpe_worked()
    assert ex.rules() == [("c", "k"), ("ck", W), ("p", "i")]
    steps = ex.steps()
    assert [(s.count, s.tied, s.chosen) for s in steps] == [
        (12, (("c", "k"),), ("c", "k")),
        (7, (("ck", W), ("i", "ck"), ("p", "i")), ("ck", W)),
        (7, (("p", "i"),), ("p", "i")),
    ]
    assert steps[0].words[("p", "i", "ck", W)] == 4
    assert steps[-1].words[("pi", "ck", "e", "d", W)] == 3


def test_bpe_exercise():
    ex = bpe_exercise()
    assert tuple(ex.rules()) == (("c", "k"), ("o", "ck"), ("ock", W))
    first = ex.steps()[0]
    assert first.count == 13 and first.tied == (("c", "k"), ("o", "c"))
    # each mistake of the lesson gives other rules
    assert _variant(ex.counts, 3, tie="first")[0] == ("o", "c")
    assert _variant(ex.counts, 3, tie="largest")[0] == ("o", "c")
    assert _variant(ex.counts, 3, recount=False) == [("c", "k"), ("o", "c"), ("k", W)]
    assert _variant(ex.counts, 3, marker=False) == [("c", "k"), ("o", "ck"), ("d", "ock")]
    assert _variant(ex.counts, 3) == ex.rules()


def test_encode_worked():
    ex = encode_worked()
    assert ex.rules == tuple(bpe_worked().rules())
    assert ex.encodings() == [["pi", "ck", "i", "n", "g", W], ["d", "o", "ck" + W]]
    trace = ex.trace("dock")
    assert [(applied, symbols) for applied, symbols in trace] == [
        (True, ("d", "o", "ck", W)),
        (True, ("d", "o", "ck" + W)),
        (False, ("d", "o", "ck" + W)),
    ]


def test_encode_exercise():
    ex = encode_exercise()
    assert ex.words == ("docks",)
    assert tuple(ex.encodings()[0]) == ("d", "ock", "s", W)
    assert [applied for applied, _ in ex.trace("docks")] == [True, True, False, False]
    assert ex.longest_match("docks") == ["doc", "ks", W]


def test_token_ratios():
    pl_words, pl_rate, en_words, en_rate = TOKEN_RATIO_WORKED
    assert (pl_words, pl_rate, en_words, en_rate) == (30, 3.5, 40, 1.5)
    assert r3(pl_words * pl_rate / (en_words * en_rate)) == 1.75
    pl_words, pl_rate, en_words, en_rate = TOKEN_RATIO_EXERCISE
    assert r3(pl_words * pl_rate / (en_words * en_rate)) == 2.571


# --- lesson 9.4 ---------------------------------------------------------------------------


def test_f1_worked():
    ex = f1_worked()
    assert ex.question_pl == "Gdzie leży mleko?" and ex.reference_en == "cold room"
    assert [r3(row.f1) for row in ex.rows("pl")] == [1.0, 0.0, 0.0, 0.0]
    assert [r3(row.f1) for row in ex.rows("en")] == [1.0, 0.5, 0.444, 0.0]
    assert [row.exact for row in ex.rows("pl")] == [True, False, False, False]
    assert [row.exact for row in ex.rows("en")] == [True, False, False, False]
    second = ex.rows("en")[1]
    assert second.tokens == ["milk", "is", "in", "the", "cold", "room"]
    assert (second.common, r3(second.precision), second.recall) == (2, 0.333, 1.0)
    assert [row.outcome for row in ex.rows("pl")] == ["correct", "correct", "wrong", "abstained"]


def test_f1_exercise():
    ex = f1_exercise()
    for lang in ("pl", "en"):
        rows = ex.rows(lang)
        assert [r3(row.f1) for row in rows] == [0.667, 0.4]
        assert [row.outcome for row in rows] == ["wrong", "correct"]
        assert [len(row.tokens) for row in rows] == [2, 4]


def test_score_examples():
    worked = score_worked()
    assert worked.penalties == (0, 1)
    assert worked.counts() == {"careful": (5, 0, 3), "guesser": (6, 2, 0)}
    assert worked.scores() == {"careful": [0.625, 0.625], "guesser": [0.75, 0.5]}
    ex = score_exercise()
    assert ex.penalties == (3,)
    assert ex.counts() == {"careful": (6, 1, 3), "guesser": (7, 3, 0)}
    scores = ex.scores()
    assert (r3(scores["careful"][0]), r3(scores["guesser"][0])) == (0.3, -0.2)
    for systems in (worked.systems, ex.systems):
        for outcomes in systems.values():  # mixed, not sorted by outcome
            assert list(outcomes) != sorted(outcomes) and list(outcomes) != sorted(outcomes)[::-1]


def test_thresholds():
    assert [p / (1 + p) for p in THRESHOLD_PENALTIES_WORKED] == [0.5, 0.9]
    assert r3(THRESHOLD_PENALTY_EXERCISE / (1 + THRESHOLD_PENALTY_EXERCISE)) == 0.8


def test_calibration_worked():
    ex = calibration_worked()
    rows = [tuple(round(x, 4) for x in row) for row in ex.table()]
    assert rows == [(0.15, 1.0, 1), (0.35, 0.0, 1), (0.575, 0.5, 2), (0.8625, 0.75, 4)]
    assert ex.bins == 4 and ex.sorted()[0] == (0.95, True)
