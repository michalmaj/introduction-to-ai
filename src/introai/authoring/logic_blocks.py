"""Generated blocks for module 5: truth tables, hall models and chaining traces.

- ``truth-table example=NAME lang=pl|en [show=inputs]``: every assignment with the
  sentences and the KB, the models in bold, then the queries in the models;
- ``hall-models example=NAME lang=pl|en [show=inputs]``: the hall with what the robot
  felt, then the assignments of water to the frontier and what follows;
- ``fc-trace example=NAME lang=pl|en [show=inputs]``: forward chaining, fact by fact;
- ``bc-trace example=NAME lang=pl|en [show=inputs]``: backward chaining's questions
  with their chains of goals, and the proof.

For Part A exercises (``LOGIC_EXERCISES``) lesson pages may show only the inputs.
"""

from __future__ import annotations

import itertools

from introai.authoring.wording import plural
from introai.logic.examples import (
    LOGIC_EXAMPLES,
    LOGIC_EXERCISES,
    BackwardExample,
    ForwardExample,
    HallExample,
    TruthTableExample,
)
from introai.logic.formula import show
from introai.logic.hall import water
from introai.logic.reference import (
    backward_chain,
    evaluate,
    explain,
    forward_chain_steps,
    frontier_models,
    tt_entails,
)

KINDS = {
    "truth-table": TruthTableExample,
    "hall-models": HallExample,
    "fc-trace": ForwardExample,
    "bc-trace": BackwardExample,
}


class LogicBlockError(ValueError):
    """A module 5 block that cannot be rendered."""


_TEXT = {
    "pl": {
        "kb": "Baza wiedzy KB składa się ze zdań: {sentences}. Pytania: {queries}.",
        "models": "Modele KB (pogrubione wiersze, symbole w kolejności {order}): {models}.",
        "no_models": "KB nie ma modeli: z bazy sprzecznej wynika każde zdanie.",
        "model_header": "Model KB",
        "entailed": "Wynika z KB?",
        "yes": "tak",
        "no": "nie",
        "hall": "Hala {rows} × {cols}. Robot odwiedził pola {visited}, w tej kolejności.",
        "and": "i",
        "dry": "sucho",
        "damp": "wilgotno",
        "frontier": "Na każdym z pól granicy {cells} może stać woda albo nie: {count}.",
        "assignment": ("przypisanie", "przypisania", "przypisań"),
        "agrees": "Zgodne z obserwacjami?",
        "safe": "- bezpieczne (bez wody we wszystkich zgodnych przypisaniach): {cells}",
        "water": "- na pewno woda: {cells}",
        "unknown": "- nie wiadomo: {cells}",
        "none": "brak",
        "rules": "Reguły:",
        "facts": "Fakty na początku: {facts}.",
        "fc_header": "| Krok | Fakt z agendy | Liczniki, które się zmieniają | Odpalone reguły "
        "| Agenda po kroku |",
        "rule": "reguła {k}: {count}",
        "skipped": "już znany, pomijamy",
        "fc_end": "Znane fakty, po kolei: {facts}. Liczniki na końcu: {counts}.",
        "goal": "Cel: {goal}. Odpowiedzi użytkownika: {answers}.",
        "bc_header": "| Pytanie | Obserwacja | Łańcuch celów („dlaczego?”) | Odpowiedź |",
        "proved": "Cel {goal} wynika z reguły {k}. Dowód („jak?”):",
        "observed": "Cel {goal} jest obserwacją potwierdzoną przez użytkownika.",
        "failed": "Celu {goal} nie da się udowodnić.",
    },
    "en": {
        "kb": "The knowledge base KB consists of the sentences: {sentences}. Queries: {queries}.",
        "models": "Models of KB (rows in bold, symbols in the order {order}): {models}.",
        "no_models": "KB has no models: an inconsistent base entails every sentence.",
        "model_header": "Model of KB",
        "entailed": "Entailed by KB?",
        "yes": "yes",
        "no": "no",
        "hall": "A {rows} × {cols} hall. The robot visited {visited}, in this order.",
        "and": "and",
        "dry": "dry",
        "damp": "damp",
        "frontier": "The frontier cells {cells} may each have water or not: {count}.",
        "assignment": ("assignment", "assignments", "assignments"),
        "agrees": "Agrees with the percepts?",
        "safe": "- safe (no water in any agreeing assignment): {cells}",
        "water": "- surely water: {cells}",
        "unknown": "- unknown: {cells}",
        "none": "none",
        "rules": "Rules:",
        "facts": "Facts at the start: {facts}.",
        "fc_header": "| Step | Fact from the agenda | Counts that change | Rules fired "
        "| Agenda after the step |",
        "rule": "rule {k}: {count}",
        "skipped": "already known, skipped",
        "fc_end": "Known facts, in order: {facts}. Counts at the end: {counts}.",
        "goal": "Goal: {goal}. The user's answers: {answers}.",
        "bc_header": '| Question | Observation | Chain of goals ("why?") | Answer |',
        "proved": 'Goal {goal} is proved by rule {k}. The proof ("how?"):',
        "observed": "Goal {goal} is an observation the user confirmed.",
        "failed": "Goal {goal} cannot be proved.",
    },
}


def reveals_answers(kind: str, params: dict[str, str]) -> bool:
    """Whether a block would show the answer of a Part A exercise."""
    return (
        kind in KINDS
        and params.get("example") in LOGIC_EXERCISES
        and params.get("show") != "inputs"
    )


def _setup(kind: str, params: dict[str, str]):
    name = params.get("example")
    if name not in LOGIC_EXAMPLES:
        raise LogicBlockError(f"unknown example {name!r}")
    example = LOGIC_EXAMPLES[name]()
    if not isinstance(example, KINDS[kind]):
        raise LogicBlockError(f"{name} is not an example for {kind}")
    lang = params.get("lang")
    if lang not in _TEXT:
        raise LogicBlockError(f"lang must be pl or en, got {lang!r}")
    show_param = params.get("show", "all")
    if show_param not in {"inputs", "all"}:
        raise LogicBlockError(f"show must be inputs or all, got {show_param!r}")
    return example, _TEXT[lang], show_param == "inputs"


def _row(cells, bold: bool = False) -> str:
    cells = [f"**{c}**" if bold and c != "" else str(c) for c in cells]
    return "|" + "|".join(f" {c} " if c != "" else " " for c in cells) + "|"


def _separator(n: int) -> str:
    return "|" + "---|" * n


def _bit(value: bool) -> str:
    return "1" if value else "0"


def _cell(cell) -> str:
    return f"({cell[0]}, {cell[1]})"


def _listing(items: list[str], text: dict) -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + f" {text['and']} " + items[-1]


def render_truth_table(params: dict[str, str]) -> str:
    ex, text, inputs = _setup("truth-table", params)
    intro = text["kb"].format(
        sentences="; ".join(show(s) for s in ex.sentences),
        queries="; ".join(show(q) for q in ex.queries),
    )
    if inputs:
        return intro
    header = [*ex.symbols, *(show(s) for s in ex.sentences), "KB"]
    lines = [_row(header), _separator(len(header))]
    models = []
    for values in itertools.product([False, True], repeat=len(ex.symbols)):
        model = dict(zip(ex.symbols, values))
        kb = evaluate(ex.kb, model)
        if kb:
            models.append(model)
        cells = [_bit(v) for v in values] + [_bit(evaluate(s, model)) for s in ex.sentences]
        lines.append(_row([*cells, _bit(kb)], bold=kb))
    name = lambda m: "".join(_bit(m[s]) for s in ex.symbols)  # noqa: E731
    parts = [intro, "\n".join(lines)]
    if not models:
        parts.append(text["no_models"])
        return "\n\n".join(parts)
    parts.append(
        text["models"].format(order=" ".join(ex.symbols), models=", ".join(map(name, models)))
    )
    header = [text["model_header"], *(show(q) for q in ex.queries)]
    table = [_row(header), _separator(len(header))]
    for model in models:
        table.append(_row([name(model), *(_bit(evaluate(q, model)) for q in ex.queries)]))
    verdicts = [text["yes"] if tt_entails(ex.kb, q) else text["no"] for q in ex.queries]
    table.append(_row([text["entailed"], *verdicts]))
    parts.append("\n".join(table))
    return "\n\n".join(parts)


def render_hall_models(params: dict[str, str]) -> str:
    ex, text, inputs = _setup("hall-models", params)
    hall, visited = ex.situation()
    intro = text["hall"].format(
        rows=hall.rows, cols=hall.cols, visited=_listing([_cell(v) for v in visited], text)
    )
    result = frontier_models(hall, visited)
    grid = [_row(["", *range(1, hall.cols + 1)]), _separator(hall.cols + 1)]
    for r in range(1, hall.rows + 1):
        cells = []
        for c in range(1, hall.cols + 1):
            if (r, c) in visited:
                cells.append(text["damp"] if hall.is_damp((r, c)) else text["dry"])
            elif (r, c) in result.frontier:
                cells.append("?")
            else:
                cells.append("")
        grid.append(_row([r, *cells]))
    parts = [intro, "\n".join(grid)]
    if inputs:
        return "\n\n".join(parts)
    parts.append(
        text["frontier"].format(
            cells=_listing([_cell(c) for c in result.frontier], text),
            count=plural(params["lang"], len(result.assignments), *text["assignment"]),
        )
    )
    header = [water(c).name for c in result.frontier] + [text["agrees"]]
    table = [_row(header), _separator(len(header))]
    for wet, good in zip(result.assignments, result.consistent):
        cells = [_bit(wet[c]) for c in result.frontier]
        table.append(_row([*cells, text["yes"] if good else text["no"]], bold=good))
    parts.append("\n".join(table))
    listed = lambda cells: ", ".join(map(_cell, cells)) or text["none"]  # noqa: E731
    parts.append(
        "\n".join(
            [
                text["safe"].format(cells=listed(result.safe)),
                text["water"].format(cells=listed(result.water)),
                text["unknown"].format(cells=listed(result.unknown)),
            ]
        )
    )
    return "\n\n".join(parts)


def _rule_lines(rules) -> str:
    return "\n".join(
        f"{k}. {' ∧ '.join(rule.premises)} ⇒ {rule.conclusion}" for k, rule in enumerate(rules, 1)
    )


def render_fc_trace(params: dict[str, str]) -> str:
    ex, text, inputs = _setup("fc-trace", params)
    parts = [text["rules"], _rule_lines(ex.rules), text["facts"].format(facts=", ".join(ex.facts))]
    if inputs:
        return "\n\n".join(parts)
    steps = forward_chain_steps(ex.rules, ex.facts)
    lines = [text["fc_header"], _separator(5)]
    for k, step in enumerate(steps, 1):
        agenda = ", ".join(step.agenda) or "—"
        if step.skipped:
            lines.append(_row([k, step.fact, text["skipped"], "—", agenda]))
            continue
        changed = ", ".join(text["rule"].format(k=r, count=c) for r, c in step.changed) or "—"
        fired = ", ".join(map(str, step.fired)) or "—"
        lines.append(_row([k, step.fact, changed, fired, agenda]))
    parts.append("\n".join(lines))
    known = [s.fact for s in steps if not s.skipped]
    parts.append(
        text["fc_end"].format(
            facts=", ".join(known), counts=", ".join(map(str, steps[-1].counts if steps else []))
        )
    )
    return "\n\n".join(parts)


def render_bc_trace(params: dict[str, str]) -> str:
    ex, text, inputs = _setup("bc-trace", params)
    answers = ", ".join(
        f"{name} {text['yes'] if value else text['no']}" for name, value in ex.answers.items()
    )
    parts = [
        text["rules"],
        _rule_lines(ex.rules),
        text["goal"].format(goal=ex.goal, answers=answers),
    ]
    if inputs:
        return "\n\n".join(parts)
    asked = []

    def ask(observation, chain):
        asked.append((observation, list(chain)))
        return ex.answers[observation]

    proof = backward_chain(ex.rules, ex.goal, ask)
    lines = [text["bc_header"], _separator(4)]
    for k, (observation, chain) in enumerate(asked, 1):
        answer = text["yes"] if ex.answers[observation] else text["no"]
        lines.append(_row([k, observation, " → ".join(chain) or "—", answer]))
    parts.append("\n".join(lines))
    if proof is None:
        parts.append(text["failed"].format(goal=ex.goal))
    elif proof.rule is None:
        parts.append(text["observed"].format(goal=ex.goal))
    else:
        parts.append(text["proved"].format(goal=ex.goal, k=ex.rules.index(proof.rule) + 1))
        parts.append("```text\n" + "\n".join(explain(proof)) + "\n```")
    return "\n\n".join(parts)


RENDERERS = {
    "truth-table": render_truth_table,
    "hall-models": render_hall_models,
    "fc-trace": render_fc_trace,
    "bc-trace": render_bc_trace,
}
