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
  (``show=inputs``: without the last two).

Numbers in tables are rounded to four decimal places and final answers to three;
"≈" marks a rounded number. ``lang=pl`` writes decimals with a comma. For Part A
exercises (``PROBABILITY_EXERCISES``) lesson pages may show only the inputs; network
tables and diagrams show only inputs anyway.
"""

from __future__ import annotations

import itertools

from introai.probability.decision import FAULTS
from introai.probability.examples import (
    NETWORKS,
    PROBABILITY_EXAMPLES,
    PROBABILITY_EXERCISES,
    DecisionExample,
    JointExample,
    QueryExample,
    SensorExample,
)
from introai.probability.network import BayesNet, parent_rows
from introai.probability.reference import best_action, expected_utility, posterior, probability

KINDS = {
    "joint-table": JointExample,
    "bayes-update": SensorExample,
    "enumeration-trace": QueryExample,
    "eu-table": DecisionExample,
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


def _plain(value: float, lang: str, digits: int) -> str:
    text = f"{round(value, digits):.{digits}f}".rstrip("0").rstrip(".")
    if text in ("-0", ""):
        text = "0"
    text = text.replace("-", "−")
    return text.replace(".", ",") if lang == "pl" else text


def _exact(value: float, digits: int) -> bool:
    return abs(round(value, digits) - value) < 1e-9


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


RENDERERS = {
    "joint-table": render_joint_table,
    "bayes-update": render_bayes_update,
    "network-tables": render_network_tables,
    "network-diagram": render_network_diagram,
    "enumeration-trace": render_enumeration_trace,
    "eu-table": render_eu_table,
}
