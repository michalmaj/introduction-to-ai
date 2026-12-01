"""Generated blocks for module 4: maps, distance tables, climbs, crossover and ant colonies.

- ``picking-map example=NAME``: the picking map with the dock ``D`` and the stops 1–9;
- ``distance-table example=NAME``: the distances between the dock (0) and the stops;
- ``two-opt-table example=NAME lang=pl|en``: steepest-ascent hill climbing, step by step;
- ``ga-table example=NAME lang=pl|en [show=inputs]``: order crossover, a tournament or
  roulette selection;
- ``aco-table example=NAME lang=pl|en [show=inputs]``: an ant's transition
  probabilities or a pheromone update.

For Part A exercises (``OPTIMIZE_EXERCISES``) lesson pages may show only the inputs:
``two-opt-table`` is refused, and the other two need ``show=inputs``.
"""

from __future__ import annotations

from introai.optimize import reference
from introai.optimize.examples import (
    OPTIMIZE_EXAMPLES,
    OPTIMIZE_EXERCISES,
    CrossoverExample,
    PheromoneExample,
    RouletteExample,
    TournamentExample,
    TransitionExample,
    TwoOptExample,
)
from introai.optimize.picking import PickingProblem


class OptimizeBlockError(ValueError):
    """A module 4 block that cannot be rendered."""


_TEXT = {
    "pl": {
        "step": "**Krok {k}.** Trasa {tour}, długość {length}.",
        "two_opt_header": "| Ruch (i, j) | Trasa | Długość |",
        "chosen": "Najkrótszy sąsiad: ruch {move}, długość {new} < {old}.",
        "stop": "Żaden sąsiad nie jest krótszy niż {length}: to optimum lokalne i wspinaczka "
        "się kończy.",
        "parent": "Rodzic {k}",
        "child": "Dziecko",
        "cuts": "Punkty cięcia: i = {i}, j = {j}.",
        "ox_steps": [
            "1. Dziecko zachowuje odcinek rodzica 1 na pozycjach {i}…{j}: {segment}.",
            "2. Geny rodzica 2 od pozycji {start}, z zawinięciem na początek: {order}.",
            "3. Bez genów z odcinka: {rest}.",
            "4. Wypełniają po kolei pozycje {positions}.",
        ],
        "individual": "Osobnik",
        "length": "Długość trasy",
        "tournaments": "Turnieje: {groups}.",
        "winners": "Zwycięzcy: {winners}.",
        "probability": "Prawdopodobieństwo",
        "inverse_sum": "Suma 1/L: {total}.",
        "at_stop": "Mrówka jest na przystanku {stop}.",
        "at_dock": "Mrówka jest w doku (0).",
        "unvisited": "Do odwiedzenia zostały: {stops}.",
        "stop_j": "Przystanek j",
        "weights": "Suma wag: {total}. Każde prawdopodobieństwo to waga podzielona przez tę sumę.",
        "ants": "Mrówki: {ants}.",
        "ant": "{tour} z L = {length}",
        "edge": "Krawędź",
        "before": "τ przed",
        "evaporated": "po parowaniu",
        "added": "dodane",
        "after": "τ po",
    },
    "en": {
        "step": "**Step {k}.** Tour {tour}, length {length}.",
        "two_opt_header": "| Move (i, j) | Tour | Length |",
        "chosen": "Shortest neighbour: move {move}, length {new} < {old}.",
        "stop": "No neighbour is shorter than {length}: a local optimum, so the climb stops.",
        "parent": "Parent {k}",
        "child": "Child",
        "cuts": "Cut points: i = {i}, j = {j}.",
        "ox_steps": [
            "1. The child keeps parent 1's segment at positions {i}…{j}: {segment}.",
            "2. Parent 2's genes from position {start} on, wrapping around: {order}.",
            "3. Without the genes of the segment: {rest}.",
            "4. They fill positions {positions} in this order.",
        ],
        "individual": "Individual",
        "length": "Tour length",
        "tournaments": "Tournaments: {groups}.",
        "winners": "Winners: {winners}.",
        "probability": "Probability",
        "inverse_sum": "Sum of 1/L: {total}.",
        "at_stop": "The ant is at stop {stop}.",
        "at_dock": "The ant is at the dock (0).",
        "unvisited": "Not visited yet: {stops}.",
        "stop_j": "Stop j",
        "weights": "Sum of the weights: {total}. Each probability is a weight divided by this sum.",
        "ants": "Ants: {ants}.",
        "ant": "{tour} with L = {length}",
        "edge": "Edge",
        "before": "τ before",
        "evaporated": "after evaporation",
        "added": "added",
        "after": "τ after",
    },
}


def reveals_answers(kind: str, params: dict[str, str]) -> bool:
    """Whether a block would show the answer of a Part A exercise."""
    if params.get("example") not in OPTIMIZE_EXERCISES:
        return False
    if kind == "two-opt-table":
        return True
    return kind in {"ga-table", "aco-table"} and params.get("show") != "inputs"


def _example(params: dict[str, str]):
    name = params.get("example")
    if name not in OPTIMIZE_EXAMPLES:
        raise OptimizeBlockError(f"unknown example {name!r}")
    return name, OPTIMIZE_EXAMPLES[name]()


def _text(params: dict[str, str]) -> dict:
    lang = params.get("lang")
    if lang not in _TEXT:
        raise OptimizeBlockError(f"lang must be pl or en, got {lang!r}")
    return _TEXT[lang]


def _inputs_only(params: dict[str, str]) -> bool:
    show = params.get("show", "all")
    if show not in {"inputs", "all"}:
        raise OptimizeBlockError(f"show must be inputs or all, got {show!r}")
    return show == "inputs"


def _num(value: float, params: dict[str, str], digits: int | None = None) -> str:
    text = f"{value:.{digits}f}" if digits is not None else f"{value:g}"
    return text.replace(".", ",") if params.get("lang") == "pl" else text


def _list(items) -> str:
    return "[" + ", ".join(str(x) for x in items) + "]"


def _row(cells) -> str:
    return "|" + "|".join(f" {c} " if str(c) else " " for c in cells) + "|"


def _separator(columns: int) -> str:
    return "|" + "---|" * columns


def _problem_of(name: str, example) -> object:
    if isinstance(example, TwoOptExample | TransitionExample):
        return example.problem
    raise OptimizeBlockError(f"{name} has no distance table")


def render_picking_map(params: dict[str, str]) -> str:
    name, example = _example(params)
    problem = _problem_of(name, example)
    if not isinstance(problem, PickingProblem):
        raise OptimizeBlockError(f"{name} is not on the picking map")
    if problem.n > 9:
        raise OptimizeBlockError("the map shows at most 9 stops")
    warehouse = problem.warehouse
    grid = [
        ["#" if (row, col) in warehouse.walls else "." for col in range(warehouse.cols)]
        for row in range(warehouse.rows)
    ]
    grid[problem.dock[0]][problem.dock[1]] = "D"
    for number, (row, col) in enumerate(problem.cells[1:], start=1):
        grid[row][col] = str(number)
    return "\n".join(["```text", *("".join(row) for row in grid), "```"])


def render_distance_table(params: dict[str, str]) -> str:
    name, example = _example(params)
    problem = _problem_of(name, example)
    stops = range(problem.n + 1)
    lines = [_row(["", *stops]), _separator(problem.n + 2)]
    for a in stops:
        lines.append(_row([f"**{a}**", *(problem.distance(a, b) for b in stops)]))
    return "\n".join(lines)


def render_two_opt_table(params: dict[str, str]) -> str:
    name, example = _example(params)
    text = _text(params)
    if not isinstance(example, TwoOptExample):
        raise OptimizeBlockError(f"{name} is not a hill-climbing example")
    problem, tour = example.problem, list(example.start)
    parts = []
    step = 1
    while True:
        length = problem.tour_length(tour)
        move = reference.best_neighbour(problem, tour)
        lines = [text["step"].format(k=step, tour=_list(tour), length=length), ""]
        lines += [text["two_opt_header"], _separator(3)]
        n = len(tour)
        for i in range(n - 1):
            for j in range(i + 1, n):
                neighbour = reference.two_opt(tour, i, j)
                cells = [f"({i}, {j})", _list(neighbour), problem.tour_length(neighbour)]
                if (i, j) == move:
                    cells = [f"**{c}**" for c in cells]
                lines.append(_row(cells))
        lines.append("")
        if move is None:
            lines.append(text["stop"].format(length=length))
            parts.append("\n".join(lines))
            return "\n\n".join(parts)
        new_tour = reference.two_opt(tour, *move)
        lines.append(
            text["chosen"].format(
                move=f"({move[0]}, {move[1]})", new=problem.tour_length(new_tour), old=length
            )
        )
        parts.append("\n".join(lines))
        tour = new_tour
        step += 1


def render_ga_table(params: dict[str, str]) -> str:
    name, example = _example(params)
    text = _text(params)
    inputs = _inputs_only(params)
    if isinstance(example, CrossoverExample):
        return _crossover(example, text, inputs)
    if isinstance(example, TournamentExample):
        return _tournament(example, text, inputs)
    if isinstance(example, RouletteExample):
        return _roulette(example, text, inputs, params)
    raise OptimizeBlockError(f"{name} is not a crossover, tournament or roulette example")


def _crossover(example: CrossoverExample, text: dict, inputs: bool) -> str:
    p1, p2, i, j = example.p1, example.p2, example.i, example.j
    n = len(p1)

    def marked(genes, bold):
        return [f"**{g}**" if bold and i <= k <= j else g for k, g in enumerate(genes)]

    lines = [_row(["", *range(n)]), _separator(n + 1)]
    lines.append(_row([text["parent"].format(k=1), *marked(p1, not inputs)]))
    lines.append(_row([text["parent"].format(k=2), *p2]))
    if inputs:
        return "\n".join(lines) + "\n\n" + text["cuts"].format(i=i, j=j)
    child = reference.order_crossover(p1, p2, i, j)
    lines.append(_row([text["child"], *marked(child, True)]))
    start = (j + 1) % n
    order = list(p2[start:]) + list(p2[:start])
    kept = set(p1[i : j + 1])
    rest = [g for g in order if g not in kept]
    positions = [(j + 1 + k) % n for k in range(len(rest))]
    steps = "\n".join(text["ox_steps"]).format(
        i=i,
        j=j,
        segment=_list(p1[i : j + 1]),
        start=start,
        order=_list(order),
        rest=_list(rest),
        positions=", ".join(str(p) for p in positions),
    )
    return "\n".join(lines) + "\n\n" + steps


def _tournament(example: TournamentExample, text: dict, inputs: bool) -> str:
    lengths = example.lengths
    lines = [
        _row([text["individual"], *range(len(lengths))]),
        _separator(len(lengths) + 1),
        _row([text["length"], *lengths]),
        "",
        text["tournaments"].format(groups=", ".join(_list(c) for c in example.contestants)),
    ]
    if not inputs:
        population = [[k] for k in range(len(lengths))]
        winners = [reference.tournament(population, lengths, c)[0] for c in example.contestants]
        lines += ["", text["winners"].format(winners=", ".join(str(w) for w in winners))]
    return "\n".join(lines)


def _roulette(example: RouletteExample, text: dict, inputs: bool, params: dict) -> str:
    lengths = example.lengths
    lines = [
        _row([text["individual"], *range(len(lengths))]),
        _separator(len(lengths) + 1),
        _row([text["length"], *lengths]),
    ]
    if inputs:
        return "\n".join(lines)
    inverse = [1 / length for length in lengths]
    total = sum(inverse)
    lines.append(_row(["1/L", *(_num(v, params, 4) for v in inverse)]))
    lines.append(_row([text["probability"], *(_num(v / total, params, 4) for v in inverse)]))
    return "\n".join(lines) + "\n\n" + text["inverse_sum"].format(total=_num(total, params, 4))


def render_aco_table(params: dict[str, str]) -> str:
    name, example = _example(params)
    text = _text(params)
    inputs = _inputs_only(params)
    if isinstance(example, TransitionExample):
        return _transition(example, text, inputs, params)
    if isinstance(example, PheromoneExample):
        return _pheromone(example, text, inputs, params)
    raise OptimizeBlockError(f"{name} is not a transition or pheromone example")


def _transition(example: TransitionExample, text: dict, inputs: bool, params: dict) -> str:
    current = example.current
    where = text["at_dock"] if current == 0 else text["at_stop"].format(stop=current)
    unvisited = ", ".join(str(s) for s in example.unvisited)
    alpha, beta = _num(example.alpha, params), _num(example.beta, params)
    intro = f"{where} {text['unvisited'].format(stops=unvisited)} α = {alpha}, β = {beta}."
    columns = [text["stop_j"], "τ", "d"]
    if not inputs:
        columns += ["η = 1/d", "τ^α · η^β", "p(j)"]
    lines = [_row(columns), _separator(len(columns))]
    problem, tau = example.problem, example.tau
    weights = {
        j: tau[current][j] ** example.alpha * (1 / problem.distance(current, j)) ** example.beta
        for j in example.unvisited
    }
    total = sum(weights.values())
    for j in example.unvisited:
        d = problem.distance(current, j)
        cells = [j, _num(tau[current][j], params), d]
        if not inputs:
            cells += [f"1/{d}", _num(weights[j], params, 4), _num(weights[j] / total, params, 4)]
        lines.append(_row(cells))
    result = intro + "\n\n" + "\n".join(lines)
    if not inputs:
        result += "\n\n" + text["weights"].format(total=_num(total, params, 4))
    return result


def _pheromone(example: PheromoneExample, text: dict, inputs: bool, params: dict) -> str:
    ants = ", ".join(
        text["ant"].format(tour=_list(tour), length=length)
        for tour, length in zip(example.tours, example.lengths)
    )
    intro = f"ρ = {_num(example.rho, params)}, q = {_num(example.q, params)}. " + text[
        "ants"
    ].format(ants=ants)
    size = len(example.tau)
    edges = [(a, b) for a in range(size) for b in range(a + 1, size)]
    added: dict[tuple[int, int], list[float]] = {edge: [] for edge in edges}
    for tour, length in zip(example.tours, example.lengths):
        stops = [0, *tour, 0]
        for a, b in zip(stops, stops[1:]):
            added[(min(a, b), max(a, b))].append(example.q / length)
    columns = [text["edge"], text["before"]]
    if not inputs:
        columns += [text["evaporated"], text["added"], text["after"]]
    lines = [_row(columns), _separator(len(columns))]
    for a, b in edges:
        before = example.tau[a][b]
        cells = [f"({a}, {b})", _num(before, params)]
        if not inputs:
            evaporated = before * (1 - example.rho)
            deposits = added[(a, b)]
            cells += [
                _num(evaporated, params),
                " + ".join(_num(v, params) for v in deposits) if deposits else "—",
                _num(evaporated + sum(deposits), params),
            ]
        lines.append(_row(cells))
    return intro + "\n\n" + "\n".join(lines)


RENDERERS = {
    "picking-map": render_picking_map,
    "distance-table": render_distance_table,
    "two-opt-table": render_two_opt_table,
    "ga-table": render_ga_table,
    "aco-table": render_aco_table,
}
