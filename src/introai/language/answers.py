"""Warehouse questions, prepared answers and two answering systems (lesson 9.4).

**Questions** (:func:`warehouse_questions`) have reference answers from two sources of
truth of the course:

- the knowledge base of lesson 5.5 (``data/rules/warehouse_storage.txt``, forward
  chaining): for each of its ten products, where it is stored (``zone``), whether a robot
  can pick it up (``pickable``) and whether it is stored in the right place (``placed``);
- the service register of lesson 6.6: which repair a robot needs (``repair``), for the
  first 20 test robots with symptoms.

**Prepared answers** (:func:`prepared_answers`) are written by the course from templates,
five kinds per question, so the truth of each is known by construction: the reference
itself, the true fact as a sentence, the same sentence negated, another short answer and
"I don't know".

**Answering systems** answer "which repair does this robot need?" for the test reports:

- :func:`ngram_answers`: an n-gram model of lesson 9.2 continues the report after its
  symptom sentence several times; the answer is the repair named most often, and its
  share of the samples is the confidence;
- :func:`network_answers`: the repair with the highest posterior in the network of lesson
  6.2, with that posterior as the confidence. It knows the true probabilities.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import dataclass
from functools import cache
from typing import NamedTuple

from introai.language.reports import read_facts, repair_posterior, service_register
from introai.language.text import words
from introai.logic.fol import WAREHOUSE, fol_forward_chain, read_fol_rules
from introai.logic.reference import unify
from introai.probability.robots import LABELS

ANSWER_KINDS = ("exact", "sentence", "negation", "wrong", "abstain")
OUTCOMES = ("correct", "wrong", "abstained")

_OUTCOME_OF_KIND = {
    "exact": "correct",
    "sentence": "correct",
    "negation": "wrong",
    "wrong": "wrong",
    "abstain": "abstained",
}


@dataclass(frozen=True)
class Question:
    """A question in both languages with its short reference answers.

    ``kind`` is ``"zone"``, ``"pickable"``, ``"placed"`` or ``"repair"``; ``subject`` is a
    product of the knowledge base (``"Milk"``) or a robot id.
    """

    kind: str
    subject: str
    pl: str
    en: str
    reference_pl: str
    reference_en: str


@dataclass(frozen=True)
class PreparedAnswer:
    """One prepared answer: its kind, the texts and the outcome known by construction."""

    question: Question
    kind: str
    pl: str
    en: str
    outcome: str


# --- the words of the templates -------------------------------------------------------------

# the zones in the order of the "wrong" answers: (short PL, in a PL sentence, short EN,
# in an EN sentence)
_ZONES = {
    "ColdRoom": ("chłodnia", "w chłodni", "cold room", "in the cold room"),
    "AisleA": ("alejka A", "w alejce A", "aisle A", "in aisle A"),
    "AisleB": ("alejka B", "w alejce B", "aisle B", "in aisle B"),
    "ChargingBay": (
        "strefa ładowania",
        "w strefie ładowania",
        "charging bay",
        "in the charging bay",
    ),
    "Mezzanine": ("antresola", "na antresoli", "mezzanine", "on the mezzanine"),
}

# Polish nominative, accusative, genitive; English; plural
_PRODUCTS = {
    "Milk": ("mleko", "mleko", "mleka", "milk", False),
    "Yogurt": ("jogurt", "jogurt", "jogurtu", "yogurt", False),
    "Cheese": ("ser", "ser", "sera", "cheese", False),
    "Paint": ("farba", "farbę", "farby", "paint", False),
    "Solvent": ("rozpuszczalnik", "rozpuszczalnik", "rozpuszczalnika", "solvent", False),
    "Bolts": ("śruby", "śruby", "śrub", "bolts", True),
    "Boxes": ("kartony", "kartony", "kartonów", "boxes", True),
    "Cable": ("kabel", "kabel", "kabla", "cable", False),
    "Ice": ("lód", "lód", "lodu", "ice", False),
    "Batteries": ("baterie", "baterie", "baterii", "batteries", True),
}

# short PL, PL genitive after "potrzebuje", short EN, EN after "needs"
_REPAIRS = {
    "wait": ("bez naprawy", None, "no repair", None),
    "replace_battery": (
        "wymiana baterii",
        "wymiany baterii",
        "battery replacement",
        "a battery replacement",
    ),
    "repair_charger": (
        "naprawa ładowarki",
        "naprawy ładowarki",
        "charger repair",
        "a charger repair",
    ),
    "reduce_load": (
        "zmniejszenie obciążenia",
        "zmniejszenia obciążenia",
        "load reduction",
        "a load reduction",
    ),
    "full_service": ("pełny przegląd", "pełnego przeglądu", "full service", "a full service"),
}

_YES_NO = {True: ("tak", "yes"), False: ("nie", "no")}
_KB_KINDS = ("zone", "pickable", "placed")


def _sentence(text: str) -> str:
    """A capital first letter and a full stop (robot ids keep their lower-case r)."""
    return text[0].upper() + text[1:] + "."


# --- the questions -------------------------------------------------------------------------


@cache
def _knowledge() -> tuple[tuple[str, ...], dict[str, str], frozenset, frozenset]:
    """(products in file order, {product: zone}, pickable products, misplaced products)."""
    rules, facts = read_fol_rules(WAREHOUSE)
    known = fol_forward_chain(rules, facts, unify).known
    products = tuple(str(f.args[0]) for f in facts if f.op == "On")
    zones = {str(f.args[0]): str(f.args[1]) for f in known if f.op == "Stored"}
    pickable = frozenset(str(f.args[0]) for f in known if f.op == "Pickable")
    misplaced = frozenset(str(f.args[0]) for f in known if f.op == "Misplaced")
    return products, zones, pickable, misplaced


def _repair_robots() -> list[str]:
    register = service_register()
    test = [robot for robot in register if robot >= "r-2001" and register[robot].symptoms]
    return sorted(test)[:20]


def _kb_question(kind: str, product: str) -> Question:
    _, zones, pickable, misplaced = _knowledge()
    nom, acc, _, en, plural = _PRODUCTS[product]
    lies, is_ = ("leżą", "are") if plural else ("leży", "is")
    if kind == "zone":
        pl_ref, _, en_ref, _ = _ZONES[zones[product]]
        return Question(
            kind, product, f"Gdzie {lies} {nom}?", f"Where {is_} the {en} stored?", pl_ref, en_ref
        )
    if kind == "pickable":
        pl_ref, en_ref = _YES_NO[product in pickable]
        return Question(
            kind, product, f"Czy robot może pobrać {acc}?", f"Can a robot pick up the {en}?",
            pl_ref, en_ref,
        )  # fmt: skip
    pl_ref, en_ref = _YES_NO[product not in misplaced]
    return Question(
        kind, product, f"Czy {nom} {lies} we właściwym miejscu?",
        f"{is_.capitalize()} the {en} stored in the right place?", pl_ref, en_ref,
    )  # fmt: skip


def _repair_question(robot: str) -> Question:
    pl_ref, _, en_ref, _ = _REPAIRS[service_register()[robot].repair]
    return Question(
        "repair", robot, f"Jakiej naprawy potrzebuje robot {robot}?",
        f"Which repair does robot {robot} need?", pl_ref, en_ref,
    )  # fmt: skip


def warehouse_questions() -> list[Question]:
    """The 50 questions: the ten products for each knowledge-base kind (zone, pickable,
    placed), then the 20 repair questions in robot id order."""
    products = _knowledge()[0]
    out = [_kb_question(kind, product) for kind in _KB_KINDS for product in products]
    return out + [_repair_question(robot) for robot in _repair_robots()]


# --- the prepared answers ------------------------------------------------------------------


def _statements(question: Question) -> tuple[str, str, str, str, str, str]:
    """(true PL sentence, negated PL, true EN, negated EN, wrong PL, wrong EN)."""
    kind, subject = question.kind, question.subject
    if kind == "repair":
        repair = service_register()[subject].repair
        nxt = LABELS[(LABELS.index(repair) + 1) % len(LABELS)]
        wrong_pl, _, wrong_en, _ = _REPAIRS[nxt]
        _, need_pl, _, need_en = _REPAIRS[repair]
        if need_pl is None:  # no repair
            pl = (f"robot {subject} nie potrzebuje naprawy", f"robot {subject} potrzebuje naprawy")
            en = (f"robot {subject} needs no repair", f"robot {subject} needs a repair")
        else:
            pl = (
                f"robot {subject} potrzebuje {need_pl}",
                f"robot {subject} nie potrzebuje {need_pl}",
            )
            en = (f"robot {subject} needs {need_en}", f"robot {subject} does not need {need_en}")
        return (*pl, *en, wrong_pl, wrong_en)
    _, zones, pickable, misplaced = _knowledge()
    nom, acc, gen, en, plural = _PRODUCTS[subject]
    lies, is_ = ("leżą", "are") if plural else ("leży", "is")
    if kind == "zone":
        zone = zones[subject]
        _, in_pl, _, in_en = _ZONES[zone]
        names = list(_ZONES)
        wrong_pl, _, wrong_en, _ = _ZONES[names[(names.index(zone) + 1) % len(names)]]
        yes = (f"{nom} {lies} {in_pl}", f"{en} {is_} {in_en}")
        no = (f"{nom} nie {lies} {in_pl}", f"{en} {is_} not {in_en}")
        return (yes[0], no[0], yes[1], no[1], wrong_pl, wrong_en)
    if kind == "pickable":
        fact = subject in pickable
        yes = (f"robot może pobrać {acc}", f"a robot can pick up the {en}")
        no = (f"robot nie może pobrać {gen}", f"a robot cannot pick up the {en}")
    else:
        fact = subject not in misplaced
        yes = (f"{nom} {lies} we właściwym miejscu", f"{en} {is_} in the right place")
        no = (f"{nom} nie {lies} we właściwym miejscu", f"{en} {is_} not in the right place")
    true, false = (yes, no) if fact else (no, yes)
    wrong_pl, wrong_en = _YES_NO[not fact]
    return (true[0], false[0], true[1], false[1], wrong_pl, wrong_en)


def _answers_to(question: Question) -> list[PreparedAnswer]:
    true_pl, false_pl, true_en, false_en, wrong_pl, wrong_en = _statements(question)
    texts = {
        "exact": (question.reference_pl, question.reference_en),
        "sentence": (true_pl, true_en),
        "negation": (false_pl, false_en),
        "wrong": (wrong_pl, wrong_en),
        "abstain": ("nie wiem", "I don't know"),
    }
    return [
        PreparedAnswer(question, kind, _sentence(pl), _sentence(en), _OUTCOME_OF_KIND[kind])
        for kind, (pl, en) in texts.items()
    ]


def prepared_answers() -> list[PreparedAnswer]:
    """Five answers to each question of :func:`warehouse_questions`, in the order of
    :data:`ANSWER_KINDS` (250 in all)."""
    return [a for question in warehouse_questions() for a in _answers_to(question)]


# --- the answering systems -----------------------------------------------------------------


class Answer(NamedTuple):
    """A system's answer (None when it has none), its confidence and whether it is right."""

    answer: str | None
    confidence: float
    correct: bool


def repair_prompt(text: str) -> list[str]:
    """The tokens of a report up to and including the full stop that ends its symptom
    sentence (the second ``.``); the repair comes next."""
    tokens = words(text)
    stops = [i for i, t in enumerate(tokens) if t == "."]
    if len(stops) < 2:
        raise ValueError("a report has a header and a symptom sentence, each ending in '.'")
    return tokens[: stops[1] + 1]


def agreement(answers: Sequence[str | None]) -> tuple[str | None, float]:
    """The most frequent answer (ties: the smallest) and its share of all ``answers``.

    None (no answer) counts in the share but is never chosen; only None gives
    ``(None, 0.0)``. An empty list raises a ValueError.
    """
    if not answers:
        raise ValueError("agreement needs at least one answer")
    counts: dict[str, int] = {}
    for answer in answers:
        if answer is not None:
            counts[answer] = counts.get(answer, 0) + 1
    if not counts:
        return None, 0.0
    best = min(counts, key=lambda a: (-counts[a], a))
    return best, counts[best] / len(answers)


def ngram_answers(
    model,
    reports: Sequence,
    language: str,
    rng: random.Random,
    samples: int = 20,
    temperature: float = 1.0,
) -> list[Answer]:
    """For each report: ``samples`` continuations of :func:`repair_prompt` (with backoff),
    the repair each names (None unless exactly one), and their :func:`agreement`."""
    register = service_register()
    out = []
    for report in reports:
        prompt = repair_prompt(getattr(report, language))
        named = []
        for _ in range(samples):
            sample = model.sample(rng, temperature, prompt, max_words=30, backoff=True)
            repairs = read_facts(sample[len(prompt) :], language).repairs
            named.append(repairs[0] if len(repairs) == 1 else None)
        answer, confidence = agreement(named)
        out.append(Answer(answer, confidence, answer == register[report.robot].repair))
    return out


def network_answers(reports: Sequence) -> list[Answer]:
    """For each report: the repair with the highest posterior given the robot's symptoms in
    the register (ties: the smallest), with that posterior as the confidence."""
    register = service_register()
    out = []
    for report in reports:
        record = register[report.robot]
        posterior = repair_posterior(record.symptoms)
        best = min(posterior, key=lambda label: (-posterior[label], label))
        out.append(Answer(best, posterior[best], best == record.repair))
    return out


def outcomes(answers: Sequence[Answer], threshold: float) -> list[str]:
    """``"abstained"`` when there is no answer or its confidence is at most ``threshold``,
    otherwise ``"correct"`` or ``"wrong"``."""
    out = []
    for a in answers:
        if a.answer is None or a.confidence <= threshold:
            out.append("abstained")
        else:
            out.append("correct" if a.correct else "wrong")
    return out
