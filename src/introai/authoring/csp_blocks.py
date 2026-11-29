"""Generated blocks for CSPs: constraint graphs, neighbour tables and inference traces.

- ``constraint-graph example=NAME``: a Mermaid drawing of the constraint graph;
- ``neighbour-table example=NAME lang=pl|en``: each voivodeship with its neighbours;
- ``fc-table example=NAME steps=N lang=pl|en``: the current domains after each of
  N steps of MRV, the first value and forward checking;
- ``ac3-table example=NAME lang=pl|en``: AC-3 arc by arc.

The traces of Part A exercises (``CSP_EXERCISES``) are refused in lesson pages.
"""

from __future__ import annotations

import re

from introai.csp import reference
from introai.csp.examples import COLOURS, CSP_EXAMPLES, CSP_EXERCISES, EXAMPLE_GIVENS, VOIVODESHIPS
from introai.trace import record


class CSPBlockError(ValueError):
    """A CSP block that cannot be rendered."""


SQUARES = dict(zip(COLOURS, ("🟥", "🟩", "🟦", "🟨")))
_LANGS = ("pl", "en")
_TEXT = {
    "pl": {
        "voivodeship": "Województwo",
        "neighbours": "Sąsiedzi",
        "start": "Na starcie",
        "choices": "Wybory MRV: {steps}.",
        "ac3_header": "| Krok | Łuk | Usunięte z X | Dziedzina X | Dopisane do kolejki |",
        "result": "Kolejka jest pusta. Wynik: {domains}.",
        "wipeout": "Dziedzina {var} jest pusta: problem nie ma rozwiązania.",
    },
    "en": {
        "voivodeship": "Voivodeship",
        "neighbours": "Neighbours",
        "start": "Start",
        "choices": "MRV choices: {steps}.",
        "ac3_header": "| Step | Arc | Removed from X | Domain of X | Added to the queue |",
        "result": "The queue is empty. Result: {domains}.",
        "wipeout": "The domain of {var} is empty: the problem has no solution.",
    },
}
_REVEALING = {"fc-table", "ac3-table"}


def reveals_answers(kind: str, params: dict[str, str]) -> bool:
    """Whether a block would show the trace of a Part A exercise."""
    return kind in _REVEALING and params.get("example") in CSP_EXERCISES


def _csp(params: dict[str, str]):
    name = params.get("example")
    if name not in CSP_EXAMPLES:
        raise CSPBlockError(f"unknown example {name!r}")
    return name, CSP_EXAMPLES[name]()


def _lang(params: dict[str, str]) -> dict[str, str]:
    lang = params.get("lang")
    if lang not in _LANGS:
        raise CSPBlockError(f"unknown lang {lang!r}")
    return _TEXT[lang]


def _require_map(csp) -> None:
    if set(csp.variables) != set(VOIVODESHIPS):
        raise CSPBlockError("this block is for the voivodeship map (map_3, map_4, fc_exercise)")


def _value(value) -> str:
    return SQUARES.get(value, str(value))


def _values(values) -> str:
    return ", ".join(_value(v) for v in values) if values else "—"


def _domain(values) -> str:
    if not values:
        return "∅"
    if all(v in SQUARES for v in values):
        return "".join(SQUARES[v] for v in values)
    return "{" + ", ".join(str(v) for v in values) + "}"


def _arc(arc) -> str:
    return f"({arc[0]}, {arc[1]})"


def _voivodeship(code: str) -> str:
    return f"{VOIVODESHIPS[code]} ({code})"


def _mermaid_text(text: str) -> str:
    return text.replace('"', "#quot;").replace("<", "#lt;").replace(">", "#gt;")


def render_constraint_graph(params: dict[str, str]) -> str:
    _, csp = _csp(params)
    ids = {}
    for i, var in enumerate(csp.variables):
        text = str(var)
        ids[var] = text if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", text) else f"v{i}"
    names: dict[frozenset, list[str]] = {}
    pairs = []
    for constraint in csp.constraints:
        key = frozenset(constraint.scope)
        if key not in names:
            names[key] = []
            pairs.append(constraint.scope)
        if constraint.name and constraint.name not in names[key]:
            names[key].append(constraint.name)
    labelled = len({c.name for c in csp.constraints}) > 1
    defined: set = set()

    def node(var) -> str:
        if var in defined:
            return ids[var]
        defined.add(var)
        return f"{ids[var]}(({_mermaid_text(str(var))}))"

    lines = ["```mermaid", "graph LR"]
    for x, y in pairs:
        label = ", ".join(names[frozenset((x, y))])
        link = f'---|"{_mermaid_text(label)}"|' if labelled and label else "---"
        lines.append(f"    {node(x)} {link} {node(y)}")
    for var in csp.variables:
        if var not in defined:
            lines.append(f"    {node(var)}")
    lines.append("```")
    return "\n".join(lines)


def render_neighbour_table(params: dict[str, str]) -> str:
    text = _lang(params)
    _, csp = _csp(params)
    _require_map(csp)
    rows = [
        f"| {_voivodeship(code)} | {', '.join(_voivodeship(n) for n in csp.neighbours(code))} |"
        for code in csp.variables
    ]
    return "\n".join([f"| {text['voivodeship']} | {text['neighbours']} |", "|---|---|", *rows])


def _plural(lang: str, count: int, one: str, few: str, many: str) -> str:
    if lang == "en":
        return f"{count} {one if count == 1 else few}"
    if count == 1:
        return f"{count} {one}"
    if count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        return f"{count} {few}"
    return f"{count} {many}"


def render_fc_table(params: dict[str, str]) -> str:
    text = _lang(params)
    lang = params["lang"]
    name, csp = _csp(params)
    _require_map(csp)
    assignment: dict = {}
    domains = dict(csp.domains)
    for var, value in EXAMPLE_GIVENS.get(name, ()):
        assignment[var] = value
        domains = reference.forward_check(csp, var, value, assignment, domains)
    free = len(csp.variables) - len(assignment)
    try:
        steps = int(params.get("steps", ""))
    except ValueError:
        raise CSPBlockError(f"steps must be a number, got {params.get('steps')!r}") from None
    if not 1 <= steps <= free:
        raise CSPBlockError(f"steps must be between 1 and {free}, got {steps}")

    def column() -> dict:
        return {
            var: f"**= {_value(assignment[var])}**" if var in assignment else _domain(domains[var])
            for var in csp.variables
        }

    columns = [column()]
    headers = [text["start"]]
    choices = []
    for _ in range(steps):
        var = reference.mrv(csp, assignment, domains)
        value = domains[var][0]
        unassigned = sum(1 for n in csp.neighbours(var) if n not in assignment)
        if lang == "pl":
            values = _plural("pl", len(domains[var]), "wartość", "wartości", "wartości")
            neighbours = _plural(
                "pl", unassigned, "nieprzypisany sąsiad", "nieprzypisanych sąsiadów",
                "nieprzypisanych sąsiadów",
            )  # fmt: skip
        else:
            values = _plural("en", len(domains[var]), "value", "values", "values")
            neighbours = _plural(
                "en", unassigned, "unassigned neighbour", "unassigned neighbours", ""
            )
        choices.append(f"{var} ({values}, {neighbours})")
        assignment[var] = value
        new = reference.forward_check(csp, var, value, assignment, domains)
        if new is None:
            raise CSPBlockError(f"{var} = {value} ends in a wipeout; use fewer steps")
        domains = new
        headers.append(f"{var} = {_value(value)}")
        columns.append(column())

    lines = [
        "| " + " | ".join([text["voivodeship"], *headers]) + " |",
        "|" + "---|" * (len(headers) + 1),
    ]
    for var in csp.variables:
        cells = [_voivodeship(var), *(col[var] for col in columns)]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n\n" + text["choices"].format(steps=" → ".join(choices))


def render_ac3_table(params: dict[str, str]) -> str:
    text = _lang(params)
    _, csp = _csp(params)
    with record(kinds={"revise"}) as trace:
        result = reference.ac3(csp)
    rows = []
    for step, event in enumerate(trace.events, start=1):
        data = event.data
        added = ", ".join(_arc(arc) for arc in data["added"]) or "—"
        rows.append(
            f"| {step} | {_arc(data['arc'])} | {_values(data['removed'])} "
            f"| {_domain(data['domain'])} | {added} |"
        )
    separator = "|" + "---|" * (text["ac3_header"].count("|") - 1)
    if result is None:
        summary = text["wipeout"].format(var=trace.events[-1].data["arc"][0])
    else:
        summary = text["result"].format(
            domains=", ".join(f"{var} {_domain(result[var])}" for var in csp.variables)
        )
    return "\n".join([text["ac3_header"], separator, *rows]) + "\n\n" + summary


RENDERERS = {
    "constraint-graph": render_constraint_graph,
    "neighbour-table": render_neighbour_table,
    "fc-table": render_fc_table,
    "ac3-table": render_ac3_table,
}
