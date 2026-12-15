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
  logs only);
- ``bpe-trace example=NAME lang=pl|en [show=inputs]``: word counts, then one row per merge:
  the most frequent pairs (all tied ones), the chosen pair and the words after the merge
  (``show=inputs``: the word counts and the number of merges);
- ``encode-trace example=NAME lang=pl|en [show=inputs]``: rules in order, then for each
  word one row per rule: whether it changed the word and the symbols after it
  (``show=inputs``: the rules and the words);
- ``f1-table example=NAME lang=pl|en [show=inputs]``: a question and its reference answer,
  then one row per answer: the tokens without punctuation, common tokens, P, R, F1, exact
  match and whether the answer is true (``show=inputs``: the question, the reference and
  the answers with their truth);
- ``score-table example=NAME lang=pl|en [show=inputs]``: each system's outcomes, their
  counts and the score at each penalty (``show=inputs``: the outcomes and the penalties);
- ``calibration-table example=NAME lang=pl|en``: answers sorted by confidence, then one
  row per bin with the mean confidence, the accuracy and the count.

The numbers come from ``introai.language.examples``. For the Part A exercises
(``LANGUAGE_EXERCISES``) lesson pages may show only the inputs.
"""

from __future__ import annotations

import math

from introai.authoring.probability_blocks import _eq, _num, _plain, _table
from introai.language.examples import (
    LANGUAGE_EXAMPLES,
    LANGUAGE_EXERCISES,
    BpeExample,
    CalibrationExample,
    CopyExample,
    EncodeExample,
    F1Example,
    FormsExample,
    NgramExample,
    PerplexityExample,
    ScoreExample,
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
    "bpe-trace": (BpeExample,),
    "encode-trace": (EncodeExample,),
    "f1-table": (F1Example,),
    "score-table": (ScoreExample,),
    "calibration-table": (CalibrationExample,),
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

_MORE_TEXT = {
    "pl": {
        "bpe_words": "Słowa z dziennika robota i ich liczby: {words}. Liczba scaleń: {merges}.",
        "bpe_rule": "Każde słowo zaczyna jako ciąg swoich znaków zakończony `</w>`. W każdym "
        "kroku liczymy pary sąsiednich symboli, każdą tyle razy, ile razy występuje jej słowo, "
        "i scalamy najczęstszą parę. Przy remisie wybieramy najmniejszą parę: porównujemy lewe "
        "symbole, a gdy są równe, prawe, tak jak Python porównuje krotki napisów.",
        "bpe_header": [
            "Krok",
            "Najczęstsze pary (liczba)",
            "Scalamy",
            "Słowa po scaleniu (liczby)",
        ],  # fmt: skip
        "bpe_rules": "Reguły w kolejności nauki: {rules}.",
        "encode_inputs": "Reguły w kolejności: {rules}. Słowa: {words}.",
        "encode_rule": "Słowo dzielimy na znaki i `</w>`, a potem stosujemy reguły po kolei, "
        "każdą w całym słowie, od lewej do prawej.",
        "encode_header": ["Słowo", "Krok", "Czy zmienia słowo", "Symbole"],
        "split": "podział na znaki",
        "yes": "tak",
        "no": "nie",
        "encode_tokens": "Tokeny: {tokens}.",
        "f1_question": "Pytanie: „{question}” Odpowiedź wzorcowa: „{reference}”, tokeny: {tokens}.",
        "f1_rule": "Tokeny porównujemy bez interpunkcji. Wspólne tokeny liczymy z "
        "powtórzeniami: token, który jest dwa razy w obu listach, liczy się dwa razy. "
        "Precyzja P = wspólne / tokeny odpowiedzi, pełność R = wspólne / tokeny wzorca, "
        "F1 = 2PR / (P + R); bez wspólnych tokenów F1 = 0.",
        "f1_header": [
            "Odpowiedź",
            "Tokeny bez interpunkcji",
            "Wspólne",
            "P",
            "R",
            "F1",
            "Dokładna zgodność",
            "Prawdziwa?",
        ],  # fmt: skip
        "truth": {"correct": "tak", "wrong": "nie", "abstained": "bez odpowiedzi"},
        "truth_inputs": {
            "correct": "prawdziwa",
            "wrong": "fałszywa",
            "abstained": "bez odpowiedzi",
        },
        "f1_answers": "Odpowiedzi: {answers}.",
        "quote": "„{}”",
        "score_intro": "{n} pytań, dwa systemy: ✓ odpowiedź poprawna, ✗ błędna, ? „nie wiem”.",
        "score_rule": "Wynik = (poprawne − kara · błędne) / liczba pytań, więc „nie wiem” daje 0.",
        "score_penalty": "Kara za błędną odpowiedź: {penalties}.",
        "score_header": ["System", "Odpowiedzi", "Poprawne", "Błędne", "„Nie wiem”"],
        "score_column": "Wynik, kara {penalty}",
        "systems": {"careful": "ostrożny", "guesser": "zgadujący"},
        "cal_intro": "Odpowiedzi od najpewniejszej: {answers} (✓ poprawna, ✗ błędna). "
        "Przedziały: {bins} o szerokości {width}. Pewność równa granicy trafia do wyższego "
        "przedziału, a 1 do ostatniego.",
        "cal_header": ["Przedział pewności", "Odpowiedzi", "Średnia pewność", "Trafność", "Liczba"],
        "interval": "{a}; {b}",
    },
    "en": {
        "bpe_words": "Words from a robot's log and their counts: {words}. Number of merges: "
        "{merges}.",
        "bpe_rule": "Each word starts as its characters followed by `</w>`. Each step counts "
        "the pairs of neighbouring symbols, each as many times as its word occurs, and merges "
        "the most frequent pair. A tie goes to the smallest pair: compare the left symbols, "
        "and when they are equal the right ones, as Python compares tuples of strings.",
        "bpe_header": [
            "Step",
            "Most frequent pairs (count)",
            "Merge",
            "Words after the merge (counts)",
        ],  # fmt: skip
        "bpe_rules": "The rules in the order learned: {rules}.",
        "encode_inputs": "The rules in order: {rules}. Words: {words}.",
        "encode_rule": "Split the word into its characters and `</w>`, then apply the rules "
        "one by one, each over the whole word, from left to right.",
        "encode_header": ["Word", "Step", "Changes the word", "Symbols"],
        "split": "split into characters",
        "yes": "yes",
        "no": "no",
        "encode_tokens": "Tokens: {tokens}.",
        "f1_question": 'Question: "{question}" Reference answer: "{reference}", tokens: {tokens}.',
        "f1_rule": "Tokens are compared without punctuation. Common tokens are counted with "
        "repetitions: a token that is twice in both lists counts twice. Precision P = common "
        "/ answer tokens, recall R = common / reference tokens, F1 = 2PR / (P + R); with no "
        "common token F1 = 0.",
        "f1_header": [
            "Answer",
            "Tokens without punctuation",
            "Common",
            "P",
            "R",
            "F1",
            "Exact match",
            "True?",
        ],  # fmt: skip
        "truth": {"correct": "yes", "wrong": "no", "abstained": "no answer"},
        "truth_inputs": {"correct": "true", "wrong": "false", "abstained": "no answer"},
        "f1_answers": "Answers: {answers}.",
        "quote": '"{}"',
        "score_intro": "{n} questions, two systems: ✓ a correct answer, ✗ a wrong one, "
        '? "I don\'t know".',
        "score_rule": "Score = (correct − penalty · wrong) / number of questions, so "
        '"I don\'t know" scores 0.',
        "score_penalty": "The penalty for a wrong answer: {penalties}.",
        "score_header": ["System", "Answers", "Correct", "Wrong", '"I don\'t know"'],
        "score_column": "Score, penalty {penalty}",
        "systems": {"careful": "careful", "guesser": "guesser"},
        "cal_intro": "The answers from the most confident: {answers} (✓ correct, ✗ wrong). "
        "Bins: {bins}, each {width} wide. A confidence on an edge goes to the higher bin, and "
        "1 to the last one.",
        "cal_header": ["Confidence bin", "Answers", "Mean confidence", "Accuracy", "Count"],
        "interval": "{a}, {b}",
    },
}
for _lang, _more in _MORE_TEXT.items():
    _TEXT[_lang].update(_more)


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


# --- bpe-trace and encode-trace -----------------------------------------------------------


def _pair(pair) -> str:
    return f"({_code(pair[0])}, {_code(pair[1])})"


def _symbols(symbols) -> str:
    return _code(" ".join(symbols))


def _rules(rules) -> str:
    return ", ".join(f"{i}. {_pair(rule)}" for i, rule in enumerate(rules, 1))


def render_bpe_trace(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("bpe-trace", params)
    text = _TEXT[lang]
    intro = text["bpe_words"].format(
        words=", ".join(f"{_code(w)} {c}" for w, c in ex.counts.items()), merges=ex.merges
    )
    if inputs:
        return intro
    rows = [
        [
            str(i),
            ", ".join(_pair(p) for p in step.tied) + f": {step.count}",
            f"{_code(step.chosen[0])} + {_code(step.chosen[1])} → {_code(''.join(step.chosen))}",
            ", ".join(f"{_symbols(w)} {c}" for w, c in step.words.items()),
        ]
        for i, step in enumerate(ex.steps(), 1)
    ]
    return "\n\n".join([
        intro,
        text["bpe_rule"],
        _table(text["bpe_header"], rows),
        text["bpe_rules"].format(rules=_rules(ex.rules())),
    ])  # fmt: skip


def render_encode_trace(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("encode-trace", params)
    text = _TEXT[lang]
    intro = text["encode_inputs"].format(
        rules=_rules(ex.rules), words=", ".join(_code(w) for w in ex.words)
    )
    if inputs:
        return intro
    rows = []
    for word in ex.words:
        rows.append([_code(word), text["split"], "—", _symbols([*word, "</w>"])])
        for i, (rule, (changed, symbols)) in enumerate(zip(ex.rules, ex.trace(word)), 1):
            rows.append(["", f"{i}. {_pair(rule)}", text["yes" if changed else "no"],
                         _symbols(symbols)])  # fmt: skip
    tokens = "; ".join(
        f"{_code(word)} → {', '.join(_code(t) for t in pieces)}"
        for word, pieces in zip(ex.words, ex.encodings())
    )
    return "\n\n".join([
        intro,
        text["encode_rule"],
        _table(text["encode_header"], rows),
        text["encode_tokens"].format(tokens=tokens),
    ])  # fmt: skip


# --- f1-table -----------------------------------------------------------------------------


def render_f1_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("f1-table", params)
    text = _TEXT[lang]
    quote = text["quote"].format
    intro = text["f1_question"].format(
        question=ex.question(lang),
        reference=ex.reference_pl if lang == "pl" else ex.reference_en,
        tokens=", ".join(_code(t) for t in ex.reference(lang)),
    )
    if inputs:
        answers = "; ".join(
            f"{i}. {quote(pl if lang == 'pl' else en)} ({text['truth_inputs'][outcome]})"
            for i, (pl, en, outcome) in enumerate(ex.answers, 1)
        )
        return "\n\n".join([intro, text["f1_answers"].format(answers=answers)])
    rows = [
        [
            quote(row.text),
            _code(" ".join(row.tokens)) if row.tokens else "—",
            str(row.common),
            _num(row.precision, lang, 3),
            _num(row.recall, lang, 3),
            _num(row.f1, lang, 3),
            text["yes" if row.exact else "no"],
            text["truth"][row.outcome],
        ]
        for row in ex.rows(lang)
    ]
    return "\n\n".join([intro, text["f1_rule"], _table(text["f1_header"], rows)])


# --- score-table --------------------------------------------------------------------------

_MARKS = {"correct": "✓", "wrong": "✗", "abstained": "?"}


def render_score_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("score-table", params)
    text = _TEXT[lang]
    size = len(next(iter(ex.systems.values())))
    intro = text["score_intro"].format(n=size)
    names = text["systems"]
    marks = {name: " ".join(_MARKS[o] for o in outcomes) for name, outcomes in ex.systems.items()}
    if inputs:
        penalties = _list([_plain(p, lang, 3) for p in ex.penalties], lang)
        rows = [[names.get(name, name), marks[name]] for name in ex.systems]
        return "\n\n".join([
            f"{intro} {text['score_penalty'].format(penalties=penalties)}",
            _table(text["score_header"][:2], rows),
        ])  # fmt: skip
    counts, scores = ex.counts(), ex.scores()
    header = text["score_header"] + [
        text["score_column"].format(penalty=_plain(p, lang, 3)) for p in ex.penalties
    ]
    rows = [
        [
            names.get(name, name),
            marks[name],
            *(str(c) for c in counts[name]),
            *(_num(v, lang, 3) for v in scores[name]),
        ]  # fmt: skip
        for name in ex.systems
    ]
    return "\n\n".join([f"{intro} {text['score_rule']}", _table(header, rows)])


# --- calibration-table --------------------------------------------------------------------


def render_calibration_table(params: dict[str, str]) -> str:
    ex, lang, _ = _setup("calibration-table", params)
    text = _TEXT[lang]
    marks = {True: "✓", False: "✗"}

    def answer(c, ok):
        return f"{_plain(c, lang, 4)} {marks[bool(ok)]}"

    intro = text["cal_intro"].format(
        answers=", ".join(answer(c, ok) for c, ok in ex.sorted()),
        bins=ex.bins,
        width=_plain(1 / ex.bins, lang, 4),
    )
    rows = []
    for b, row in enumerate(ex.table()):
        a, z = _plain(b / ex.bins, lang, 4), _plain((b + 1) / ex.bins, lang, 4)
        last = b == ex.bins - 1
        interval = "[" + text["interval"].format(a=a, b=z) + ("]" if last else ")")
        members = [(c, ok) for c, ok in ex.sorted() if min(int(c * ex.bins), ex.bins - 1) == b]
        if row is None:
            rows.append([interval, "—", "—", "—", "0"])
            continue
        mean, accuracy, count = row
        rows.append([interval, ", ".join(answer(c, ok) for c, ok in members),
                     _num(mean, lang), _num(accuracy, lang), str(count)])  # fmt: skip
    return "\n\n".join([intro, _table(text["cal_header"], rows)])


RENDERERS = {
    "ngram-table": render_ngram_table,
    "temperature-table": render_temperature_table,
    "perplexity-trace": render_perplexity_trace,
    "verdict-table": render_verdict_table,
    "copy-trace": render_copy_trace,
    "bpe-trace": render_bpe_trace,
    "encode-trace": render_encode_trace,
    "f1-table": render_f1_table,
    "score-table": render_score_table,
    "calibration-table": render_calibration_table,
}
