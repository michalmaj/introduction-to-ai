"""Generated blocks for module 6: joint tables, Bayes updates, networks and decisions.

- ``joint-table example=NAME lang=pl|en [show=inputs]``: the 2 × 2 joint table with
  its marginals, then marginal and conditional probabilities and the independence
  check (``show=inputs``: the four cells only);
- ``bayes-update example=NAME lang=pl|en [show=inputs]``: the sensor model, then one
  table per reading (prior, likelihood, product, posterior) and natural frequencies of
  10 000 robots for the first reading (``show=inputs``: the model and the readings);
- ``network-tables network=NAME lang=pl|en``: one table per node;
- ``network-diagram network=NAME``: the network as a Mermaid flowchart;
- ``enumeration-trace example=NAME lang=pl|en [show=inputs]``: for each question, every
  completion of the hidden variables with its factors, the sums and the normalization
  (``show=inputs``: the questions);
- ``eu-table example=NAME lang=pl|en [show=inputs]``: states, their probabilities and
  each action's utility, then the expected utilities and the best action
  (``show=inputs``: without the last two);
- ``filter-trace example=NAME lang=pl|en [show=inputs]``: the corridor, the motion and
  sensor models and the events, then one table per event: a reading shows the belief
  before, the likelihood, the product and the belief after; a move shows the belief
  before and after (``show=inputs``: up to the events);
- ``vpi-table example=NAME lang=pl|en [show=inputs]``: the decision table with the
  expected utilities, then the best action in each state, the expected utility with
  perfect information and the VPI (``show=inputs``: the decision table only);
- ``nb-table example=NAME lang=pl|en [show=inputs]``: the training robots and the new
  ones, then the counts and smoothed estimates per label and the posterior of each new
  robot (``show=inputs``: the robots only).

Numbers in tables are rounded to four decimal places and final answers to three;
"≈" marks a rounded number. ``lang=pl`` writes decimals with a comma. For Part A
exercises (``PROBABILITY_EXERCISES``) lesson pages may show only the inputs; network
tables and diagrams show only inputs anyway.
"""

from __future__ import annotations

import itertools
from decimal import ROUND_HALF_UP, Decimal

from introai.probability.decision import FAULTS
from introai.probability.examples import (
    NETWORKS,
    PROBABILITY_EXAMPLES,
    PROBABILITY_EXERCISES,
    CorridorExample,
    DecisionExample,
    JointExample,
    NaiveBayesExample,
    QueryExample,
    SensorExample,
)
from introai.probability.network import BayesNet, parent_rows
from introai.probability.reference import (
    best_action,
    class_posterior,
    expected_utility,
    posterior,
    predict,
    probability,
    train,
    update,
)

KINDS = {
    "joint-table": JointExample,
    "bayes-update": SensorExample,
    "enumeration-trace": QueryExample,
    "eu-table": DecisionExample,
    "filter-trace": CorridorExample,
    "vpi-table": DecisionExample,
    "nb-table": NaiveBayesExample,
}


class ProbabilityBlockError(ValueError):
    """A module 6 block that cannot be rendered."""


_EVENTS = {
    "pl": {
        "H": "silnik jest gorący",
        "S": "robot jest wolny",
        "W": "na polu stoi woda",
        "R": "czujnik wilgoci pokazuje „mokro”",
    },
    "en": {
        "H": "the motor is hot",
        "S": "the robot is slow",
        "W": "water stands on the cell",
        "R": "the moisture sensor reads “wet”",
    },
}

_WORDS = {
    "pl": {
        "fault": "usterka",
        "healthy": "sprawny",
        "alarm": "alarm",
        "silence": "cisza",
    },
    "en": {
        "fault": "fault",
        "healthy": "healthy",
        "alarm": "alarm",
        "silence": "silence",
    },
}

_TEXT = {
    "pl": {
        "total": "Razem",
        "independent": "P({a}) · P({b}) = {pa} · {pb} = {product} = P({a}, {b}), więc {a} i "
        "{b} są niezależne.",
        "dependent": "P({a}) · P({b}) = {pa} · {pb} = {product}, a P({a}, {b}) = {pab}. "
        "Iloczyn różni się od P({a}, {b}), więc {a} i {b} nie są niezależne.",
        "model": "Hipotezy i model czujnika:",
        "hypothesis": "Hipoteza",
        "h": "hipoteza",
        "readings": "Odczyty po kolei: {readings}.",
        "reading": "**Odczyt {k}: {reading}.**",
        "before": "Przed odczytem",
        "product": "Iloczyn",
        "after": "Po odczycie",
        "sum": "Suma",
        "frequencies": "Na 10 000 robotów {fault} ma usterkę i {fault_hit} z nich {verb}. "
        "Sprawnych jest {healthy} i {healthy_hit} z nich {verb}. {Verb} więc "
        "{fault_hit} + {healthy_hit} = {hits} robotów, a usterkę ma {fault_hit} z nich: "
        "{fault_hit} / {hits} {answer}.",
        "verbs": {"alarm": ("podnosi alarm", "Alarm podnosi"), "silence": ("milczy", "Milczy")},
        "final": "Po wszystkich odczytach P({h}) {answer}.",
        "tables": "W tabelach P(X) oznacza P(X = T | wartości rodziców), a P(X = F) = 1 − P(X).",
        "root": "**{name}** (bez rodziców)",
        "parent": "**{name}**, rodzic: {parents}",
        "parents": "**{name}**, rodzice: {parents}",
        "question": "**Pytanie {k}:** P({query}{given}).",
        "hidden": "Zmienne ukryte: {hidden}.",
        "none": "brak",
        "factors": "Czynniki",
        "order": "- czynniki w kolejności zmiennych sieci: {order};",
        "sum_for": "- suma dla {query} = {value}: {sum};",
        "normalized": "- po normalizacji P({query} = T{given}) = {t} / ({t} + {f}) {answer}.",
        "state": "Stan",
        "p_state": "P(stan)",
        "healthy_state": "brak usterek",
        "best": "Najbardziej prawdopodobny stan: {state}, P {p}. "
        "Najlepsza akcja: {action}, EU {eu}.",
        "corridor": "Korytarz to pętla {n} pól, od 0 do {last}; po polu {last} jest znowu "
        "pole 0. „S” oznacza stację ładowania.",
        "cell": "Pole",
        "station": "Stacja",
        "motion": "- model ruchu: {steps};",
        "step": "P(krok = {step}) = {p}",
        "sensor": "- model czujnika: P(„stacja” | pole ze stacją) = {hit}, "
        "P(„stacja” | pole bez stacji) = {false_alarm};",
        "events": "- zdarzenia po kolei: {events};",
        "uniform": "- na początku robot może być na każdym polu z tym samym prawdopodobieństwem.",
        "event_names": {
            "station": "odczyt „stacja”",
            "no station": "odczyt „brak stacji”",
            "move": "ruch",
        },
        "reading_words": {"station": "„stacja”", "no station": "„brak stacji”"},
        "event": "**Zdarzenie {k}: {event}.**",
        "before_reading": "Przed odczytem",
        "after_reading": "Po odczycie",
        "before_move": "Przed ruchem",
        "after_move": "Po ruchu",
        "given_cell": "P({reading} \\| pole)",
        "move_example": "Na przykład pole {cell} po ruchu: {terms} {answer}.",
        "stayed": "robot był na polu {cell} i został",
        "moved": "był na polu {cell} i przesunął się o {step}",
        "stayed_later": "był na polu {cell} i został",
        "moved_first": "robot był na polu {cell} i przesunął się o {step}",
        "final_cell": "Po wszystkich zdarzeniach najbardziej prawdopodobne jest pole {cell}, "
        "P {answer}.",
        "without": "Bez informacji: najlepsza akcja {action}, EU {eu}.",
        "perfect": "Z informacją doskonałą najpierw poznajemy stan, a potem wybieramy "
        "najlepszą akcję dla tego stanu:",
        "best_action": "Najlepsza akcja",
        "utility": "Użyteczność",
        "eu_with": "EU z informacją = {terms} {answer}.",
        "vpi": "VPI = EU z informacją − EU bez informacji = {with_} − ({without}) {answer}.",
        "training": "Roboty uczące:",
        "robot": "Robot",
        "label": "Etykieta",
        "new_robots": "Nowe roboty: {robots}.",
        "and": " i ",
        "smoothing": "Wygładzanie Laplace’a z α = 1: P(objaw | etykieta) = (roboty z objawem "
        "+ 1) / (roboty z etykietą + 2).",
        "robots": "Roboty",
        "p_label": "P(etykieta)",
        "with": "z {symptom}",
        "p_symptom": "P({symptom} \\| etykieta)",
        "new_robot": "**Nowy robot {k}:** {symptoms}.",
        "absent": " Brak objawu wnosi 1 − P(objaw | etykieta).",
        "factors_label": "P(etykieta) · czynniki objawów",
        "posterior_label": "P(etykieta \\| objawy)",
        "likeliest": "Najbardziej prawdopodobna etykieta: {label}, P {answer}.",
    },
    "en": {
        "total": "Total",
        "independent": "P({a}) · P({b}) = {pa} · {pb} = {product} = P({a}, {b}), so {a} and "
        "{b} are independent.",
        "dependent": "P({a}) · P({b}) = {pa} · {pb} = {product}, while P({a}, {b}) = {pab}. "
        "The product differs from P({a}, {b}), so {a} and {b} are not independent.",
        "model": "Hypotheses and the sensor model:",
        "hypothesis": "Hypothesis",
        "h": "hypothesis",
        "readings": "Readings in order: {readings}.",
        "reading": "**Reading {k}: {reading}.**",
        "before": "Before the reading",
        "product": "Product",
        "after": "After the reading",
        "sum": "Sum",
        "frequencies": "Of 10,000 robots, {fault} have the fault and {fault_hit} of them "
        "{verb}. {healthy} are healthy and {healthy_hit} of them {verb}. So {fault_hit} + "
        "{healthy_hit} = {hits} robots {verb}, and {fault_hit} of them have the fault: "
        "{fault_hit} / {hits} {answer}.",
        "verbs": {
            "alarm": ("raise an alarm", "raise an alarm"),
            "silence": ("stay silent", "stay silent"),
        },
        "final": "After all readings P({h}) {answer}.",
        "tables": "In the tables P(X) means P(X = T | the parents' values), "
        "and P(X = F) = 1 − P(X).",
        "root": "**{name}** (no parents)",
        "parent": "**{name}**, parent: {parents}",
        "parents": "**{name}**, parents: {parents}",
        "question": "**Question {k}:** P({query}{given}).",
        "hidden": "Hidden variables: {hidden}.",
        "none": "none",
        "factors": "Factors",
        "order": "- factors in the order of the network's variables: {order};",
        "sum_for": "- sum for {query} = {value}: {sum};",
        "normalized": "- after normalizing, P({query} = T{given}) = {t} / ({t} + {f}) {answer}.",
        "state": "State",
        "p_state": "P(state)",
        "healthy_state": "no faults",
        "best": "The most likely state: {state}, P {p}. The best action: {action}, EU {eu}.",
        "corridor": "The corridor is a loop of {n} cells, 0 to {last}; after cell {last} "
        "comes cell 0 again. “S” marks a charging station.",
        "cell": "Cell",
        "station": "Station",
        "motion": "- motion model: {steps};",
        "step": "P(step = {step}) = {p}",
        "sensor": "- sensor model: P(“station” | a cell with a station) = {hit}, "
        "P(“station” | a cell without a station) = {false_alarm};",
        "events": "- events in order: {events};",
        "uniform": "- at the start the robot is equally likely to be in every cell.",
        "event_names": {
            "station": "reading “station”",
            "no station": "reading “no station”",
            "move": "move",
        },
        "reading_words": {"station": "“station”", "no station": "“no station”"},
        "event": "**Event {k}: {event}.**",
        "before_reading": "Before the reading",
        "after_reading": "After the reading",
        "before_move": "Before the move",
        "after_move": "After the move",
        "given_cell": "P({reading} \\| cell)",
        "move_example": "For example, cell {cell} after the move: {terms} {answer}.",
        "stayed": "the robot was in cell {cell} and stayed",
        "moved": "it was in cell {cell} and moved {step}",
        "stayed_later": "it was in cell {cell} and stayed",
        "moved_first": "the robot was in cell {cell} and moved {step}",
        "final_cell": "After all events the most likely cell is {cell}, P {answer}.",
        "without": "Without information: the best action is {action}, EU {eu}.",
        "perfect": "With perfect information we first learn the state, then choose the best "
        "action for that state:",
        "best_action": "Best action",
        "utility": "Utility",
        "eu_with": "EU with information = {terms} {answer}.",
        "vpi": "VPI = EU with information − EU without information = {with_} − ({without}) "
        "{answer}.",
        "training": "Training robots:",
        "robot": "Robot",
        "label": "Label",
        "new_robots": "New robots: {robots}.",
        "and": " and ",
        "smoothing": "Laplace smoothing with α = 1: P(symptom | label) = (robots with the "
        "symptom + 1) / (robots with the label + 2).",
        "robots": "Robots",
        "p_label": "P(label)",
        "with": "with {symptom}",
        "p_symptom": "P({symptom} \\| label)",
        "new_robot": "**New robot {k}:** {symptoms}.",
        "absent": " An absent symptom contributes 1 − P(symptom | label).",
        "factors_label": "P(label) · symptom factors",
        "posterior_label": "P(label \\| symptoms)",
        "likeliest": "The most likely label: {label}, P {answer}.",
    },
}


def reveals_answers(kind: str, params: dict[str, str]) -> bool:
    """Whether a block would show the answer of a Part A exercise."""
    return (
        kind in KINDS
        and params.get("example") in PROBABILITY_EXERCISES
        and params.get("show") != "inputs"
    )


# --- numbers ------------------------------------------------------------------------------


def _round(value: float, digits: int) -> Decimal:
    """``value`` rounded half up, as by hand: 0.03125 → 0.0313 (``round`` gives 0.0312)."""
    return Decimal(repr(value)).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)


def _plain(value: float, lang: str, digits: int) -> str:
    text = f"{_round(value, digits):.{digits}f}".rstrip("0").rstrip(".")
    if text in ("-0", ""):
        text = "0"
    text = text.replace("-", "−")
    return text.replace(".", ",") if lang == "pl" else text


def _exact(value: float, digits: int) -> bool:
    return abs(float(_round(value, digits)) - value) < 1e-9


def _num(value: float, lang: str, digits: int = 4) -> str:
    """A number for a table: rounded to ``digits`` places, "≈" when rounding changed it."""
    text = _plain(value, lang, digits)
    return text if _exact(value, digits) else f"≈ {text}"


def _eq(value: float, lang: str, digits: int = 3) -> str:
    """ "= x" for an exact result, "≈ x" for a rounded one."""
    sign = "=" if _exact(value, digits) else "≈"
    return f"{sign} {_plain(value, lang, digits)}"


def _count(value: float, lang: str) -> str:
    n = round(value)
    if lang == "en":
        return f"{n:,}"
    return f"{n:,}".replace(",", " ") if n >= 10_000 else str(n)


# --- helpers ------------------------------------------------------------------------------


def _lang(params: dict[str, str]) -> str:
    lang = params.get("lang")
    if lang not in _TEXT:
        raise ProbabilityBlockError(f"lang must be pl or en, got {lang!r}")
    return lang


def _setup(kind: str, params: dict[str, str]):
    name = params.get("example")
    if name not in PROBABILITY_EXAMPLES:
        raise ProbabilityBlockError(f"unknown example {name!r}")
    example = PROBABILITY_EXAMPLES[name]()
    if not isinstance(example, KINDS[kind]):
        raise ProbabilityBlockError(f"{name} is not an example for {kind}")
    lang = _lang(params)
    show = params.get("show", "all")
    if show not in {"inputs", "all"}:
        raise ProbabilityBlockError(f"show must be inputs or all, got {show!r}")
    return example, lang, show == "inputs"


def _network(params: dict[str, str]) -> BayesNet:
    name = params.get("network")
    if name not in NETWORKS:
        raise ProbabilityBlockError(f"unknown network {name!r}")
    return NETWORKS[name]()


def _row(cells) -> str:
    return "|" + "|".join(f" {c} " if c != "" else " " for c in cells) + "|"


def _table(header, rows) -> str:
    return "\n".join([_row(header), "|" + "---|" * len(header), *(_row(r) for r in rows)])


def _tf(value: bool) -> str:
    return "T" if value else "F"


# --- joint-table --------------------------------------------------------------------------


def render_joint_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("joint-table", params)
    text, events = _TEXT[lang], _EVENTS[lang]
    a, b = ex.symbols
    t = ex.table
    intro = f"{a}: {events[a]}. {b}: {events[b]}."
    n = lambda v: _num(v, lang)  # noqa: E731
    pa, pb = t[(True, True)] + t[(True, False)], t[(True, True)] + t[(False, True)]
    if inputs:
        rows = [
            [a, n(t[(True, True)]), n(t[(True, False)])],
            [f"¬{a}", n(t[(False, True)]), n(t[(False, False)])],
        ]
        return intro + "\n\n" + _table(["", b, f"¬{b}"], rows)
    rows = [
        [a, n(t[(True, True)]), n(t[(True, False)]), n(pa)],
        [f"¬{a}", n(t[(False, True)]), n(t[(False, False)]), n(1 - pa)],
        [text["total"], n(pb), n(1 - pb), n(sum(t.values()))],
    ]
    table = _table(["", b, f"¬{b}", text["total"]], rows)
    lines = [
        f"- P({a}) = P({a}, {b}) + P({a}, ¬{b}) = {n(t[(True, True)])} + "
        f"{n(t[(True, False)])} {_eq(pa, lang, 4)}",
        f"- P({b}) = P({a}, {b}) + P(¬{a}, {b}) = {n(t[(True, True)])} + "
        f"{n(t[(False, True)])} {_eq(pb, lang, 4)}",
        f"- P({a} | {b}) = P({a}, {b}) / P({b}) = {n(t[(True, True)])} / {n(pb)} "
        f"{_eq(t[(True, True)] / pb, lang)}",
        f"- P({a} | ¬{b}) = P({a}, ¬{b}) / P(¬{b}) = {n(t[(True, False)])} / {n(1 - pb)} "
        f"{_eq(t[(True, False)] / (1 - pb), lang)}",
    ]
    same = abs(pa * pb - t[(True, True)]) < 1e-9
    check = text["independent" if same else "dependent"].format(
        a=a, b=b, pa=n(pa), pb=n(pb), product=n(pa * pb), pab=n(t[(True, True)])
    )
    return "\n\n".join([intro, table, "\n".join(lines), check])


# --- bayes-update -------------------------------------------------------------------------


def render_bayes_update(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("bayes-update", params)
    text, words = _TEXT[lang], _WORDS[lang]
    word = lambda key: words.get(key, key)  # noqa: E731
    n = lambda v: _num(v, lang)  # noqa: E731
    observations = list(next(iter(ex.likelihood.values())))
    header = [
        text["hypothesis"],
        f"P({text['h']})",
        *(f"P({word(o)} \\| {text['h']})" for o in observations),
    ]
    rows = [[word(h), n(p), *(n(ex.likelihood[h][o]) for o in observations)]
            for h, p in ex.prior.items()]  # fmt: skip
    parts = [
        text["model"],
        _table(header, rows),
        text["readings"].format(readings=", ".join(word(r) for r in ex.readings)),
    ]
    if inputs:
        return "\n\n".join(parts)
    belief = dict(ex.prior)
    for k, reading in enumerate(ex.readings, 1):
        products = {h: belief[h] * ex.likelihood[h][reading] for h in belief}
        after = posterior(belief, ex.likelihood, reading)
        header = [text["hypothesis"], text["before"], f"P({word(reading)} \\| {text['h']})",
                  text["product"], text["after"]]  # fmt: skip
        rows = [
            [word(h), n(belief[h]), n(ex.likelihood[h][reading]), n(products[h]), n(after[h])]
            for h in belief
        ]
        rows.append([text["sum"], "", "", n(sum(products.values())), n(sum(after.values()))])
        parts += [text["reading"].format(k=k, reading=word(reading)), _table(header, rows)]
        if k == 1 and set(ex.prior) == {"fault", "healthy"}:
            parts.append(_frequencies(ex, reading, after["fault"], lang))
        belief = after
    first = next(iter(ex.prior))
    parts.append(text["final"].format(h=word(first), answer=_eq(belief[first], lang)))
    return "\n\n".join(parts)


def _frequencies(ex: SensorExample, reading: str, answer: float, lang: str) -> str:
    text = _TEXT[lang]
    verb, capital = text["verbs"][reading]
    fault = 10_000 * ex.prior["fault"]
    healthy = 10_000 * ex.prior["healthy"]
    fault_hit = fault * ex.likelihood["fault"][reading]
    healthy_hit = healthy * ex.likelihood["healthy"][reading]
    c = lambda v: _count(v, lang)  # noqa: E731
    return text["frequencies"].format(
        fault=c(fault),
        healthy=c(healthy),
        fault_hit=c(fault_hit),
        healthy_hit=c(healthy_hit),
        hits=c(fault_hit + healthy_hit),
        verb=verb,
        Verb=capital,
        answer=_eq(answer, lang),
    )


# --- networks -----------------------------------------------------------------------------


def render_network_tables(params: dict[str, str]) -> str:
    lang = _lang(params)
    network = _network(params)
    text = _TEXT[lang]
    parts = [text["tables"]]
    for node in network:
        if not node.parents:
            parts.append(text["root"].format(name=node.name))
            parts.append(_table([f"P({node.name})"], [[_num(node.cpt[()], lang)]]))
            continue
        key = "parent" if len(node.parents) == 1 else "parents"
        parts.append(text[key].format(name=node.name, parents=", ".join(node.parents)))
        rows = [
            [*map(_tf, row), _num(node.cpt[row], lang)] for row in parent_rows(len(node.parents))
        ]
        parts.append(_table([*node.parents, f"P({node.name})"], rows))
    return "\n\n".join(parts)


def render_network_diagram(params: dict[str, str]) -> str:
    network = _network(params)
    lines = ["```mermaid", "flowchart TD"]
    lines += [f"    {name}" for name in network.variables]
    lines += [f"    {p} --> {node.name}" for node in network for p in node.parents]
    lines.append("```")
    return "\n".join(lines)


# --- enumeration-trace --------------------------------------------------------------------


def _given(network: BayesNet, evidence: dict[str, bool]) -> str:
    items = [f"{v} = {_tf(evidence[v])}" for v in network.variables if v in evidence]
    return " | " + ", ".join(items) if items else ""


def render_enumeration_trace(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("enumeration-trace", params)
    text = _TEXT[lang]
    net, query = ex.network, ex.query
    n = lambda v: _num(v, lang)  # noqa: E731
    parts = []
    for k, evidence in enumerate(ex.evidence, 1):
        given = _given(net, evidence)
        question = text["question"].format(k=k, query=query, given=given)
        if inputs:
            parts.append(question)
            continue
        hidden = [v for v in net.variables if v != query and v not in evidence]
        question += " " + text["hidden"].format(hidden=", ".join(hidden) or text["none"])
        rows, sums = [], {}
        for value in (True, False):
            terms = []
            for values in itertools.product((True, False), repeat=len(hidden)):
                a = {**evidence, query: value, **dict(zip(hidden, values))}
                factors = [probability(net, v, a[v], a) for v in net.variables]
                product = 1.0
                for f in factors:
                    product *= f
                terms.append(product)
                cells = [_tf(value), *map(_tf, values), " · ".join(map(n, factors)), n(product)]
                rows.append(cells)
            sums[value] = terms
        table = _table([query, *hidden, text["factors"], text["product"]], rows)
        plain = lambda v: _plain(v, lang, 4)  # noqa: E731
        lines = [text["order"].format(order=", ".join(net.variables))]
        for value in (True, False):
            terms = sums[value]
            total = " + ".join(map(plain, terms))
            if len(terms) > 1:
                rounded = not all(_exact(v, 4) for v in [*terms, sum(terms)])
                total += f" {'≈' if rounded else '='} {plain(sum(terms))}"
            lines.append(text["sum_for"].format(query=query, value=_tf(value), sum=total))
        t, f = sum(sums[True]), sum(sums[False])
        lines.append(
            text["normalized"].format(
                query=query, given=given, t=plain(t), f=plain(f), answer=_eq(t / (t + f), lang)
            )
        )
        parts += [question, table, "\n".join(lines)]
    return "\n\n".join(parts)


# --- eu-table -----------------------------------------------------------------------------


def _state(state, lang: str) -> str:
    """A state of a decision: a set of faults by name, or a named state in code font."""
    if isinstance(state, frozenset):
        names = [f for f in FAULTS if f in state] + sorted(state - set(FAULTS))
        return ", ".join(names) or _TEXT[lang]["healthy_state"]
    return f"`{state}`"


def _utility(value: float, lang: str) -> str:
    return _num(value, lang, 1)


def render_eu_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("eu-table", params)
    text = _TEXT[lang]
    actions = list(ex.utilities)
    header = [text["state"], text["p_state"], *(f"`{a}`" for a in actions)]
    rows = [
        [_state(s, lang), _num(p, lang), *(_utility(ex.utilities[a][s], lang) for a in actions)]
        for s, p in ex.distribution.items()
    ]
    if inputs:
        return _table(header, rows)
    eus = [expected_utility(ex.distribution, ex.utilities[a]) for a in actions]
    rows.append(["EU", "", *(_utility(eu, lang) for eu in eus)])
    likeliest = max(ex.distribution, key=ex.distribution.get)
    action, eu = best_action(ex.distribution, ex.utilities)
    summary = text["best"].format(
        state=_state(likeliest, lang),
        p=_eq(ex.distribution[likeliest], lang),
        action=f"`{action}`",
        eu=_eq(eu, lang, 1),
    )
    return _table(header, rows) + "\n\n" + summary


# --- filter-trace -------------------------------------------------------------------------


def _belief_row(name: str, values, lang: str) -> list[str]:
    return [name, *(_num(v, lang) for v in values), _num(sum(values), lang)]


def _move_example(before, after, motion, lang: str) -> str:
    """How the largest new belief gathers probability from the cells behind it."""
    text = _TEXT[lang]
    n = len(before)
    cell = max(range(n), key=after.__getitem__)
    terms = []
    for k, (step, p) in enumerate(motion.items()):
        source = (cell - step) % n
        if step == 0:
            why = text["stayed" if k == 0 else "stayed_later"].format(cell=source)
        else:
            why = text["moved_first" if k == 0 else "moved"].format(cell=source, step=step)
        terms.append(f"{_plain(p, lang, 4)} · {_plain(before[source], lang, 4)} ({why})")
    return text["move_example"].format(
        cell=cell, terms=" + ".join(terms), answer=_eq(after[cell], lang)
    )


def render_filter_trace(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("filter-trace", params)
    text = _TEXT[lang]
    corridor, n = ex.corridor, ex.corridor.n
    plain = lambda v: _plain(v, lang, 4)  # noqa: E731
    stations = ["S" if i in corridor.stations else "" for i in range(n)]
    parts = [
        text["corridor"].format(n=n, last=n - 1),
        _table([text["cell"], *map(str, range(n))], [[text["station"], *stations]]),
        "\n".join([
            text["motion"].format(steps=", ".join(
                text["step"].format(step=step, p=plain(p)) for step, p in ex.motion.items()
            )),
            text["sensor"].format(hit=plain(ex.sensor.hit),
                                  false_alarm=plain(ex.sensor.false_alarm)),
            text["events"].format(events=", ".join(text["event_names"][e] for e in ex.events)),
            text["uniform"],
        ]),
    ]  # fmt: skip
    if inputs:
        return "\n\n".join(parts)
    header = ["", *map(str, range(n)), text["sum"]]
    belief = [1 / n] * n
    for k, event in enumerate(ex.events, 1):
        parts.append(text["event"].format(k=k, event=text["event_names"][event]))
        if event == "move":
            after = predict(belief, ex.motion)
            rows = [_belief_row(text["before_move"], belief, lang),
                    _belief_row(text["after_move"], after, lang)]  # fmt: skip
            parts += [_table(header, rows), _move_example(belief, after, ex.motion, lang)]
        else:
            likelihood = corridor.likelihood(event == "station", ex.sensor)
            product = [b * lik for b, lik in zip(belief, likelihood)]
            after = update(belief, likelihood)
            given = text["given_cell"].format(reading=text["reading_words"][event])
            rows = [
                _belief_row(text["before_reading"], belief, lang),
                [given, *(_num(v, lang) for v in likelihood), ""],
                _belief_row(text["product"], product, lang),
                _belief_row(text["after_reading"], after, lang),
            ]
            parts.append(_table(header, rows))
        belief = after
    cell = max(range(n), key=belief.__getitem__)
    parts.append(text["final_cell"].format(cell=cell, answer=_eq(belief[cell], lang)))
    return "\n\n".join(parts)


# --- vpi-table ----------------------------------------------------------------------------


def _signed(value: float, lang: str) -> str:
    """A utility as a factor: negative numbers in parentheses."""
    text = _plain(value, lang, 1)
    return f"({text})" if value < 0 else text


def render_vpi_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("vpi-table", params)
    text = _TEXT[lang]
    actions = list(ex.utilities)
    header = [text["state"], text["p_state"], *(f"`{a}`" for a in actions)]
    rows = [
        [_state(s, lang), _num(p, lang), *(_utility(ex.utilities[a][s], lang) for a in actions)]
        for s, p in ex.distribution.items()
    ]
    if inputs:
        return _table(header, rows)
    eus = [expected_utility(ex.distribution, ex.utilities[a]) for a in actions]
    rows.append(["EU", "", *(_utility(eu, lang) for eu in eus)])
    action, without = best_action(ex.distribution, ex.utilities)
    best_rows, terms, with_ = [], [], 0.0
    for state, p in ex.distribution.items():
        choice = max(actions, key=lambda a: ex.utilities[a][state])
        value = ex.utilities[choice][state]
        best_rows.append([_state(state, lang), _num(p, lang), f"`{choice}`", _utility(value, lang)])
        terms.append(f"{_plain(p, lang, 4)} · {_signed(value, lang)}")
        with_ += p * value
    return "\n\n".join([
        _table(header, rows),
        text["without"].format(action=f"`{action}`", eu=_eq(without, lang, 1)),
        text["perfect"],
        _table([text["state"], text["p_state"], text["best_action"], text["utility"]], best_rows),
        text["eu_with"].format(terms=" + ".join(terms), answer=_eq(with_, lang, 1)),
        text["vpi"].format(with_=_plain(with_, lang, 1), without=_plain(without, lang, 1),
                           answer=_eq(with_ - without, lang, 1)),
    ])  # fmt: skip


# --- nb-table -----------------------------------------------------------------------------


def _symptoms(values: dict[str, bool], lang: str) -> str:
    return ", ".join(f"`{s}` = {_tf(v)}" for s, v in values.items())


def render_nb_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("nb-table", params)
    text = _TEXT[lang]
    names = list(ex.examples[0][0])
    rows = [[str(k), *(_tf(symptoms[s]) for s in names), f"`{label}`"]
            for k, (symptoms, label) in enumerate(ex.examples, 1)]  # fmt: skip
    robots = text["and"].join(f"({_symptoms(q, lang)})" for q in ex.queries)
    parts = [
        text["training"],
        _table([text["robot"], *(f"`{s}`" for s in names), text["label"]], rows),
        text["new_robots"].format(robots=robots),
    ]
    if inputs:
        return "\n\n".join(parts)
    priors, likelihoods = train(ex.examples)
    header = [text["label"], text["robots"], text["p_label"]]
    for s in names:
        header += [text["with"].format(symptom=f"`{s}`"),
                   text["p_symptom"].format(symptom=f"`{s}`")]  # fmt: skip
    rows = []
    for label in priors:
        count = sum(1 for _, lab in ex.examples if lab == label)
        row = [f"`{label}`", str(count), _num(priors[label], lang)]
        for s in names:
            hits = sum(1 for sym, lab in ex.examples if lab == label and sym[s])
            estimate = _eq(likelihoods[label][s], lang, 4)
            row += [str(hits), f"({hits} + 1) / ({count} + 2) {estimate}"]
        rows.append(row)
    parts += [text["smoothing"], _table(header, rows)]
    plain = lambda v: _plain(v, lang, 4)  # noqa: E731
    for k, query in enumerate(ex.queries, 1):
        intro = text["new_robot"].format(k=k, symptoms=_symptoms(query, lang))
        if not all(query.values()):
            intro += text["absent"]
        result = class_posterior(priors, likelihoods, query)
        products, lines = {}, []
        for label in priors:
            factors, product = [plain(priors[label])], priors[label]
            for s, present in query.items():
                p = likelihoods[label][s]
                factors.append(plain(p) if present else f"(1 − {plain(p)})")
                product *= p if present else 1 - p
            products[label] = product
            lines.append([f"`{label}`", " · ".join(factors), _num(product, lang),
                          _num(result[label], lang, 3)])  # fmt: skip
        lines.append([text["sum"], "", _num(sum(products.values()), lang),
                      _num(sum(result.values()), lang, 3)])  # fmt: skip
        header_q = [text["label"], text["factors_label"], text["product"],
                    text["posterior_label"]]  # fmt: skip
        best = max(result, key=result.__getitem__)
        summary = text["likeliest"].format(label=f"`{best}`", answer=_eq(result[best], lang))
        parts += [intro, _table(header_q, lines), summary]
    return "\n\n".join(parts)


RENDERERS = {
    "joint-table": render_joint_table,
    "bayes-update": render_bayes_update,
    "network-tables": render_network_tables,
    "network-diagram": render_network_diagram,
    "enumeration-trace": render_enumeration_trace,
    "eu-table": render_eu_table,
    "filter-trace": render_filter_trace,
    "vpi-table": render_vpi_table,
    "nb-table": render_nb_table,
}
