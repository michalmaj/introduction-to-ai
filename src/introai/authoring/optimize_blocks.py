"""Generated blocks for module 4: maps, distance tables, climbs, crossover and ant colonies.

- ``picking-map example=NAME``: the picking map with the dock ``D`` and the stops 1–9;
- ``distance-table example=NAME``: the distances between the dock (0) and the stops;
- ``two-opt-table example=NAME lang=pl|en``: steepest-ascent hill climbing, step by step;
- ``ga-table example=NAME lang=pl|en [show=inputs]``: order crossover, a tournament or
  roulette selection;
- ``aco-table example=NAME lang=pl|en [show=inputs]``: an ant's transition
  probabilities or a pheromone update;
- ``pso-table example=NAME lang=pl|en [show=inputs]``: one particle's step, term by term;
- ``schedule-table example=NAME lang=pl|en [show=inputs]``: a delivery schedule with its
  waiting, conflicts and cost, or a uniform crossover of two schedules;
- ``nfl-table example=NAME lang=pl|en [show=inputs]``: every function from 3 points to
  0/1, the best value each fixed probe order finds, and the means.

For Part A exercises (``OPTIMIZE_EXERCISES``) lesson pages may show only the inputs:
``two-opt-table`` is refused, and the other two need ``show=inputs``.
"""

from __future__ import annotations

from introai.optimize import reference
from introai.optimize.examples import (
    OPTIMIZE_EXAMPLES,
    OPTIMIZE_EXERCISES,
    CrossoverExample,
    NFLExample,
    PheromoneExample,
    PSOExample,
    RouletteExample,
    ScheduleCrossoverExample,
    ScheduleExample,
    TournamentExample,
    TransitionExample,
    TwoOptExample,
)
from introai.optimize.nfl import best_after, fixed_order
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
        "pso_intro": "w = {w}, c1 = {c1}, c2 = {c2}. Granice: {bounds}.",
        "bound": "{which} współrzędna od {lo} do {hi}",
        "bound_more": "{which} od {lo} do {hi}",
        "which": ["pierwsza", "druga", "trzecia", "czwarta"],
        "dimension": "Wymiar",
        "new_v": "nowe v",
        "new_x": "nowe x",
        "day": "Dzień: otwarcie {opens}, zamknięcie {closes}; rampy {ramps}; kolejność: {order}. "
        "Waga {weight}.",
        "cold_ramp": "{name} (chłodzona)",
        "before_word": "{a} przed {b}",
        "none_order": "dowolna",
        "schedule_header": "| Dostawa | Czas | Chłodnicza | Wózek | Przyjazd | Rampa | Start |",
        "schedule_more": " Koniec | Czekanie |",
        "yes": "tak",
        "no": "nie",
        "conflicts": "Konflikty:",
        "no_conflicts": "Konflikty: brak.",
        "ramp_conflict": "rampa {ramp}: {a} [{sa}, {ea}) i {b} [{sb}, {eb})",
        "forklift_conflict": "wózek {fork}: {a} [{sa}, {ea}) i {b} [{sb}, {eb})",
        "order_conflict": "kolejność {a} → {b}: {a} kończy się o {ea}, {b} zaczyna o {sb}",
        "cost": "Koszt = {weight} · {conflicts} + {waiting} = {cost}.",
        "cross_intro": "Gen dostawy pochodzi od P, gdy wylosowana liczba jest mniejsza niż 0,5, "
        "a w przeciwnym razie od Q. Waga {weight}.",
        "cross_header": "| Dostawa | P | Q | Losowanie |",
        "cross_more": " Od | Dziecko |",
        "nfl_intro": "Punkty {points}, wartości 0 albo 1 (mniejsza jest lepsza), {m}.",
        "nfl_m": {2: "dwie oceny", 3: "trzy oceny"},
        "nfl_class": {"increasing": "Niemalejąca?", "decreasing": "Nierosnąca?"},
        "nfl_class_plural": {"increasing": "niemalejących", "decreasing": "nierosnących"},
        "nfl_label": "„{first}, potem {second}”",
        "nfl_all": "- Średnia najlepszej wartości po wszystkich {n} funkcjach: {means}.",
        "nfl_members": "- Średnia po {n} funkcjach {name}: {means}.",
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
        "pso_intro": "w = {w}, c1 = {c1}, c2 = {c2}. Bounds: {bounds}.",
        "bound": "{which} coordinate from {lo} to {hi}",
        "bound_more": "{which} from {lo} to {hi}",
        "which": ["first", "second", "third", "fourth"],
        "dimension": "Dimension",
        "new_v": "new v",
        "new_x": "new x",
        "day": "The day: opens {opens}, closes {closes}; ramps {ramps}; order: {order}. "
        "Weight {weight}.",
        "cold_ramp": "{name} (refrigerated)",
        "before_word": "{a} before {b}",
        "none_order": "any",
        "schedule_header": (
            "| Delivery | Duration | Refrigerated | Forklift | Arrives | Ramp | Start |"
        ),
        "schedule_more": " End | Waiting |",
        "yes": "yes",
        "no": "no",
        "conflicts": "Conflicts:",
        "no_conflicts": "Conflicts: none.",
        "ramp_conflict": "ramp {ramp}: {a} [{sa}, {ea}) and {b} [{sb}, {eb})",
        "forklift_conflict": "forklift {fork}: {a} [{sa}, {ea}) and {b} [{sb}, {eb})",
        "order_conflict": "order {a} → {b}: {a} ends at {ea}, {b} starts at {sb}",
        "cost": "Cost = {weight} · {conflicts} + {waiting} = {cost}.",
        "cross_intro": "A delivery's gene comes from P when the drawn number is below 0.5, "
        "and from Q otherwise. Weight {weight}.",
        "cross_header": "| Delivery | P | Q | Draw |",
        "cross_more": " From | Child |",
        "nfl_intro": "Points {points} with values 0 or 1 (lower is better), {m}.",
        "nfl_m": {2: "two evaluations", 3: "three evaluations"},
        "nfl_class": {"increasing": "Non-decreasing?", "decreasing": "Non-increasing?"},
        "nfl_class_plural": {"increasing": "non-decreasing", "decreasing": "non-increasing"},
        "nfl_label": '"{first}, then {second}"',
        "nfl_all": "- Mean of the best value over all {n} functions: {means}.",
        "nfl_members": "- Mean over the {n} {name} functions: {means}.",
    },
}


def reveals_answers(kind: str, params: dict[str, str]) -> bool:
    """Whether a block would show the answer of a Part A exercise."""
    if params.get("example") not in OPTIMIZE_EXERCISES:
        return False
    if kind == "two-opt-table":
        return True
    revealing = {"ga-table", "aco-table", "pso-table", "schedule-table", "nfl-table"}
    return kind in revealing and params.get("show") != "inputs"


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
    text = text.replace("-", "−")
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


def render_pso_table(params: dict[str, str]) -> str:
    name, example = _example(params)
    text = _text(params)
    inputs = _inputs_only(params)
    if not isinstance(example, PSOExample):
        raise OptimizeBlockError(f"{name} is not a particle swarm example")
    ex = example
    bounds = ", ".join(
        text["bound" if d == 0 else "bound_more"].format(
            which=text["which"][d], lo=_num(lo, params), hi=_num(hi, params)
        )
        for d, (lo, hi) in enumerate(ex.bounds)
    )
    intro = text["pso_intro"].format(
        w=_num(ex.w, params), c1=_num(ex.c1, params), c2=_num(ex.c2, params), bounds=bounds
    )
    columns = [text["dimension"], "x", "v", "p", "g", "r1", "r2"]
    if not inputs:
        columns += ["w·v", "c1·r1·(p − x)", "c2·r2·(g − x)", text["new_v"], text["new_x"]]
    lines = [_row(columns), _separator(len(columns))]
    for d in range(len(ex.x)):
        cells = [d + 1] + [_num(v[d], params) for v in (ex.x, ex.v, ex.p, ex.g, ex.r1, ex.r2)]
        if not inputs:
            inertia = ex.w * ex.v[d]
            memory = ex.c1 * ex.r1[d] * (ex.p[d] - ex.x[d])
            social = ex.c2 * ex.r2[d] * (ex.g[d] - ex.x[d])
            velocity = inertia + memory + social
            raw = ex.x[d] + velocity
            lo, hi = ex.bounds[d]
            clipped = min(hi, max(lo, raw))
            position = _num(raw, params)
            if clipped != raw:
                position += f" → {_num(clipped, params)}"
            cells += [_num(round(v, 10), params) for v in (inertia, memory, social, velocity)]
            cells.append(position if clipped != raw else _num(round(raw, 10), params))
        lines.append(_row(cells))
    return intro + "\n\n" + "\n".join(lines)


def _day_intro(day, weight, text, params) -> str:
    ramps = ", ".join(
        text["cold_ramp"].format(name=r.name) if r.refrigerated else r.name for r in day.ramps
    )
    order = ", ".join(text["before_word"].format(a=a, b=b) for a, b in day.precedence)
    return text["day"].format(
        opens=day.opens, closes=day.closes, ramps=ramps, order=order or text["none_order"],
        weight=_num(weight, params),
    )  # fmt: skip


def _conflict_lines(day, schedule, text) -> list[str]:
    placed = [(d, *schedule[d.name]) for d in day.deliveries]
    found = []
    for i, (a, ramp_a, sa) in enumerate(placed):
        for b, ramp_b, sb in placed[i + 1 :]:
            ea, eb = sa + a.duration, sb + b.duration
            overlap = sa < eb and sb < ea
            names = {"a": a.name, "b": b.name, "sa": sa, "ea": ea, "sb": sb, "eb": eb}
            if ramp_a == ramp_b and overlap:
                found.append(text["ramp_conflict"].format(ramp=ramp_a, **names))
            if a.forklift is not None and a.forklift == b.forklift and overlap:
                found.append(text["forklift_conflict"].format(fork=a.forklift, **names))
    for first, second in day.precedence:
        end = schedule[first][1] + day.delivery(first).duration
        if end > schedule[second][1]:
            found.append(
                text["order_conflict"].format(a=first, b=second, ea=end, sb=schedule[second][1])
            )
    return found


def _cost_lines(day, schedule, weight, text, params) -> list[str]:
    found = _conflict_lines(day, schedule, text)
    wait = sum(schedule[d.name][1] - day.arrival(d) for d in day.deliveries)
    if found:
        lines = [text["conflicts"], ""]
        lines += [f"- {c}{'.' if k == len(found) - 1 else ';'}" for k, c in enumerate(found)]
    else:
        lines = [text["no_conflicts"]]
    total = weight * len(found) + wait
    lines += ["", text["cost"].format(
        weight=_num(weight, params), conflicts=len(found), waiting=wait, cost=_num(total, params)
    )]  # fmt: skip
    return lines


def render_schedule_table(params: dict[str, str]) -> str:
    name, example = _example(params)
    text = _text(params)
    inputs = _inputs_only(params)
    if isinstance(example, ScheduleExample):
        day, schedule = example.day, example.schedule
        header = text["schedule_header"] + ("" if inputs else text["schedule_more"])
        lines = [header, _separator(header.count("|") - 1)]
        for d in day.deliveries:
            ramp, start = schedule[d.name]
            cells = [d.name, d.duration, text["yes"] if d.refrigerated else text["no"],
                     d.forklift or "—", day.arrival(d), ramp, start]  # fmt: skip
            if not inputs:
                cells += [start + d.duration, start - day.arrival(d)]
            lines.append(_row(cells))
        result = _day_intro(day, example.weight, text, params) + "\n\n" + "\n".join(lines)
        if not inputs:
            result += "\n\n" + "\n".join(_cost_lines(day, schedule, example.weight, text, params))
        return result
    if isinstance(example, ScheduleCrossoverExample):
        ex = example
        header = text["cross_header"] + ("" if inputs else text["cross_more"])
        lines = [header, _separator(header.count("|") - 1)]
        child = {}
        for (name_, gene_p), draw in zip(ex.p.items(), ex.draws):
            gene_q = ex.q[name_]
            cells = [name_, f"({gene_p[0]}, {gene_p[1]})", f"({gene_q[0]}, {gene_q[1]})",
                     _num(draw, params)]  # fmt: skip
            source = "P" if draw < 0.5 else "Q"
            child[name_] = gene_p if source == "P" else gene_q
            if not inputs:
                cells += [source, f"({child[name_][0]}, {child[name_][1]})"]
            lines.append(_row(cells))
        intro = text["cross_intro"].format(weight=_num(ex.weight, params))
        intro = intro.replace("0.5", "0,5") if params.get("lang") == "pl" else intro
        result = intro + "\n\n" + "\n".join(lines)
        if not inputs:
            result += "\n\n" + "\n".join(_cost_lines(ex.day, child, ex.weight, text, params))
        return result
    raise OptimizeBlockError(f"{name} is not a schedule example")


def render_nfl_table(params: dict[str, str]) -> str:
    name, example = _example(params)
    text = _text(params)
    inputs = _inputs_only(params)
    if not isinstance(example, NFLExample):
        raise OptimizeBlockError(f"{name} is not a no free lunch example")
    ex = example
    points = ", ".join(str(x + 1) for x in range(ex.n))
    intro = text["nfl_intro"].format(points=points, m=text["nfl_m"][ex.m])
    columns = [" ".join(f"f({x + 1})" for x in range(ex.n))]
    labels = {
        algorithm: text["nfl_label"].format(first=order[0] + 1, second=order[1] + 1)
        for algorithm, order in ex.algorithms.items()
    }
    if not inputs:
        columns += [text["nfl_class"][ex.class_name], *labels.values()]
    lines = [_row(columns), _separator(len(columns))]
    members = ex.members()
    for f in ex.functions:
        cells = [" ".join(str(v) for v in f)]
        if not inputs:
            cells.append(text["yes"] if f in members else text["no"])
            cells += [best_after(fixed_order(order), f, ex.m) for order in ex.algorithms.values()]
        lines.append(_row(cells))
    table = "\n".join(lines)
    if inputs:
        return intro + "\n\n" + table

    def means(functions) -> str:
        parts = []
        for algorithm, order in ex.algorithms.items():
            total = sum(best_after(fixed_order(order), f, ex.m) for f in functions)
            value = _num(total / len(functions), params)
            parts.append(f"{labels[algorithm]} {total}/{len(functions)} = {value}")
        return "; ".join(parts)

    summary = [
        text["nfl_all"].format(n=len(ex.functions), means=means(ex.functions)),
        text["nfl_members"].format(
            n=len(members), name=text["nfl_class_plural"][ex.class_name], means=means(members)
        ),
    ]
    return intro + "\n\n" + table + "\n\n" + "\n".join(summary)


RENDERERS = {
    "picking-map": render_picking_map,
    "distance-table": render_distance_table,
    "two-opt-table": render_two_opt_table,
    "ga-table": render_ga_table,
    "aco-table": render_aco_table,
    "pso-table": render_pso_table,
    "schedule-table": render_schedule_table,
    "nfl-table": render_nfl_table,
}
