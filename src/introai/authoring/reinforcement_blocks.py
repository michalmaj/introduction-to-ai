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
  greedy policy as arrows (``show=inputs``: the map and the Q-table);
- ``bellman-update example=NAME lang=pl|en [show=inputs]``: one Bellman backup of a cell,
  action by action (``show=inputs``: the slip, the rewards and the neighbours' values);
- ``sweep-table example=NAME lang=pl|en [show=inputs]``: value iteration on a small map,
  sweep by sweep (``show=inputs``: the map and the setting);
- ``loop-return example=NAME lang=pl|en [show=inputs]``: a step closer and a step back,
  with a naive bonus and with potential shaping (``show=inputs``: the setting);
- ``reward-designs example=NAME lang=pl|en [show=inputs]``: reward designs on a corridor,
  their returns and what the robot does (``show=inputs``: the map and the designs).

The numbers come from ``introai.reinforcement.examples``. For the Part A exercises
(``REINFORCEMENT_EXERCISES``) lesson pages may show only the inputs.
"""

from __future__ import annotations

import math

from introai.authoring.probability_blocks import _eq, _num, _plain, _table
from introai.reinforcement.examples import (
    REINFORCEMENT_EXAMPLES,
    REINFORCEMENT_EXERCISES,
    BellmanExample,
    DesignsExample,
    EpsilonExample,
    EstimateExample,
    GreedyTraceExample,
    LoopExample,
    PolicyExample,
    QUpdateExample,
    RegretExample,
    ReturnExample,
    SweepsExample,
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
    "bellman-update": BellmanExample,
    "sweep-table": SweepsExample,
    "loop-return": LoopExample,
    "reward-designs": DesignsExample,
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
        "bellman_intro": "Pole {cell} w hali z poślizgiem *p* = {slip}: robot jedzie "
        "w wybranym kierunku z prawdopodobieństwem {straight}, a z prawdopodobieństwem {slip} "
        "zsuwa się w każdą z dwóch stron. Każdy ruch, także odbicie od ściany, to nagroda "
        "{move}. Wjazd w kałużę to nagroda {splash} i koniec epizodu. γ = {gamma}.",
        "bellman_values": "Obecne wartości: {values}.",
        "wall_value": "ściana (robot zostaje w polu, którego obecna wartość to {value})",
        "puddle": "kałuża",
        "bellman_rule": "*Q*(*s*, *a*) to suma po wynikach akcji: prawdopodobieństwo · "
        "(nagroda + γ · wartość następnego pola). Gdy wynik kończy epizod, zostaje samo "
        "prawdopodobieństwo · nagroda.",
        "bellman_header": [
            "Akcja",
            "Wyniki: kierunek, prawdopodobieństwo · (nagroda + γ · wartość)",
            "*Q*(*s*, *a*)",
        ],  # fmt: skip
        "bellman_best": "Największe *Q* ma akcja {action}, więc nowa wartość pola to "
        "*V*(*s*) = max *Q*(*s*, ·) = {value}.",
        "bellman_tie": "Akcje {actions} mają równe największe *Q*; wybieramy {first}, bo jest "
        "wcześniej w kolejności N, E, S, W. ",
        "legend_slow": "`~` strefa wolnej jazdy",
        "sweeps_intro": "Bez poślizgu, γ = {gamma}. Nagroda za ruch to minus jego koszt: "
        "{costs}. Wszystkie wartości zaczynają od 0, a dok zawsze ma wartość 0. Jeden przebieg "
        "liczy nową wartość każdego pola z wartości z poprzedniego przebiegu.",
        "costs_slow": "wjazd w strefę wolnej jazdy kosztuje 3, każdy inny ruch i odbicie od "
        "ściany 1",
        "costs_plain": "każdy ruch i odbicie od ściany kosztuje 1",
        "sweep": "Przebieg",
        "change": "Największa zmiana",
        "sweeps_end": "Przebieg {n} nie zmienia już żadnej wartości, więc iteracja kończy się "
        "po {n} przebiegach.",
        "loop_intro": "Robot stoi {distance} od doku (w odległości Manhattan). Każdy ruch to "
        "nagroda {move}. Naiwna premia dodaje {bonus} za ruch, który zbliża robota do doku. "
        "Potencjał to Φ(*s*) = −(odległość *s* od doku), a kształtowanie dodaje "
        "*F* = γ · Φ(*s*′) − Φ(*s*), γ = {gamma}. Robot robi krok w stronę doku, a potem krok "
        "z powrotem.",
        "loop_header": ["Ruch", "Nagroda", "Naiwna premia", "*F* z potencjałem"],
        "closer": "krok bliżej, odległość {a} → {b}",
        "back": "krok z powrotem, odległość {a} → {b}",
        "loop_sum": "Zwrot pętli to nagroda za pierwszy krok plus γ razy nagroda za drugi. "
        "Z naiwną premią: {naive}. Z kształtowaniem przez potencjał: {potential}.",
        "designs_intro": "Kałuża jest {puddle} od `R`, a dok {dock}. Bez poślizgu, γ = 1. "
        "Każdy projekt daje nagrodę za każdy ruch (także odbicie od ściany), a do niej dodaje "
        "karę za wjazd w kałużę i premię za dojazd do doku. Robot jedzie według najlepszej "
        "polityki z iteracji wartości, a remis rozstrzyga kolejność N, E, S, W.",
        "designs_header": ["Projekt", "Ruch", "Kałuża", "Dok"],
        "returns": "Zwroty z pola `R`:",
        "returns_header": [
            "Projekt",
            "Jazda do kałuży",
            "Jazda do doku",
            "Odbijanie się od ściany bez końca",
            "Co robi robot",
        ],  # fmt: skip
        "does_puddle": "wjeżdża w kałużę",
        "does_dock": "dojeżdża do doku",
        "does_loop": "nigdy nie dojeżdża: jazda w kółko daje nagrodę bez końca, więc wartości "
        "rosną bez ograniczenia",
        "does_tie": "nigdy nie dojeżdża: odbicie od ściany jest warte tyle samo co ruch "
        "w stronę doku, bo dok zawsze można zdobyć później, więc robot odkłada dojazd bez końca",
        "does_never": "nigdy nie dojeżdża",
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
        "bellman_intro": "Cell {cell} in a hall with slip *p* = {slip}: the robot moves in "
        "the chosen direction with probability {straight} and slides to each of the two sides "
        "with probability {slip}. Every move, a bump into a wall too, earns {move}. Driving "
        "into a puddle earns {splash} and ends the episode. γ = {gamma}.",
        "bellman_values": "Current values: {values}.",
        "wall_value": "a wall (the robot stays in the cell, whose current value is {value})",
        "puddle": "a puddle",
        "bellman_rule": "*Q*(*s*, *a*) is a sum over the outcomes of the action: probability · "
        "(reward + γ · value of the next cell). When an outcome ends the episode, only "
        "probability · reward remains.",
        "bellman_header": [
            "Action",
            "Outcomes: direction, probability · (reward + γ · value)",
            "*Q*(*s*, *a*)",
        ],  # fmt: skip
        "bellman_best": "Action {action} has the largest *Q*, so the cell's new value is "
        "*V*(*s*) = max *Q*(*s*, ·) = {value}.",
        "bellman_tie": "Actions {actions} share the largest *Q*; we take {first}, because it "
        "comes first in the order N, E, S, W. ",
        "legend_slow": "`~` a slow zone",
        "sweeps_intro": "No slip, γ = {gamma}. The reward of a move is minus its cost: "
        "{costs}. All values start at 0, and the dock always has the value 0. One sweep "
        "computes every cell's new value from the values of the previous sweep.",
        "costs_slow": "entering the slow zone costs 3, any other move or a bump into a wall 1",
        "costs_plain": "every move or bump into a wall costs 1",
        "sweep": "Sweep",
        "change": "Largest change",
        "sweeps_end": "Sweep {n} changes no value any more, so the iteration stops after {n} "
        "sweeps.",
        "loop_intro": "The robot is {distance} from the dock (in Manhattan distance). Every "
        "move earns {move}. The naive bonus adds {bonus} for a move that brings the robot "
        "closer to the dock. The potential is Φ(*s*) = −(the distance from *s* to the dock), "
        "and shaping adds *F* = γ · Φ(*s*′) − Φ(*s*), γ = {gamma}. The robot takes a step "
        "towards the dock, then a step back.",
        "loop_header": ["Move", "Reward", "Naive bonus", "*F* with the potential"],
        "closer": "a step closer, distance {a} → {b}",
        "back": "a step back, distance {a} → {b}",
        "loop_sum": "The return of the loop is the reward of the first step plus γ times the "
        "reward of the second. With the naive bonus: {naive}. With potential shaping: "
        "{potential}.",
        "designs_intro": "The puddle is {puddle} from `R`, and the dock {dock}. No slip, "
        "γ = 1. Each design gives a reward for every move (a bump into a wall too) and adds a "
        "penalty for driving into a puddle and a bonus for reaching the dock. The robot "
        "follows the best policy from value iteration, and a tie is decided by the order "
        "N, E, S, W.",
        "designs_header": ["Design", "Move", "Puddle", "Dock"],
        "returns": "Returns from `R`:",
        "returns_header": [
            "Design",
            "Driving to the puddle",
            "Driving to the dock",
            "Bumping into a wall forever",
            "What the robot does",
        ],  # fmt: skip
        "does_puddle": "drives into the puddle",
        "does_dock": "reaches the dock",
        "does_loop": "never arrives: driving in circles earns a reward without end, so the "
        "values grow without limit",
        "does_tie": "never arrives: a bump into the wall is worth as much as a move towards the "
        "dock, because the dock can always be reached later, so the robot puts off arriving "
        "forever",
        "does_never": "never arrives",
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


# --- lessons 8.3 and 8.4 ------------------------------------------------------------------


def _moves(n: int, lang: str) -> str:
    """ "n moves" with the right Polish plural."""
    if lang == "en":
        return f"{n} move" if n == 1 else f"{n} moves"
    if n == 1:
        return "1 ruch"
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return f"{n} ruchy"
    return f"{n} ruchów"


def _signed(value: float, lang: str) -> str:
    return f"+{_p(value, lang)}" if value > 0 else _p(value, lang)


def _map_block(map_text: str, lang: str, puddles: bool, slow: bool) -> list[str]:
    text = _TEXT[lang]
    legend = [text["legend_start"], text["legend_dock"]]
    if puddles:
        legend.append(text["legend_puddle"])
    if slow:
        legend.append(text["legend_slow"])
    lines = map_text.strip("\n").splitlines()
    return [text["map"].format(legend=", ".join(legend)), "```text\n" + "\n".join(lines) + "\n```"]


def render_bellman_update(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("bellman-update", params)
    text = _TEXT[lang]
    intro = text["bellman_intro"].format(
        cell=_cell(ex.cell),
        slip=_p(ex.slip, lang),
        straight=_p(1 - 2 * ex.slip, lang),
        move=_p(ex.move, lang),
        splash=_p(-ex.splash, lang),
        gamma=_p(ex.gamma, lang),
    )
    shown = []
    for direction, (kind, value) in zip(ACTIONS, ex.neighbours, strict=True):
        if kind == "wall":
            shown.append(f"{direction}: " + text["wall_value"].format(value=_p(ex.own_value, lang)))
        elif kind == "puddle":
            shown.append(f"{direction}: {text['puddle']}")
        else:
            shown.append(f"{direction}: {_p(value, lang)}")
    parts = [intro, text["bellman_values"].format(values=", ".join(shown))]
    if inputs:
        return "\n\n".join(parts)
    gamma = "" if ex.gamma == 1 else f"{_p(ex.gamma, lang)} · "
    rows = []
    for action in ACTIONS:
        outcomes, terms = [], []
        for row in ex.outcomes(action):
            if row.next_value is None:
                outcomes.append(f"{row.direction}: {_p(row.probability, lang)} · "
                                f"{_paren(row.reward, lang)}")  # fmt: skip
            else:
                outcomes.append(
                    f"{row.direction}: {_p(row.probability, lang)} · ({_p(row.reward, lang)} + "
                    f"{gamma}{_paren(row.next_value, lang)})"
                )
            terms.append(row.term)
        rows.append([action, "; ".join(outcomes),
                     f"{_sum_terms(terms, lang)} {_eq(ex.q(action), lang, 4)}"])  # fmt: skip
    qs = [ex.q(a) for a in ACTIONS]
    tied = [a for a, q in zip(ACTIONS, qs) if q >= max(qs) - 1e-9]
    tie = (
        text["bellman_tie"].format(actions=_list(tied, lang), first=tied[0])
        if len(tied) > 1
        else ""
    )
    best = ex.best()
    parts += [
        text["bellman_rule"],
        _table(text["bellman_header"], rows),
        tie + text["bellman_best"].format(action=best, value=_p(ex.q(best), lang)),
    ]
    return "\n\n".join(parts)


def render_sweep_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("sweep-table", params)
    text = _TEXT[lang]
    hall = ex.hall()
    slow = bool(hall.map.slow)
    parts = _map_block(ex.map_text, lang, bool(hall.map.puddles), slow)
    parts.append(text["sweeps_intro"].format(
        gamma=_p(ex.gamma, lang), costs=text["costs_slow" if slow else "costs_plain"]
    ))  # fmt: skip
    if inputs:
        return "\n\n".join(parts)
    rows = ex.rows()
    if rows[-1].change != 0:
        raise ReinforcementBlockError(
            "sweep-table needs an example whose last sweep changes nothing"
        )
    header = [text["sweep"], *(_cell(c) for c in ex.cells()), text["change"]]
    body = [[str(r.sweep), *(_p(v, lang) for v in r.values), _p(r.change, lang)] for r in rows]
    parts += [_table(header, body), text["sweeps_end"].format(n=len(rows))]
    return "\n\n".join(parts)


def render_loop_return(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("loop-return", params)
    text = _TEXT[lang]
    intro = text["loop_intro"].format(
        distance=_moves(ex.distance, lang),
        move=_p(ex.move, lang),
        bonus=_signed(ex.bonus, lang),
        gamma=_p(ex.gamma, lang),
    )
    if inputs:
        return intro
    closer, back = ex.rows()
    d, near = ex.distance, ex.distance - 1
    g = _p(ex.gamma, lang)

    def shaping(to: int, frm: int, value: float) -> str:
        return f"{g} · {_paren(-to, lang)} − {_paren(-frm, lang)} = {_p(value, lang)}"

    rows = [
        [text["closer"].format(a=d, b=near), _p(closer.reward, lang), _signed(closer.bonus, lang),
         shaping(near, d, closer.shaping)],
        [text["back"].format(a=near, b=d), _p(back.reward, lang), _signed(back.bonus, lang),
         shaping(d, near, back.shaping)],
    ]  # fmt: skip
    discount = "" if ex.gamma == 1 else f"{g} · "

    def total(first: float, second: float, value: float) -> str:
        return (
            f"({_p(closer.reward, lang)} + {_paren(first, lang)}) + {discount}"
            f"({_p(back.reward, lang)} + {_paren(second, lang)}) = {_p(value, lang)}"
        )

    summary = text["loop_sum"].format(
        naive=total(closer.bonus, back.bonus, ex.naive_total()),
        potential=total(closer.shaping, back.shaping, ex.potential_total()),
    )
    return "\n\n".join([intro, _table(text["loop_header"], rows), summary])


def _infinite(value: float) -> str:
    if value == math.inf:
        return "+∞"
    if value == -math.inf:
        return "−∞"
    return "0"


def render_reward_designs(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("reward-designs", params)
    text = _TEXT[lang]
    hall = ex.hall()
    parts = _map_block(ex.map_text, lang, True, bool(hall.map.slow))
    puddle_moves, dock_moves = ex.puddle_moves(), ex.dock_moves()
    parts.append(text["designs_intro"].format(puddle=_moves(puddle_moves, lang), dock=dock_moves))
    rows = [
        [d.name, _signed(d.move, lang), _signed(d.puddle, lang), _signed(d.dock, lang)]
        for d in ex.designs
    ]
    parts.append(_table(text["designs_header"], rows))
    if inputs:
        return "\n\n".join(parts)
    rows = []
    for d in ex.designs:
        outcome = ex.outcome(d.name)
        stay = ex.stay_return(d.name)
        if outcome == "never":
            does = {math.inf: "does_loop", 0.0: "does_tie"}.get(stay, "does_never")
        else:
            does = f"does_{outcome}"
        rows.append([
            d.name,
            f"{puddle_moves} · {_paren(d.move, lang)} + {_paren(d.puddle, lang)} = "
            f"{_p(ex.puddle_return(d.name), lang)}",
            f"{dock_moves} · {_paren(d.move, lang)} + {_paren(d.dock, lang)} = "
            f"{_p(ex.dock_return(d.name), lang)}",
            _infinite(stay),
            text[does],
        ])  # fmt: skip
    parts += [text["returns"], _table(text["returns_header"], rows)]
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
    "bellman-update": render_bellman_update,
    "sweep-table": render_sweep_table,
    "loop-return": render_loop_return,
    "reward-designs": render_reward_designs,
}
