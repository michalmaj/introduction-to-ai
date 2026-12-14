"""Generated blocks of module 9 (language models and their limits).

- ``ngram-table example=NAME lang=pl|en [show=inputs]``: the logs and the vocabulary, then
  one row per context: the counts, the total and the probabilities without smoothing and
  with add-*k* (``show=inputs``: the logs and the vocabulary);
- ``temperature-table example=NAME lang=pl|en [show=inputs]``: a distribution, then for each
  temperature p^(1/T), the sum and the normalized values (``show=inputs``: the
  distribution and the temperatures);
- ``perplexity-trace example=NAME lang=pl|en [show=inputs]``: a bigram model and test
  logs, each predicted token with P and ln P, then the perplexity, or "infinite" at the
  first zero (``show=inputs``: the model's logs and the test logs);
- ``verdict-table example=NAME lang=pl|en [show=inputs]``: the register, then each report
  with its verdict and why (``show=inputs``: without the verdict and why);
- ``copy-trace example=NAME lang=pl|en [show=inputs]``: the training logs and a generated
  log, the longest run from each token, and the longest copied run (``show=inputs``: the
  logs only).

The numbers come from ``introai.language.examples``. For the Part A exercises
(``LANGUAGE_EXERCISES``) lesson pages may show only the inputs.
"""

from __future__ import annotations

import math

from introai.authoring.probability_blocks import _eq, _num, _plain, _table
from introai.language.examples import (
    LANGUAGE_EXAMPLES,
    LANGUAGE_EXERCISES,
    CopyExample,
    FormsExample,
    NgramExample,
    PerplexityExample,
    TemperatureExample,
    VerdictExample,
)
from introai.language.text import START

KINDS = {
    "ngram-table": (NgramExample,),
    "temperature-table": (TemperatureExample, FormsExample),
    "perplexity-trace": (PerplexityExample,),
    "verdict-table": (VerdictExample,),
    "copy-trace": (CopyExample,),
}


class LanguageBlockError(ValueError):
    """A module 9 block that cannot be rendered."""


_TEXT = {
    "pl": {
        "and": " i ",
        "logs": "Dzienniki zdarzeń robota, każdy to jedno zdanie: {logs}. Słownik *V*: {vocab} "
        "(|*V*| = {size}).",
        "formula": "P(*w* | kontekst) = (liczba + *k*) / (suma + *k* · |*V*|). Bez wygładzania "
        "*k* = 0, z wygładzaniem add-{k} *k* = {k}.",
        "ngram_header": [
            "Kontekst",
            "Następne zdarzenia (liczby)",
            "Suma",
            "P bez wygładzania",
            "P z add-{k}",
        ],  # fmt: skip
        "other": "każde inne",
        "after": "Rozkład następnego zdarzenia po {context}: {probs}. Temperatury *T*: {temps}.",
        "forms": "Szansa każdej formy przy czasowniku naprawy: {probs}. Temperatury *T*: {temps}.",
        "form_names": {"masculine": "męska (…łem)", "feminine": "żeńska (…łam)"},
        "form_short": {"masculine": "męska", "feminine": "żeńska"},
        "power_rule": "Każde *p* podnosimy do potęgi 1/*T*, a potem dzielimy przez sumę, żeby "
        "wyniki znów sumowały się do 1.",
        "temperature_header": ["*T*", "*p*<sup>1/*T*</sup>", "Suma", "Po normalizacji"],
        "model": "Model: bigramy z dzienników {logs}; słownik ma {size} słów razem z `</s>`. "
        "Dzienniki testowe: {tests}.",
        "plain": "bez wygładzania",
        "smoothed": "z add-{k}",
        "smoothed_title": "add-{k}",
        "ppl_rule": "Perpleksja to exp(−średnia ln P) po wszystkich przewidywanych tokenach, "
        "razem z `</s>`, bez `<s>`.",
        "ppl_header": ["Krok", "Kontekst", "Token", "P", "ln P"],
        "ppl_sum": "Suma ln P {total}, średnia {mean}, perpleksja = exp(−średnia) {value}.",
        "ppl_inf": "P = 0, więc perpleksja jest nieskończona.",
        "register": "Rejestr serwisowy:",
        "register_header": ["Robot", "Objawy", "Naprawa"],
        "facts": "Fakty odczytane z raportów:",
        "facts_header": ["Raport", "Robot", "Objawy", "Naprawy"],
        "verdict_header": ["Werdykt", "Dlaczego"],
        "no_robot": "raport nie podaje robota",
        "unknown": "robota {robot} nie ma w rejestrze",
        "same": "objawy i naprawa jak w rejestrze",
        "symptoms_differ": "objawy inne niż w rejestrze",
        "no_repair": "brak naprawy, a rejestr ma jedną",
        "many_repairs": "więcej niż jedna naprawa, a rejestr ma jedną",
        "repair_differs": "naprawa inna niż w rejestrze ({repair})",
        "copy_logs": "Dzienniki uczące: {logs}. Dziennik wygenerowany: {generated}.",
        "copy_header": [
            "Od tokenu",
            "Najdłuższy fragment od tego miejsca, który jest w jednym dzienniku uczącym",
            "Długość",
            "Dziennik",
        ],  # fmt: skip
        "copy_result": "Najdłuższy skopiowany fragment: {run} (długość {length}), z dziennika "
        "{log}.",
        "copy_none": "Żaden token wygenerowanego dziennika nie występuje w dziennikach uczących.",
    },
    "en": {
        "and": " and ",
        "logs": "Robot event logs, each one sentence: {logs}. Vocabulary *V*: {vocab} "
        "(|*V*| = {size}).",
        "formula": "P(*w* | context) = (count + *k*) / (total + *k* · |*V*|). Without "
        "smoothing *k* = 0, with add-{k} smoothing *k* = {k}.",
        "ngram_header": [
            "Context",
            "Next events (counts)",
            "Total",
            "P without smoothing",
            "P with add-{k}",
        ],  # fmt: skip
        "other": "any other",
        "after": "The next event's distribution after {context}: {probs}. Temperatures *T*: "
        "{temps}.",
        "forms": "The chance of each form at the repair verb: {probs}. Temperatures *T*: {temps}.",
        "form_names": {"masculine": "masculine (…łem)", "feminine": "feminine (…łam)"},
        "form_short": {"masculine": "masculine", "feminine": "feminine"},
        "power_rule": "Raise each *p* to the power 1/*T*, then divide by the sum, so that the "
        "results add up to 1 again.",
        "temperature_header": ["*T*", "*p*<sup>1/*T*</sup>", "Sum", "Normalized"],
        "model": "Model: bigrams of the logs {logs}; the vocabulary has {size} words, `</s>` "
        "included. Test logs: {tests}.",
        "plain": "without smoothing",
        "smoothed": "with add-{k}",
        "smoothed_title": "add-{k}",
        "ppl_rule": "Perplexity is exp(−mean ln P) over every predicted token, `</s>` "
        "included, `<s>` never.",
        "ppl_header": ["Step", "Context", "Token", "P", "ln P"],
        "ppl_sum": "Sum of ln P {total}, mean {mean}, perplexity = exp(−mean) {value}.",
        "ppl_inf": "P = 0, so the perplexity is infinite.",
        "register": "The service register:",
        "register_header": ["Robot", "Symptoms", "Repair"],
        "facts": "Facts read from the reports:",
        "facts_header": ["Report", "Robot", "Symptoms", "Repairs"],
        "verdict_header": ["Verdict", "Why"],
        "no_robot": "the report names no robot",
        "unknown": "the register has no robot {robot}",
        "same": "symptoms and repair as in the register",
        "symptoms_differ": "symptoms differ from the register's",
        "no_repair": "no repair; the register has one",
        "many_repairs": "more than one repair; the register has one",
        "repair_differs": "a different repair from the register's ({repair})",
        "copy_logs": "Training logs: {logs}. Generated log: {generated}.",
        "copy_header": [
            "From token",
            "The longest run from here that is in one training log",
            "Length",
            "Log",
        ],  # fmt: skip
        "copy_result": "The longest copied run: {run} (length {length}), from log {log}.",
        "copy_none": "No token of the generated log appears in the training logs.",
    },
}


def reveals_answers(kind: str, params: dict[str, str]) -> bool:
    """Whether a block would show the answer of a Part A exercise."""
    return (
        kind in KINDS
        and params.get("example") in LANGUAGE_EXERCISES
        and params.get("show") != "inputs"
    )


def _setup(kind: str, params: dict[str, str]):
    name = params.get("example")
    if name not in LANGUAGE_EXAMPLES:
        raise LanguageBlockError(f"unknown example {name!r}")
    example = LANGUAGE_EXAMPLES[name]()
    if not isinstance(example, KINDS[kind]):
        raise LanguageBlockError(f"{name} is not an example for {kind}")
    lang = params.get("lang")
    if lang not in _TEXT:
        raise LanguageBlockError(f"lang must be pl or en, got {lang!r}")
    show = params.get("show", "all")
    if show not in {"inputs", "all"}:
        raise LanguageBlockError(f"show must be inputs or all, got {show!r}")
    return example, lang, show == "inputs"


def _code(token: str) -> str:
    return f"`{token}`"


def _log(text: str) -> str:
    return f"`{text}`"


def _list(items, lang: str) -> str:
    items = [str(i) for i in items]
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + _TEXT[lang]["and"] + items[-1]


def _k(k: float) -> str:
    return f"{k:g}"


def _pairs(values: dict[str, float], lang: str, names=None) -> str:
    names = names or {}
    return "; ".join(f"{names.get(w, _code(w))} {_num(v, lang)}" for w, v in values.items())


# --- ngram-table --------------------------------------------------------------------------


def render_ngram_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("ngram-table", params)
    text = _TEXT[lang]
    vocab = ex.vocabulary()
    intro = text["logs"].format(
        logs=", ".join(_log(log) for log in ex.logs),
        vocab=", ".join(_code(w) for w in vocab),
        size=len(vocab),
    )
    if inputs:
        return intro
    counts = ex.counts()
    contexts = [(START,)] + [(w,) for w in vocab if (w,) in counts]
    rows = []
    for context in contexts:
        following = counts[context]
        order = sorted(following, key=lambda w: (-following[w], vocab.index(w)))
        total = sum(following.values())
        smoothed = {w: (following[w] + ex.k) / (total + ex.k * len(vocab)) for w in order}
        other = ex.k / (total + ex.k * len(vocab))
        cells = _pairs(smoothed, lang)
        if len(order) < len(vocab):
            cells += f"; {text['other']} {_num(other, lang)}"
        rows.append([
            _code(context[0]),
            ", ".join(f"{_code(w)} {following[w]}" for w in order),
            str(total),
            _pairs({w: following[w] / total for w in order}, lang),
            cells,
        ])  # fmt: skip
    header = [h.format(k=_k(ex.k)) for h in text["ngram_header"]]
    return "\n\n".join([intro, text["formula"].format(k=_k(ex.k)), _table(header, rows)])


# --- temperature-table --------------------------------------------------------------------


def render_temperature_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("temperature-table", params)
    text = _TEXT[lang]
    probs = ex.probabilities()
    order = sorted(probs, key=lambda w: -probs[w])
    temps = _list([_plain(t, lang, 4) for t in ex.temperatures], lang)
    if isinstance(ex, FormsExample):
        names, short = text["form_names"], text["form_short"]
        intro = text["forms"].format(
            probs=_pairs({w: probs[w] for w in order}, lang, names), temps=temps
        )
    else:
        short = None
        intro = text["after"].format(
            context=_code(ex.context), probs=_pairs({w: probs[w] for w in order}, lang),
            temps=temps,
        )  # fmt: skip
    if inputs:
        return intro
    rows = []
    for t in ex.temperatures:
        powered, tempered = ex.powered(t), ex.tempered(t)
        rows.append([
            _plain(t, lang, 4),
            _pairs({w: powered[w] for w in order}, lang, short),
            _num(sum(powered.values()), lang),
            _pairs({w: tempered[w] for w in order}, lang, short),
        ])  # fmt: skip
    return "\n\n".join([intro, text["power_rule"], _table(text["temperature_header"], rows)])


# --- perplexity-trace ---------------------------------------------------------------------


def _setting(k: float, lang: str, title: bool = False) -> str:
    text = _TEXT[lang]
    if k == 0:
        return text["plain"]
    return text["smoothed_title" if title else "smoothed"].format(k=_k(k))


def _log_value(p: float, lang: str) -> str:
    if p == 0:
        return "−∞"
    return _num(math.log(p), lang) if p != 1 else "0"


def render_perplexity_trace(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("perplexity-trace", params)
    text = _TEXT[lang]
    intro = text["model"].format(
        logs=", ".join(_log(log) for log in ex.logs),
        size=len(ex.vocabulary()),
        tests=", ".join(f"{_log(log)} {_setting(k, lang)}" for log, k in ex.tests),
    )
    if inputs:
        return intro
    parts = [intro, text["ppl_rule"]]
    for log, k in ex.tests:
        steps = ex.steps(log, k)
        rows = [
            [str(i), _code(c), _code(w), _num(p, lang), _log_value(p, lang)]
            for i, (c, w, p) in enumerate(steps, 1)
        ]
        parts += [f"**{_log(log)}, {_setting(k, lang, title=True)}**",
                  _table(text["ppl_header"], rows)]  # fmt: skip
        if steps[-1][2] == 0:
            parts.append(text["ppl_inf"])
            continue
        total = sum(math.log(p) for _, _, p in steps)
        mean = total / len(steps)
        parts.append(
            text["ppl_sum"].format(
                total=_eq(total, lang, 4),
                mean=_eq(mean, lang, 4),
                value=_eq(ex.perplexity(log, k), lang, 3),
            )  # fmt: skip
        )
    return "\n\n".join(parts)


# --- verdict-table ------------------------------------------------------------------------


def _why(facts, register, lang: str) -> str:
    text = _TEXT[lang]
    if facts.robot is None:
        return text["no_robot"]
    if facts.robot not in register:
        return text["unknown"].format(robot=facts.robot)
    record = register[facts.robot]
    reasons = []
    if set(facts.symptoms) != set(record.symptoms):
        reasons.append(text["symptoms_differ"])
    if not facts.repairs:
        reasons.append(text["no_repair"])
    elif len(facts.repairs) > 1:
        reasons.append(text["many_repairs"])
    elif facts.repairs[0] != record.repair:
        reasons.append(text["repair_differs"].format(repair=_code(record.repair)))
    return "; ".join(reasons) or text["same"]


def render_verdict_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("verdict-table", params)
    text = _TEXT[lang]
    register_rows = [
        [robot, ", ".join(_code(s) for s in symptoms), _code(repair)]
        for robot, symptoms, repair in ex.register_rows
    ]
    header = list(text["facts_header"])
    if not inputs:
        header += text["verdict_header"]
    register = ex.register()
    rows = []
    for i, ((robot, symptoms, repairs), facts, verdict) in enumerate(
        zip(ex.reports, ex.facts(), ex.verdicts(), strict=True), 1
    ):
        row = [str(i), robot or "—", ", ".join(_code(s) for s in symptoms) or "—",
               ", ".join(_code(r) for r in repairs) or "—"]  # fmt: skip
        if not inputs:
            row += [_code(verdict), _why(facts, register, lang)]
        rows.append(row)
    return "\n\n".join([
        text["register"], _table(text["register_header"], register_rows),
        text["facts"], _table(header, rows),
    ])  # fmt: skip


# --- copy-trace ---------------------------------------------------------------------------


def render_copy_trace(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("copy-trace", params)
    text = _TEXT[lang]
    intro = text["copy_logs"].format(
        logs=", ".join(f"{i}. {_log(log)}" for i, log in enumerate(ex.logs, 1)),
        generated=_log(ex.generated),
    )
    if inputs:
        return intro
    rows = [
        [
            str(i),
            _log(" ".join(piece)) if piece else "—",
            str(len(piece)),
            str(where + 1) if where >= 0 else "—",
        ]  # fmt: skip
        for i, (piece, where) in enumerate(ex.runs(), 1)
    ]
    piece, where = ex.run()
    if piece:
        result = text["copy_result"].format(
            run=_log(" ".join(piece)), length=len(piece), log=where + 1
        )
    else:
        result = text["copy_none"]
    return "\n\n".join([intro, _table(text["copy_header"], rows), result])


RENDERERS = {
    "ngram-table": render_ngram_table,
    "temperature-table": render_temperature_table,
    "perplexity-trace": render_perplexity_trace,
    "verdict-table": render_verdict_table,
    "copy-trace": render_copy_trace,
}
