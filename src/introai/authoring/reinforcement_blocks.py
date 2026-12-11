"""Generated blocks of module 8 (reinforcement learning).

- ``estimate-trace example=NAME lang=pl|en [show=inputs]``: the outcomes of one station,
  then the mean and the constant-step estimate after each (``show=inputs``: the outcomes
  and α only);
- ``epsilon-table example=NAME lang=pl|en [show=inputs]``: the estimates and ε, then the
  greedy station and the chance of each station (``show=inputs``: the estimates);
- ``ucb-table example=NAME lang=pl|en [show=inputs]``: counts, estimates, *t* and ln *t*,
  then bonuses and UCB1 values for two constants *c* and the choices (``show=inputs``: up
  to the counts and estimates);
- ``regret-table example=NAME lang=pl|en [show=inputs]``: the probabilities and choices,
  then the regret per charge and its sum (``show=inputs``: the probabilities and choices);
- ``bandit-trace example=NAME lang=pl|en``: a greedy robot, charge by charge (worked
  examples only);
- ``return-table example=NAME lang=pl|en [show=inputs]``: the rewards, the discounted
  terms and the returns (``show=inputs``: the rewards and γ);
- ``q-update example=NAME lang=pl|en [show=inputs]``: one Q-learning update per
  transition (``show=inputs``: the table values and the transitions);
- ``policy-grid example=NAME lang=pl|en [show=inputs]``: the map, the Q-table and the
  greedy policy as arrows (``show=inputs``: the map and the Q-table).

The numbers come from ``introai.reinforcement.examples``. For the Part A exercises
(``REINFORCEMENT_EXERCISES``) lesson pages may show only the inputs.
"""

from __future__ import annotations

import math

from introai.authoring.probability_blocks import _eq, _num, _plain, _table
from introai.reinforcement.examples import (
    REINFORCEMENT_EXAMPLES,
    REINFORCEMENT_EXERCISES,
    EpsilonExample,
    EstimateExample,
    GreedyTraceExample,
    PolicyExample,
    QUpdateExample,
    RegretExample,
    ReturnExample,
    UcbExample,
)
from introai.reinforcement.hall import ACTIONS
from introai.reinforcement.plot import ARROWS

KINDS = {
    "estimate-trace": EstimateExample,
    "epsilon-table": EpsilonExample,
    "ucb-table": UcbExample,
    "regret-table": RegretExample,
    "bandit-trace": GreedyTraceExample,
    "return-table": ReturnExample,
    "q-update": QUpdateExample,
    "policy-grid": PolicyExample,
}
_WORKED_ONLY = {"bandit-trace"}


class ReinforcementBlockError(ValueError):
    """A module 8 block that cannot be rendered."""


_TEXT = {
    "pl": {
        "sep": "; ",
        "and": " i ",
        "station": "Stacja",
        "outcomes": "Wyniki kolejnych przyjazdów do jednej stacji (1 = wolna, 0 = zajęta): "
        "{rewards}. Stały krok α = {alpha}.",
        "est_rules": "Średnia: *Q* ← *Q* + (*r* − *Q*) / *n*. Stały krok: *Q* ← *Q* + α · "
        "(*r* − *Q*). Oba oszacowania zaczynają od *Q* = 0.",
        "est_header": ["Przyjazd *n*", "Nagroda *r*", "Średnia", "Stały krok"],
        "eps_intro": "Oszacowania stacji (każda była już odwiedzona), ε = {epsilon}:",
        "estimate": "Oszacowanie",
        "eps_tie": "Stacje {stations} mają równe najwyższe oszacowanie; wybór zachłanny to "
        "niższy numer. ",
        "eps_rule": "Zachłanny wybór to stacja {greedy}. Z prawdopodobieństwem 1 − ε = "
        "{exploit} robot jedzie do niej, a z prawdopodobieństwem ε = {epsilon} losuje jedną "
        "z {k} stacji, każdą z szansą ε / {k} {share}, także stację {greedy}.",
        "chance": "Prawdopodobieństwo wyboru",
        "ucb_intro": "Po *t* = {t} ładowaniach, ln *t* {log_t}:",
        "ucb_header": ["Stacja", "Przyjazdy *n*", "Oszacowanie *Q*"],
        "bonus": "Premia",
        "ucb_rule": "Premia to *c* · √(ln *t* / *n*), a UCB1 to *Q* + premia. Przy *c* = {c1} "
        "robot wybiera stację {s1}, a przy *c* = {c2} stację {s2}.",
        "free": "Prawdopodobieństwo, że jest wolna",
        "choices": "Kolejne wybory robota: {choices}.",
        "best": "Najlepsza jest stacja {best} ({p}). Żal jednego ładowania to {p} minus "
        "prawdopodobieństwo wybranej stacji.",
        "regret_header": ["Ładowanie", "Stacja", "Żal", "Łączny żal"],
        "regret_sum": "Po {n} ładowaniach łączny żal wynosi {total}: tyle wolnych przyjazdów "
        "robot stracił średnio przez to, że nie zawsze wybierał najlepszą stację.",
        "greedy_intro": "Robot najpierw odwiedza każdą stację raz, a potem zawsze jedzie do "
        "stacji o najwyższym oszacowaniu, czyli najwyższej średniej nagród (remis: niższy "
        "numer). W nawiasach są oszacowania stacji {stations}; kreska oznacza stację jeszcze "
        "nieodwiedzoną.",
        "greedy_header": [
            "Ładowanie",
            "Oszacowania przed",
            "Wybór",
            "Dlaczego",
            "Nagroda",
            "Oszacowanie wybranej po",
        ],  # fmt: skip
        "unvisited": "nieodwiedzona",
        "highest": "najwyższe oszacowanie",
        "tie": "najwyższe oszacowanie, remis → niższy numer",
        "truth": "Prawdziwe prawdopodobieństwa, że stacje {stations} są wolne: {values}. "
        "Najlepsza jest stacja {best}",
        "stuck": ", ale po jednym pechowym przyjeździe ma oszacowanie 0 i zachłanny robot już "
        "do niej nie wraca.",
        "rewards": "Nagrody w kolejnych krokach epizodu: {rewards}. Współczynniki "
        "dyskontowania: {gammas}.",
        "return_header": ["Krok *t*", "Nagroda *r*ₜ", "γᵗ, γ = {gamma}", "γᵗ · *r*ₜ"],
        "return_sum": "Zwrot to suma tych składników: {parts}.",
        "return_part": "przy γ = {gamma} *G* = {terms} {value}",
        "return_join": ", a ",
        "q_intro": "Robot w stanie *s* wybrał akcję {action}; w tabeli *Q*(*s*, {action}) = "
        "{value}. Wartości następnego stanu *s*′: {next}. Krok uczenia α = {alpha}. "
        "Współczynnik dyskontowania γ = {gamma}.",
        "q_rule": "Cel to *r* + γ · max *Q*(*s*′, ·), a gdy epizod się kończy, samo *r*. Nowa "
        "wartość to *Q*(*s*, *a*) + α · (cel − *Q*(*s*, *a*)).",
        "q_header": [
            "Przejście",
            "Nagroda *r*",
            "Koniec epizodu?",
            "max *Q*(*s*′, ·)",
            "Cel",
            "Różnica",
            "Nowa wartość *Q*(*s*, {action})",
        ],  # fmt: skip
        "yes": "tak",
        "no": "nie",
        "ignored": "nie liczy się",
        "map": "Mapa ({legend}):",
        "legend_start": "`R` to start",
        "legend_dock": "`D` dok",
        "legend_puddle": "`W` kałuża",
        "q_values": "Wartości *Q* po nauce:",
        "cell": "Pole",
        "greedy": "Akcja zachłanna",
        "policy_tie": "W polu {cell} remis {actions}: wybieramy {first}, bo jest wcześniej w "
        "kolejności N, E, S, W.",
        "arrows": "Polityka zachłanna na mapie:",
    },
    "en": {
        "sep": ", ",
        "and": " and ",
        "station": "Station",
        "outcomes": "Outcomes of successive arrivals at one station (1 = free, 0 = occupied): "
        "{rewards}. Constant step α = {alpha}.",
        "est_rules": "Mean: *Q* ← *Q* + (*r* − *Q*) / *n*. Constant step: *Q* ← *Q* + α · "
        "(*r* − *Q*). Both estimates start from *Q* = 0.",
        "est_header": ["Arrival *n*", "Reward *r*", "Mean", "Constant step"],
        "eps_intro": "Estimates of the stations (each has been visited), ε = {epsilon}:",
        "estimate": "Estimate",
        "eps_tie": "Stations {stations} share the highest estimate; the greedy choice is the "
        "lower number. ",
        "eps_rule": "The greedy choice is station {greedy}. With probability 1 − ε = {exploit} "
        "the robot drives there, and with probability ε = {epsilon} it draws one of the {k} "
        "stations, each with chance ε / {k} {share}, station {greedy} included.",
        "chance": "Chance of being chosen",
        "ucb_intro": "After *t* = {t} charges, ln *t* {log_t}:",
        "ucb_header": ["Station", "Arrivals *n*", "Estimate *Q*"],
        "bonus": "Bonus",
        "ucb_rule": "The bonus is *c* · √(ln *t* / *n*), and UCB1 is *Q* + bonus. With *c* = "
        "{c1} the robot chooses station {s1}, and with *c* = {c2} station {s2}.",
        "free": "Chance it is free",
        "choices": "The robot's choices, in order: {choices}.",
        "best": "The best is station {best} ({p}). The regret of one charge is {p} minus the "
        "chance of the station chosen.",
        "regret_header": ["Charge", "Station", "Regret", "Cumulative regret"],
        "regret_sum": "After {n} charges the cumulative regret is {total}: that many free "
        "arrivals the robot lost on average by not always choosing the best station.",
        "greedy_intro": "The robot first visits each station once, then always drives to the "
        "station with the highest estimate, the highest mean of its rewards (ties: the lower "
        "number). The brackets hold the estimates of stations {stations}; a dash marks a "
        "station not visited yet.",
        "greedy_header": [
            "Charge",
            "Estimates before",
            "Choice",
            "Why",
            "Reward",
            "Estimate of the chosen after",
        ],  # fmt: skip
        "unvisited": "not visited",
        "highest": "highest estimate",
        "tie": "highest estimate, tie → lower number",
        "truth": "The true chances that stations {stations} are free: {values}. The best is "
        "station {best}",
        "stuck": ", but after one unlucky arrival its estimate is 0, and the greedy robot "
        "never comes back to it.",
        "rewards": "Rewards in successive steps of an episode: {rewards}. Discount factors: "
        "{gammas}.",
        "return_header": ["Step *t*", "Reward *r*ₜ", "γᵗ, γ = {gamma}", "γᵗ · *r*ₜ"],
        "return_sum": "The return is the sum of these terms: {parts}.",
        "return_part": "with γ = {gamma}, *G* = {terms} {value}",
        "return_join": "; ",
        "q_intro": "The robot in state *s* chose action {action}; the table has "
        "*Q*(*s*, {action}) = {value}. The values of the next state *s*′: {next}. Learning "
        "rate α = {alpha}. Discount factor γ = {gamma}.",
        "q_rule": "The target is *r* + γ · max *Q*(*s*′, ·), or just *r* when the episode is "
        "over. The new value is *Q*(*s*, *a*) + α · (target − *Q*(*s*, *a*)).",
        "q_header": [
            "Transition",
            "Reward *r*",
            "Episode over?",
            "max *Q*(*s*′, ·)",
            "Target",
            "Difference",
            "New *Q*(*s*, {action})",
        ],  # fmt: skip
        "yes": "yes",
        "no": "no",
        "ignored": "does not count",
        "map": "Map ({legend}):",
        "legend_start": "`R` is the start",
        "legend_dock": "`D` the dock",
        "legend_puddle": "`W` a puddle",
        "q_values": "*Q*-values after learning:",
        "cell": "Cell",
        "greedy": "Greedy action",
        "policy_tie": "In cell {cell} {actions} tie: we take {first}, because it comes first "
        "in the order N, E, S, W.",
        "arrows": "The greedy policy on the map:",
    },
}


def reveals_answers(kind: str, params: dict[str, str]) -> bool:
    """Whether a block would show the answer of a Part A exercise."""
    return (
        kind in KINDS
        and params.get("example") in REINFORCEMENT_EXERCISES
        and params.get("show") != "inputs"
    )


def _setup(kind: str, params: dict[str, str]):
    name = params.get("example")
    if name not in REINFORCEMENT_EXAMPLES:
        raise ReinforcementBlockError(f"unknown example {name!r}")
    example = REINFORCEMENT_EXAMPLES[name]()
    if not isinstance(example, KINDS[kind]):
        raise ReinforcementBlockError(f"{name} is not an example for {kind}")
    lang = params.get("lang")
    if lang not in _TEXT:
        raise ReinforcementBlockError(f"lang must be pl or en, got {lang!r}")
    show = params.get("show", "all")
    if show not in {"inputs", "all"}:
        raise ReinforcementBlockError(f"show must be inputs or all, got {show!r}")
    if show == "inputs" and kind in _WORKED_ONLY:
        raise ReinforcementBlockError(f"{kind} has no inputs-only form")
    return example, lang, show == "inputs"


def _p(value: float, lang: str, digits: int = 4) -> str:
    return _plain(value, lang, digits)


def _list(items, lang: str) -> str:
    items = [str(i) for i in items]
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + _TEXT[lang]["and"] + items[-1]


def _paren(value: float, lang: str) -> str:
    text = _p(value, lang)
    return f"({text})" if value < 0 else text


def _c(c: float, lang: str) -> str:
    return "√2" if abs(c - math.sqrt(2)) < 1e-12 else _p(c, lang)


def _stations_row(label: str, values: list[str]) -> list[list[str]]:
    return [[label, *values]]


# --- lesson 8.1 -------------------------------------------------------------------------


def render_estimate_trace(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("estimate-trace", params)
    text = _TEXT[lang]
    intro = text["outcomes"].format(
        rewards=", ".join(str(r) for r in ex.rewards), alpha=_p(ex.alpha, lang)
    )
    if inputs:
        return intro
    rows = [
        [str(n), str(r), _num(mean, lang), _num(step, lang)]
        for n, (r, mean, step) in enumerate(
            zip(ex.rewards, ex.means(), ex.constant_step(), strict=True), 1
        )
    ]
    return "\n\n".join([intro, text["est_rules"], _table(text["est_header"], rows)])


def render_epsilon_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("epsilon-table", params)
    text = _TEXT[lang]
    k = len(ex.estimates)
    header = [text["station"], *(str(i) for i in range(k))]
    parts = [
        text["eps_intro"].format(epsilon=_p(ex.epsilon, lang)),
        _table(header, _stations_row(text["estimate"], [_p(e, lang) for e in ex.estimates])),
    ]
    if inputs:
        return "\n\n".join(parts)
    greedy = ex.greedy()
    tied = [i for i, e in enumerate(ex.estimates) if e == ex.estimates[greedy]]
    tie = text["eps_tie"].format(stations=_list(tied, lang)) if len(tied) > 1 else ""
    share = ex.epsilon / k
    parts.append(
        tie
        + text["eps_rule"].format(
            greedy=greedy,
            exploit=_p(1 - ex.epsilon, lang),
            epsilon=_p(ex.epsilon, lang),
            k=k,
            share=_eq(share, lang, 4),
        )
    )
    cells = []
    for i, p in enumerate(ex.probabilities()):
        if i == greedy:
            cells.append(f"{_p(1 - ex.epsilon, lang)} + ε / {k} {_eq(p, lang, 4)}")
        else:
            cells.append(_num(p, lang))
    parts.append(_table(header, _stations_row(text["chance"], cells)))
    return "\n\n".join(parts)


def render_ucb_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("ucb-table", params)
    text = _TEXT[lang]
    if len(ex.cs) != 2:
        raise ReinforcementBlockError("ucb-table compares exactly two constants c")
    rows = [
        [str(i), str(n), _num(e, lang)]
        for i, (n, e) in enumerate(zip(ex.counts, ex.estimates, strict=True))
    ]
    parts = [
        text["ucb_intro"].format(t=ex.t, log_t=_eq(ex.log_t, lang, 4)),
        _table(text["ucb_header"], rows),
    ]
    if inputs:
        return "\n\n".join(parts)
    header = [text["station"]]
    for c in ex.cs:
        header += [f"{text['bonus']}, *c* = {_c(c, lang)}", f"UCB1, *c* = {_c(c, lang)}"]
    rows = []
    for i in range(len(ex.counts)):
        row = [str(i)]
        for c in ex.cs:
            row += [_num(ex.bonuses(c)[i], lang), _num(ex.scores(c)[i], lang)]
        rows.append(row)
    c1, c2 = ex.cs
    parts += [
        _table(header, rows),
        text["ucb_rule"].format(
            c1=_c(c1, lang), s1=ex.choice(c1), c2=_c(c2, lang), s2=ex.choice(c2)
        ),  # fmt: skip
    ]
    return "\n\n".join(parts)


def render_regret_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("regret-table", params)
    text = _TEXT[lang]
    k = len(ex.probabilities)
    header = [text["station"], *(str(i) for i in range(k))]
    parts = [
        _table(header, _stations_row(text["free"], [_p(p, lang) for p in ex.probabilities])),
        text["choices"].format(choices=", ".join(str(c) for c in ex.choices)),
    ]
    if inputs:
        return "\n\n".join(parts)
    best_p = max(ex.probabilities)
    best = ex.probabilities.index(best_p)
    rows = []
    for n, (c, r, total) in enumerate(
        zip(ex.choices, ex.regrets(), ex.cumulative(), strict=True), 1
    ):
        regret = (
            "0"
            if c == best
            else (f"{_p(best_p, lang)} − {_p(ex.probabilities[c], lang)} = {_p(r, lang)}")
        )
        rows.append([str(n), str(c), regret, _p(total, lang)])
    parts += [
        text["best"].format(best=best, p=_p(best_p, lang)),
        _table(text["regret_header"], rows),
        text["regret_sum"].format(n=len(ex.choices), total=_p(ex.cumulative()[-1], lang)),
    ]
    return "\n\n".join(parts)


def render_bandit_trace(params: dict[str, str]) -> str:
    ex, lang, _ = _setup("bandit-trace", params)
    text = _TEXT[lang]
    k = len(ex.outcomes)
    stations = _list(range(k), lang)

    def estimates(values, counts) -> str:
        return (
            "("
            + text["sep"].join(
                _p(v, lang, 3) if n else "–" for v, n in zip(values, counts, strict=True)
            )
            + ")"
        )

    rows = []
    for row in ex.rows():
        if row.unvisited:
            why = text["unvisited"]
        else:
            top = max(row.estimates_before)
            why = text["tie"] if row.estimates_before.count(top) > 1 else text["highest"]
        rows.append([
            str(row.charge),
            estimates(row.estimates_before, row.counts_before),
            str(row.choice),
            why,
            str(row.reward),
            _num(row.estimates_after[row.choice], lang, 3),
        ])  # fmt: skip
    last = ex.rows()[-1]
    counts = [n + (i == last.choice) for i, n in enumerate(last.counts_before)]
    best = ex.probabilities.index(max(ex.probabilities))
    truth = text["truth"].format(
        stations=stations,
        values="(" + text["sep"].join(_p(p, lang) for p in ex.probabilities) + ")",
        best=best,
    )
    truth += text["stuck"] if counts[best] == 1 and last.estimates_after[best] == 0 else "."
    return "\n\n".join([
        text["greedy_intro"].format(stations=stations),
        _table(text["greedy_header"], rows),
        truth,
    ])  # fmt: skip


# --- lesson 8.2 -------------------------------------------------------------------------


def _sum_terms(values, lang: str) -> str:
    out = _p(values[0], lang)
    for v in values[1:]:
        out += f" − {_p(-v, lang)}" if v < 0 else f" + {_p(v, lang)}"
    return out


def render_return_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("return-table", params)
    text = _TEXT[lang]
    intro = text["rewards"].format(
        rewards=", ".join(_p(r, lang) for r in ex.rewards),
        gammas=_list([f"γ = {_p(g, lang)}" for g in ex.gammas], lang),
    )
    if inputs:
        return intro
    others = [g for g in ex.gammas if g != 1]
    if len(others) != 1:
        raise ReinforcementBlockError("return-table shows one discount factor other than 1")
    (gamma,) = others
    header = [h.format(gamma=_p(gamma, lang)) for h in text["return_header"]]
    rows = [
        [str(t), _p(r, lang), _p(gamma**t, lang), _p(d, lang)]
        for t, (r, d) in enumerate(zip(ex.rewards, ex.discounted(gamma), strict=True))
    ]
    parts = [
        text["return_part"].format(
            gamma=_p(g, lang),
            terms=_sum_terms(ex.discounted(g), lang),
            value=_eq(ex.total(g), lang, 4),
        )
        for g in ex.gammas
    ]
    summary = text["return_sum"].format(parts=text["return_join"].join(parts))
    return "\n\n".join([intro, _table(header, rows), summary])


def render_q_update(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("q-update", params)
    text = _TEXT[lang]
    joiner = text["sep"]
    values = joiner.join(f"{a}: {_p(v, lang)}" for a, v in zip(ACTIONS, ex.next_values))
    intro = text["q_intro"].format(
        action=ex.action,
        value=_p(ex.value, lang),
        next=values,
        alpha=_p(ex.alpha, lang),
        gamma=_p(ex.gamma, lang),
    )
    header = [h.format(action=ex.action) for h in text["q_header"]]
    if inputs:
        rows = [
            [str(i), _p(r, lang), text["yes"] if done else text["no"]]
            for i, (r, done) in enumerate(ex.transitions, 1)
        ]
        return "\n\n".join([intro, _table(header[:3], rows)])
    best = max(ex.next_values)
    rows = []
    for i, (reward, done) in enumerate(ex.transitions):
        target = ex.target(i)
        diff = target - ex.value
        if done:
            target_text, best_text = _p(target, lang), text["ignored"]
        else:
            target_text = (
                f"{_p(reward, lang)} + {_p(ex.gamma, lang)} · {_paren(best, lang)} = "
                f"{_p(target, lang)}"
            )
            best_text = _p(best, lang)
        rows.append([
            str(i + 1),
            _p(reward, lang),
            text["yes"] if done else text["no"],
            best_text,
            target_text,
            f"{_p(target, lang)} − {_paren(ex.value, lang)} = {_p(diff, lang)}",
            f"{_p(ex.value, lang)} + {_p(ex.alpha, lang)} · {_paren(diff, lang)} = "
            f"{_p(ex.new_value(i), lang)}",
        ])  # fmt: skip
    return "\n\n".join([intro, text["q_rule"], _table(header, rows)])


def _cell(cell) -> str:
    return f"({cell[0]}, {cell[1]})"


def render_policy_grid(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("policy-grid", params)
    text = _TEXT[lang]
    hall_map = ex.hall_map()
    legend = [text["legend_start"], text["legend_dock"]]
    if hall_map.puddles:
        legend.append(text["legend_puddle"])
    lines = ex.map_text.strip("\n").splitlines()
    parts = [
        text["map"].format(legend=", ".join(legend)),
        "```text\n" + "\n".join(lines) + "\n```",
        text["q_values"],
    ]
    header = [text["cell"], *ACTIONS]
    greedy = ex.greedy()
    rows = []
    for cell, values in ex.q:
        row = [_cell(cell), *(_p(v, lang) for v in values)]
        rows.append(row if inputs else [*row, greedy[cell]])
    if inputs:
        parts.append(_table(header, rows))
        return "\n\n".join(parts)
    parts.append(_table([*header, text["greedy"]], rows))
    for cell, values in ex.q:
        tied = [a for a, v in zip(ACTIONS, values) if v == max(values)]
        if len(tied) > 1:
            parts.append(text["policy_tie"].format(cell=_cell(cell), actions=_list(tied, lang),
                                                   first=tied[0]))  # fmt: skip
    grid = [list(line) for line in lines]
    for (row, col), action in greedy.items():
        grid[row][col] = ARROWS[action]
    parts += [text["arrows"], "```text\n" + "\n".join("".join(g) for g in grid) + "\n```"]
    return "\n\n".join(parts)


RENDERERS = {
    "estimate-trace": render_estimate_trace,
    "epsilon-table": render_epsilon_table,
    "ucb-table": render_ucb_table,
    "regret-table": render_regret_table,
    "bandit-trace": render_bandit_trace,
    "return-table": render_return_table,
    "q-update": render_q_update,
    "policy-grid": render_policy_grid,
}
