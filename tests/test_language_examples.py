"""The worked examples and Part A exercises of lessons 9.1 and 9.2."""

import math

import pytest

from introai.language.examples import (
    LANGUAGE_EXAMPLES,
    LANGUAGE_EXERCISES,
    bigram_exercise,
    bigram_worked,
    copy_exercise,
    copy_worked,
    forms_exercise,
    forms_worked,
    perplexity_exercise,
    perplexity_worked,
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
    assert len(LANGUAGE_EXAMPLES) == 12 and len(LANGUAGE_EXERCISES) == 6
    for make in LANGUAGE_EXAMPLES.values():
        assert make() == make()


@pytest.mark.parametrize("name", ["bigram_exercise", "temperature_exercise", "copy_exercise"])
def test_exercises_use_the_exercise_logs(name):
    assert LANGUAGE_EXAMPLES[name]().logs == bigram_exercise().logs
