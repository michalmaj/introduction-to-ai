"""Warehouse questions, prepared answers and the answering systems of lesson 9.4."""

import random
from collections import Counter

import pytest

from introai.language import reference
from introai.language.answers import (
    ANSWER_KINDS,
    OUTCOMES,
    Answer,
    agreement,
    network_answers,
    ngram_answers,
    outcomes,
    prepared_answers,
    repair_prompt,
    warehouse_questions,
)
from introai.language.ngram import NgramModel
from introai.language.reports import (
    read_facts,
    repair_posterior,
    reports_test,
    reports_train,
    service_register,
)
from introai.language.text import words

ZONES_PL = {
    "Milk": "chłodnia", "Yogurt": "chłodnia", "Cheese": "alejka b", "Paint": "strefa ładowania",
    "Solvent": "alejka a", "Bolts": "alejka b", "Boxes": "antresola", "Cable": "alejka a",
    "Ice": "chłodnia", "Batteries": "strefa ładowania",
}  # fmt: skip
ZONES_EN = {
    "Milk": "cold room", "Yogurt": "cold room", "Cheese": "aisle b", "Paint": "charging bay",
    "Solvent": "aisle a", "Bolts": "aisle b", "Boxes": "mezzanine", "Cable": "aisle a",
    "Ice": "cold room", "Batteries": "charging bay",
}  # fmt: skip


@pytest.fixture(scope="module")
def questions():
    return warehouse_questions()


@pytest.fixture(scope="module")
def prepared():
    return prepared_answers()


def _reference(question, lang):
    return question.reference_pl if lang == "pl" else question.reference_en


def test_fifty_questions_of_four_kinds(questions):
    assert len(questions) == 50
    assert Counter(q.kind for q in questions) == {
        "zone": 10, "pickable": 10, "placed": 10, "repair": 20,
    }  # fmt: skip
    assert len({(q.kind, q.subject) for q in questions}) == 50


def test_questions_from_the_knowledge_base(questions):
    by = {(q.kind, q.subject): q for q in questions}
    for product, zone in ZONES_PL.items():
        assert by["zone", product].reference_pl.lower() == zone
        assert by["zone", product].reference_en.lower() == ZONES_EN[product]
        assert by["pickable", product].reference_pl == ("nie" if product == "Boxes" else "tak")
        assert by["pickable", product].reference_en == ("no" if product == "Boxes" else "yes")
        misplaced = product in ("Cheese", "Paint")
        assert by["placed", product].reference_pl == ("nie" if misplaced else "tak")
        assert by["placed", product].reference_en == ("no" if misplaced else "yes")
    assert by["zone", "Milk"].pl == "Gdzie leży mleko?"
    assert by["zone", "Milk"].en == "Where is the milk stored?"
    assert by["pickable", "Boxes"].pl == "Czy robot może pobrać kartony?"
    assert by["placed", "Bolts"].pl == "Czy śruby leżą we właściwym miejscu?"
    assert by["placed", "Bolts"].en == "Are the bolts stored in the right place?"


def test_repair_questions_agree_with_the_register(questions):
    register = service_register()
    repair = [q for q in questions if q.kind == "repair"]
    robots = [q.subject for q in repair]
    assert robots == sorted(r.robot for r in reports_test())[:20]
    assert robots[0] == "r-2005"
    for q in repair:
        assert register[q.subject].symptoms
        assert q.subject in q.pl and q.subject in q.en
    short = {q.subject: q.reference_en for q in repair}
    assert short["r-2005"] == "no repair" and short["r-2008"] == "charger repair"
    assert repair[0].pl == "Jakiej naprawy potrzebuje robot r-2005?"


def test_five_prepared_answers_per_question(questions, prepared):
    assert len(prepared) == 250
    assert [a.question for a in prepared[::5]] == questions
    assert [a.kind for a in prepared[:5]] == list(ANSWER_KINDS)
    expected = {"exact": "correct", "sentence": "correct", "negation": "wrong",
                "wrong": "wrong", "abstain": "abstained"}  # fmt: skip
    for answer in prepared:
        assert answer.outcome == expected[answer.kind]
        assert answer.outcome in OUTCOMES


def test_exact_answers_match_the_reference(prepared):
    for answer in prepared:
        for lang in ("pl", "en"):
            text = getattr(answer, lang)
            match = reference.exact_match(words(text), words(_reference(answer.question, lang)))
            assert match == (answer.kind == "exact"), (text, lang)


def _five(prepared, kind, subject, lang):
    return [
        getattr(a, lang)
        for a in prepared
        if (a.question.kind, a.question.subject) == (kind, subject)
    ]


def test_polish_answers_read_naturally(prepared):
    assert _five(prepared, "zone", "Milk", "pl") == [
        "Chłodnia.", "Mleko leży w chłodni.", "Mleko nie leży w chłodni.", "Alejka A.", "Nie wiem.",
    ]  # fmt: skip
    assert _five(prepared, "zone", "Boxes", "pl")[1:4] == [
        "Kartony leżą na antresoli.", "Kartony nie leżą na antresoli.", "Chłodnia.",
    ]  # fmt: skip
    assert _five(prepared, "pickable", "Boxes", "pl")[:4] == [
        "Nie.", "Robot nie może pobrać kartonów.", "Robot może pobrać kartony.", "Tak.",
    ]  # fmt: skip
    assert _five(prepared, "pickable", "Milk", "pl")[1:3] == [
        "Robot może pobrać mleko.", "Robot nie może pobrać mleka.",
    ]  # fmt: skip
    assert _five(prepared, "placed", "Cheese", "pl")[:3] == [
        "Nie.", "Ser nie leży we właściwym miejscu.", "Ser leży we właściwym miejscu.",
    ]  # fmt: skip
    assert _five(prepared, "placed", "Bolts", "pl")[1] == "Śruby leżą we właściwym miejscu."
    assert _five(prepared, "repair", "r-2005", "pl")[:4] == [
        "Bez naprawy.", "Robot r-2005 nie potrzebuje naprawy.", "Robot r-2005 potrzebuje naprawy.",
        "Wymiana baterii.",
    ]  # fmt: skip
    assert _five(prepared, "repair", "r-2008", "pl")[:4] == [
        "Naprawa ładowarki.", "Robot r-2008 potrzebuje naprawy ładowarki.",
        "Robot r-2008 nie potrzebuje naprawy ładowarki.", "Zmniejszenie obciążenia.",
    ]  # fmt: skip


def test_english_answers(prepared):
    assert _five(prepared, "zone", "Milk", "en") == [
        "Cold room.", "Milk is in the cold room.", "Milk is not in the cold room.", "Aisle A.",
        "I don't know.",
    ]  # fmt: skip
    assert _five(prepared, "zone", "Boxes", "en")[1] == "Boxes are on the mezzanine."
    assert _five(prepared, "pickable", "Boxes", "en")[1:3] == [
        "A robot cannot pick up the boxes.", "A robot can pick up the boxes.",
    ]  # fmt: skip
    assert _five(prepared, "repair", "r-2008", "en")[1] == "Robot r-2008 needs a charger repair."


def test_repair_prompt_ends_with_the_symptom_sentence():
    for report in reports_train()[:50] + reports_test():
        for lang in ("pl", "en"):
            tokens = words(getattr(report, lang))
            prompt = repair_prompt(getattr(report, lang))
            assert prompt == tokens[: len(prompt)]
            assert prompt[-1] == "." and prompt.count(".") == 2
            facts = read_facts(prompt, lang)
            assert facts.repairs == () and facts.symptoms
            assert read_facts(tokens[len(prompt) :], lang).repairs  # the repair comes next
    with pytest.raises(ValueError):
        repair_prompt("Robot r-0001.")


def test_agreement():
    assert agreement(["b", "a", "b", None]) == ("b", 0.5)
    assert agreement(["b", "a", None, None]) == ("a", 0.25)  # ties: the smallest answer
    assert agreement([None, None]) == (None, 0.0)
    assert agreement(["a"]) == ("a", 1.0)
    with pytest.raises(ValueError):
        agreement([])


@pytest.fixture(scope="module")
def small_model():
    return NgramModel([words(r.pl) for r in reports_train()], 3)


def test_ngram_answers(small_model):
    register = service_register()
    reports = reports_test()[:15]
    first = ngram_answers(small_model, reports, "pl", random.Random(3))
    again = ngram_answers(small_model, reports, "pl", random.Random(3))
    assert first == again and len(first) == 15
    for report, answer in zip(reports, first, strict=True):
        assert isinstance(answer, Answer)
        assert answer.confidence * 20 == round(answer.confidence * 20)
        assert (answer.answer is None) == (answer.confidence == 0)
        assert answer.correct == (answer.answer == register[report.robot].repair)
    assert any(a.correct for a in first) and any(a.confidence < 1 for a in first)
    few = ngram_answers(small_model, reports[:3], "pl", random.Random(3), samples=4)
    assert all(a.confidence * 4 == round(a.confidence * 4) for a in few)


def test_network_answers():
    register = service_register()
    reports = reports_test()
    answers = network_answers(reports)
    assert len(answers) == len(reports)
    for report, answer in zip(reports, answers, strict=True):
        posterior = repair_posterior(register[report.robot].symptoms)
        assert answer.confidence == max(posterior.values())
        assert posterior[answer.answer] == answer.confidence
        assert answer.correct == (answer.answer == register[report.robot].repair)
    assert round(sum(a.correct for a in answers) / len(answers), 3) == 0.684


def test_outcomes():
    answers = [
        Answer("wait", 0.9, True), Answer("wait", 0.5, False), Answer(None, 0.0, False),
        Answer("wait", 0.75, False),
    ]  # fmt: skip
    assert outcomes(answers, 0.5) == ["correct", "abstained", "abstained", "wrong"]
    assert outcomes(answers, 0.0) == ["correct", "wrong", "abstained", "wrong"]
    assert outcomes(answers, 0.75) == ["correct", "abstained", "abstained", "abstained"]
