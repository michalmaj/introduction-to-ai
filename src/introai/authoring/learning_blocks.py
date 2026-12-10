"""Generated blocks for module 7: kNN by hand, evaluation, cross-validation, perceptron.

- ``knn-table example=NAME lang=pl|en [show=inputs]``: the robots, the new robot, the
  means and deviations of the log; then the standardized values, both distances and the
  1-NN and 3-NN labels in measurement units and after standardizing
  (``show=inputs``: up to the means and deviations);
- ``confusion-table example=NAME lang=pl|en [show=inputs]``: the robots with their true
  and predicted labels; then the confusion matrix, the accuracy, the accuracy on broken
  robots, the broken robots predicted ``wait`` and the answer "always wait"
  (``show=inputs``: the robots only);
- ``cv-table example=NAME lang=pl|en [show=inputs]``: validation accuracy per split and
  k, the means and the best k (``show=inputs``: without the means and the best k);
- ``perceptron-trace example=NAME lang=pl|en [show=inputs]``: the examples, the learning
  rate and the start; one row per example and epoch; the result
  (``show=inputs``: the first paragraph only);
- ``kmeans-step example=NAME lang=pl|en [show=inputs]``: the points and the starting
  stations; for each update the squared distances with the chosen station (ties and
  changes marked), the new stations as means and the SSE; when it stops
  (``show=inputs``: the points and the starting stations);
- ``split-table example=NAME lang=pl|en [show=inputs]``: the robots and the candidate
  splits; the node's label counts and entropy; for each candidate both sides, their
  entropies, the weighted mean and the gain; the better candidate
  (``show=inputs``: the robots and the candidates);
- ``regression-steps example=NAME lang=pl|en [show=inputs]``: the points and the learning
  rate; the means, the two sums, the slope and intercept, the errors and the MSE; one
  gradient step from 0 (``show=inputs``: the points and the rate);
- ``genome-table example=NAME lang=pl|en [show=inputs]``: the genes; the decoded network;
  the network with the step function on the XOR inputs and the number wrong
  (``show=inputs``: the genes);
- ``minutes-table example=NAME lang=pl|en [show=inputs]``: the robots with the repair
  chosen and the right one; the cost, whether a fault remains, the minutes lost and their
  mean (``show=inputs``: the robots).

Numbers in tables are rounded to four decimal places and final answers to three;
"≈" marks a rounded number. ``lang=pl`` writes decimals with a comma. For Part A
exercises (``LEARNING_EXERCISES``) lesson pages may show only the inputs.
"""

from __future__ import annotations

from introai.authoring.probability_blocks import _eq, _exact, _num, _plain, _table
from introai.learning.evolution import DOWNTIME, MINUTES, REPAIR_COSTS
from introai.learning.examples import (
    LEARNING_EXAMPLES,
    LEARNING_EXERCISES,
    CvExample,
    EvaluationExample,
    GenomeExample,
    KMeansExample,
    KnnExample,
    MinutesExample,
    PerceptronExample,
    RegressionExample,
    SplitExample,
)
from introai.learning.network import XOR_INPUTS, XOR_TARGETS
from introai.learning.network import step as step_function
from introai.learning.reference import (
    accuracy,
    confusion_matrix,
    decode,
    distance,
    entropy,
    fit_line,
    information_gain,
    kmeans_steps,
    knn_classify,
    nearest,
    perceptron_steps,
    regression_steps,
    standardize,
)
from introai.learning.robots import LABELS

KINDS = {
    "knn-table": KnnExample,
    "confusion-table": EvaluationExample,
    "cv-table": CvExample,
    "perceptron-trace": PerceptronExample,
    "kmeans-step": KMeansExample,
    "split-table": SplitExample,
    "regression-steps": RegressionExample,
    "genome-table": GenomeExample,
    "minutes-table": MinutesExample,
}
_EPOCHS = 20


class LearningBlockError(ValueError):
    """A module 7 block that cannot be rendered."""


_TEXT = {
    "pl": {
        "robots": "Roboty z dziennika i nowy robot:",
        "robot": "Robot",
        "label": "Etykieta",
        "new": "nowy",
        "stats": "Średnie z dziennika: {means}. Odchylenia standardowe: {deviations}.",
        "standardize": "Standaryzacja zamienia wartość *x* na (*x* − średnia) / odchylenie. "
        "Nowy robot: {values}.",
        "scaled": "{name} po standaryzacji",
        "raw_distance": "Odległość w jednostkach pomiaru",
        "scaled_distance": "Odległość po standaryzacji",
        "raw_line": "W jednostkach pomiaru najbliżej są roboty {order}.",
        "scaled_line": "Po standaryzacji najbliżej są roboty {order}.",
        "nn": "1-NN: {label} (robot {robot}). 3-NN: {labels}, więc {vote}.",
        "true": "Prawdziwa etykieta",
        "predicted": "Przewidziana etykieta",
        "matrix": "Macierz pomyłek: wiersz to prawdziwa etykieta, kolumna to przewidziana.",
        "accuracy": "Trafność: {right} z {n} robotów, {right} / {n} {value}.",
        "on_broken": "Trafność na zepsutych robotach: {right} z {n}, {right} / {n} {value}.",
        "missed": "Zepsute roboty uznane za sprawne (przewidziane `wait`): {missed}.",
        "always": "Odpowiedź „zawsze `wait`”: {right} z {n}, {right} / {n} {value}.",
        "cv_intro": "Trafność na części walidacyjnej każdego podziału (przykładowe liczby do "
        "ćwiczenia):",
        "split": "Podział {j}",
        "mean": "Średnia",
        "best": "Najwyższa średnia: *k* = {k}, ({terms}) / {n} {value}.",
        "examples": "Przykłady w kolejności czytania, (x₁, x₂) → y: {examples}. Współczynnik "
        "uczenia {rate}. Start: w = {w}, b = 0.",
        "trace_header": [
            "Epoka",
            "x",
            "y",
            "w · x + b",
            "Wyjście",
            "Poprawka",
            "w po kroku",
            "b po kroku",
        ],  # fmt: skip
        "converged": "Epoka {epoch} mija bez pomyłki, więc uczenie się kończy: w = {w}, b = {b}, "
        "po {updates}.",
        "not_converged": "Po {epochs} epokach wciąż są pomyłki: w = {w}, b = {b}.",
        "km_intro": "Punkty kompletacji (wiersz; kolumna) i stanowiska na start:",
        "km_point": "Punkt",
        "km_row": "Wiersz",
        "km_col": "Kolumna",
        "km_station": "Stanowisko {k}: {point}.",
        "km_update": "**Aktualizacja {k}.** Kwadraty odległości od stanowisk i najbliższe "
        "stanowisko:",
        "km_to": "Do stanowiska {k}",
        "km_chosen": "Stanowisko",
        "km_tie": "remis",
        "km_change": "zmiana",
        "km_means": "Nowe stanowiska to średnie ich punktów:",
        "km_mean": "stanowisko {k}, punkty {members}: {formula}",
        "km_empty": "stanowisko {k} nie ma punktów, więc zostaje w {point}",
        "km_stop": "Kolejne przypisanie jest takie samo, więc algorytm kończy po {n}.",
        "km_updates": ("aktualizacji", "aktualizacjach"),
        "sep": "; ",
        "sp_candidates": "Podziały do porównania: {first} i {second}.",
        "sp_node": "W węźle jest {n} robotów: {counts}. H = −({terms}) {value}.",
        "sp_header": [
            "Podział",
            "Lewa strona (≤)",
            "H lewej",
            "Prawa strona (>)",
            "H prawej",
            "Średnia ważona",
            "Zysk",
        ],  # fmt: skip
        "sp_best": "Większy zysk ma podział {split}.",
        "sp_tie": "Oba podziały mają ten sam zysk.",
        "rg_points": "Punkty (*x*; *y*):",
        "rg_point": "Punkt",
        "rg_rate": "Krok uczenia: {rate}.",
        "rg_means": "**Prosta ze wzoru.** x̄ = ({xs}) / {n} {x_mean}, ȳ = ({ys}) / {n} {y_mean}.",
        "rg_sum": "suma",
        "rg_slope": "Nachylenie = {sxy} / {sxx} {slope}. Wyraz wolny = {y_mean} − {slope_plain} · "
        "{x_mean} {intercept}.",
        "rg_header": ["Punkt", "Przewidywanie", "Błąd (przewidywanie − *y*)", "Błąd²"],
        "rg_mse": "MSE = ({terms}) / {n} {value}.",
        "rg_step": "**Jeden krok spadku gradientu.** Start: *w* = 0, *b* = 0, więc każde "
        "przewidywanie to 0, a błąd to −*y*.",
        "rg_grad_w": "gradient *w*",
        "rg_grad_b": "gradient *b*",
        "rg_after": "Po kroku: *w* = 0 − {rate} · ({gw}) {w}, *b* = 0 − {rate} · ({gb}) {b}.",
        "gn_genes": "Sieć {sizes} ma {n} genów:",
        "gn_gene": "Gen",
        "gn_value": "Wartość",
        "gn_decoded": "Po odkodowaniu każdy neuron bierze swoje wagi, a potem wyraz wolny:",
        "gn_header": ["Neuron", "Geny", "Wagi", "Wyraz wolny"],
        "gn_hidden": "ukryty {k}",
        "gn_output": "wyjściowy",
        "gn_run": "Sieć na wejściach XOR, z funkcją skoku (1, gdy *z* > 0, inaczej 0):",
        "gn_z_hidden": "*z* ukrytego {k}",
        "gn_z_output": "*z* wyjściowego",
        "gn_out": "Wyjście",
        "gn_right": "Dobrze?",
        "gn_wrong": "Błędne wyjścia: {wrong} z {n}.",
        "yes": "tak",
        "no": "nie",
        "mn_header": [
            "Robot",
            "Naprawa",
            "Właściwa naprawa (etykieta)",
            "Koszt naprawy",
            "Usterka zostaje?",
            "Stracone minuty",
        ],  # fmt: skip
        "mn_left": "tak, + {downtime}",
        "mn_mean": "Średnio ({terms}) / {n} {value} min na robota.",
    },
    "en": {
        "robots": "Robots from the log and the new robot:",
        "robot": "Robot",
        "label": "Label",
        "new": "new",
        "stats": "Means of the log: {means}. Standard deviations: {deviations}.",
        "standardize": "Standardizing turns a value *x* into (*x* − mean) / deviation. "
        "The new robot: {values}.",
        "scaled": "{name} standardized",
        "raw_distance": "Distance in measurement units",
        "scaled_distance": "Standardized distance",
        "raw_line": "In measurement units, the nearest are robots {order}.",
        "scaled_line": "After standardizing, the nearest are robots {order}.",
        "nn": "1-NN: {label} (robot {robot}). 3-NN: {labels}, so {vote}.",
        "true": "True label",
        "predicted": "Predicted label",
        "matrix": "Confusion matrix: a row is the true label, a column the predicted one.",
        "accuracy": "Accuracy: {right} of {n} robots, {right} / {n} {value}.",
        "on_broken": "Accuracy on broken robots: {right} of {n}, {right} / {n} {value}.",
        "missed": "Broken robots taken for healthy (predicted `wait`): {missed}.",
        "always": "The answer “always `wait`”: {right} of {n}, {right} / {n} {value}.",
        "cv_intro": "Validation accuracy in each split (example numbers for practice):",
        "split": "Split {j}",
        "mean": "Mean",
        "best": "The highest mean: *k* = {k}, ({terms}) / {n} {value}.",
        "examples": "The examples in reading order, (x₁, x₂) → y: {examples}. Learning rate "
        "{rate}. Start: w = {w}, b = 0.",
        "trace_header": [
            "Epoch",
            "x",
            "y",
            "w · x + b",
            "Output",
            "Correction",
            "w after",
            "b after",
        ],  # fmt: skip
        "converged": "Epoch {epoch} has no mistakes, so learning stops: w = {w}, b = {b}, "
        "after {updates}.",
        "not_converged": "After {epochs} epochs there are still mistakes: w = {w}, b = {b}.",
        "km_intro": "Pick points (row, column) and the starting stations:",
        "km_point": "Point",
        "km_row": "Row",
        "km_col": "Column",
        "km_station": "Station {k}: {point}.",
        "km_update": "**Update {k}.** Squared distances to the stations and the nearest station:",
        "km_to": "To station {k}",
        "km_chosen": "Station",
        "km_tie": "tie",
        "km_change": "change",
        "km_means": "The new stations are the means of their points:",
        "km_mean": "station {k}, points {members}: {formula}",
        "km_empty": "station {k} has no points, so it stays at {point}",
        "km_stop": "The next assignment is the same, so the algorithm stops after {n}.",
        "km_updates": ("update", "updates"),
        "sep": ", ",
        "sp_candidates": "Splits to compare: {first} and {second}.",
        "sp_node": "The node holds {n} robots: {counts}. H = −({terms}) {value}.",
        "sp_header": [
            "Split",
            "Left side (≤)",
            "H left",
            "Right side (>)",
            "H right",
            "Weighted mean",
            "Gain",
        ],  # fmt: skip
        "sp_best": "The larger gain: the split {split}.",
        "sp_tie": "Both splits have the same gain.",
        "rg_points": "Points (*x*, *y*):",
        "rg_point": "Point",
        "rg_rate": "Learning rate: {rate}.",
        "rg_means": "**The line from the formula.** x̄ = ({xs}) / {n} {x_mean}, ȳ = ({ys}) / {n} "
        "{y_mean}.",
        "rg_sum": "sum",
        "rg_slope": "Slope = {sxy} / {sxx} {slope}. Intercept = {y_mean} − {slope_plain} · "
        "{x_mean} {intercept}.",
        "rg_header": ["Point", "Prediction", "Error (prediction − *y*)", "Error²"],
        "rg_mse": "MSE = ({terms}) / {n} {value}.",
        "rg_step": "**One gradient step.** Start: *w* = 0, *b* = 0, so every prediction is 0 and "
        "the error is −*y*.",
        "rg_grad_w": "gradient of *w*",
        "rg_grad_b": "gradient of *b*",
        "rg_after": "After the step: *w* = 0 − {rate} · ({gw}) {w}, *b* = 0 − {rate} · ({gb}) {b}.",
        "gn_genes": "The network {sizes} has {n} genes:",
        "gn_gene": "Gene",
        "gn_value": "Value",
        "gn_decoded": "After decoding, each neuron takes its weights and then its bias:",
        "gn_header": ["Neuron", "Genes", "Weights", "Bias"],
        "gn_hidden": "hidden {k}",
        "gn_output": "output",
        "gn_run": "The network on the XOR inputs, with the step function (1 when *z* > 0, else 0):",
        "gn_z_hidden": "*z* of hidden {k}",
        "gn_z_output": "*z* of the output",
        "gn_out": "Output",
        "gn_right": "Right?",
        "gn_wrong": "Wrong outputs: {wrong} of {n}.",
        "yes": "yes",
        "no": "no",
        "mn_header": [
            "Robot",
            "Repair",
            "Right repair (label)",
            "Repair cost",
            "Fault left?",
            "Minutes lost",
        ],  # fmt: skip
        "mn_left": "yes, + {downtime}",
        "mn_mean": "On average ({terms}) / {n} {value} min per robot.",
    },
}


TEXT_ROBOT = {"pl": "Robot", "en": "Robot"}
TEXT_LABEL = {"pl": "Etykieta", "en": "Label"}


def reveals_answers(kind: str, params: dict[str, str]) -> bool:
    """Whether a block would show the answer of a Part A exercise."""
    return (
        kind in KINDS
        and params.get("example") in LEARNING_EXERCISES
        and params.get("show") != "inputs"
    )


def _setup(kind: str, params: dict[str, str]):
    name = params.get("example")
    if name not in LEARNING_EXAMPLES:
        raise LearningBlockError(f"unknown example {name!r}")
    example = LEARNING_EXAMPLES[name]()
    if not isinstance(example, KINDS[kind]):
        raise LearningBlockError(f"{name} is not an example for {kind}")
    lang = params.get("lang")
    if lang not in _TEXT:
        raise LearningBlockError(f"lang must be pl or en, got {lang!r}")
    show = params.get("show", "all")
    if show not in {"inputs", "all"}:
        raise LearningBlockError(f"show must be inputs or all, got {show!r}")
    return example, lang, show == "inputs"


def _code(text: str) -> str:
    return f"`{text}`"


# --- knn-table ----------------------------------------------------------------------------


def _neighbours(lang: str, robots, query, line: str) -> str:
    text = _TEXT[lang]
    numbered = [(f, (k, label)) for k, (f, label) in enumerate(robots, 1)]
    order = [k for _, (k, _) in nearest(numbered, query, len(numbered))]
    first = robots[order[0] - 1][1]
    three = [robots[k - 1][1] for k in order[:3]]
    vote = knn_classify(list(robots), query, 3)
    labels = ", ".join(_code(lab) for lab in three)
    nn = text["nn"].format(label=_code(first), robot=order[0], labels=labels, vote=_code(vote))
    return f"- {text[line].format(order=', '.join(map(str, order[:3])))} {nn}"


def render_knn_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("knn-table", params)
    text = _TEXT[lang]
    plain = lambda v: _plain(v, lang, 4)  # noqa: E731
    names = [_code(name) for name in ex.feature_names]
    rows = [[str(k), *(plain(v) for v in f), _code(label)] for k, (f, label) in
            enumerate(ex.robots, 1)]  # fmt: skip
    rows.append([text["new"], *(plain(v) for v in ex.query), "?"])
    pairs = lambda values: ", ".join(f"{n} {plain(v)}" for n, v in zip(names, values))  # noqa: E731
    parts = [
        text["robots"],
        _table([text["robot"], *names, text["label"]], rows),
        text["stats"].format(means=pairs(ex.means), deviations=pairs(ex.deviations)),
    ]
    if inputs:
        return "\n\n".join(parts)
    query = standardize(ex.query, ex.means, ex.deviations)
    values = ", ".join(
        f"{n} ({plain(x)} − {plain(m)}) / {plain(s)} {_eq(z, lang, 4)}"
        for n, x, m, s, z in zip(names, ex.query, ex.means, ex.deviations, query)
    )
    scaled = [(standardize(f, ex.means, ex.deviations), label) for f, label in ex.robots]
    header = [text["robot"], *(text["scaled"].format(name=n) for n in names),
              text["raw_distance"], text["scaled_distance"]]  # fmt: skip
    table = [
        [str(k), *(_num(v, lang) for v in z), _num(distance(f, ex.query), lang),
         _num(distance(z, query), lang)]
        for k, ((f, _), (z, _)) in enumerate(zip(ex.robots, scaled), 1)
    ]  # fmt: skip
    lines = [
        _neighbours(lang, ex.robots, ex.query, "raw_line"),
        _neighbours(lang, scaled, query, "scaled_line"),
    ]
    parts += [text["standardize"].format(values=values), _table(header, table), "\n".join(lines)]
    return "\n\n".join(parts)


# --- confusion-table ----------------------------------------------------------------------


def render_confusion_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("confusion-table", params)
    text = _TEXT[lang]
    rows = [[str(k), _code(a), _code(p)] for k, (a, p) in
            enumerate(zip(ex.actual, ex.predicted), 1)]  # fmt: skip
    parts = [_table([text["robot"], text["true"], text["predicted"]], rows)]
    if inputs:
        return "\n\n".join(parts)
    present = [lab for lab in LABELS if lab in ex.actual or lab in ex.predicted]
    matrix = confusion_matrix(list(ex.predicted), list(ex.actual), present)
    table = [[_code(a), *(str(matrix[a][p]) for p in present)] for a in present]
    n = len(ex.actual)
    right = sum(p == a for p, a in zip(ex.predicted, ex.actual))
    broken = [(p, a) for p, a in zip(ex.predicted, ex.actual) if a != "wait"]
    fixed = sum(p == a for p, a in broken)
    healthy = sum(a == "wait" for a in ex.actual)
    lines = [
        text["accuracy"].format(right=right, n=n,
                                value=_eq(accuracy(list(ex.predicted), list(ex.actual)), lang)),
        text["on_broken"].format(right=fixed, n=len(broken), value=_eq(fixed / len(broken), lang)),
        text["missed"].format(missed=sum(p == "wait" for p, _ in broken)),
        text["always"].format(right=healthy, n=n, value=_eq(healthy / n, lang)),
    ]  # fmt: skip
    parts += [
        text["matrix"],
        _table(["", *(_code(p) for p in present)], table),
        "\n".join(f"- {line}" for line in lines),
    ]
    return "\n\n".join(parts)


# --- cv-table -----------------------------------------------------------------------------


def render_cv_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("cv-table", params)
    text = _TEXT[lang]
    width = len(ex.folds[0])
    header = ["*k*", *(text["split"].format(j=j) for j in range(1, width + 1))]
    if not inputs:
        header.append(text["mean"])
    rows = []
    for k, row, mean in zip(ex.ks, ex.folds, ex.means()):
        cells = [str(k), *(_num(v, lang) for v in row)]
        if not inputs:
            cells.append(_num(mean, lang))
        rows.append(cells)
    parts = [text["cv_intro"], _table(header, rows)]
    if inputs:
        return "\n\n".join(parts)
    k, mean = ex.best()
    terms = " + ".join(_plain(v, lang, 4) for v in ex.folds[ex.ks.index(k)])
    parts.append(text["best"].format(k=k, terms=terms, n=width, value=_eq(mean, lang)))
    return "\n\n".join(parts)


# --- perceptron-trace ---------------------------------------------------------------------


def _vector(values, lang: str) -> str:
    return "(" + ", ".join(_plain(v, lang, 4) for v in values) + ")"


def _correction(change: float, lang: str) -> str:
    sign = "+" if change > 0 else "−"
    size = abs(change)
    times = "" if size == 1 else f"{_plain(size, lang, 4)} · "
    return f"w {sign} {times}x, b {sign} {_plain(size, lang, 4)}"


def _updates(n: int, lang: str) -> str:
    if lang == "pl":
        return f"{n} poprawce" if n == 1 else f"{n} poprawkach"
    return f"{n} correction" if n == 1 else f"{n} corrections"


def render_perceptron_trace(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("perceptron-trace", params)
    text = _TEXT[lang]
    width = len(ex.examples[0][0])
    listed = ", ".join(f"{_vector(x, lang)} → {y}" for x, y in ex.examples)
    parts = [text["examples"].format(examples=listed, rate=_plain(ex.rate, lang, 4),
                                     w=_vector([0] * width, lang))]  # fmt: skip
    if inputs:
        return parts[0]
    steps = perceptron_steps(list(ex.examples), _EPOCHS, ex.rate)
    rows = []
    for s in steps:
        change = ex.rate * (s.y - s.output)
        rows.append([str(s.epoch), _vector(s.x, lang), str(s.y), _plain(s.total, lang, 4),
                     str(s.output), _correction(change, lang) if s.updated else "—",
                     _vector(s.weights, lang), _plain(s.bias, lang, 4)])  # fmt: skip
    last = steps[-1]
    w, b = _vector(last.weights, lang), _plain(last.bias, lang, 4)
    if any(s.updated for s in steps if s.epoch == last.epoch):
        end = text["not_converged"].format(epochs=last.epoch, w=w, b=b)
    else:
        updates = _updates(sum(s.updated for s in steps), lang)
        end = text["converged"].format(epoch=last.epoch, w=w, b=b, updates=updates)
    parts += [_table(text["trace_header"], rows), end]
    return "\n\n".join(parts)


# --- kmeans-step --------------------------------------------------------------------------


def _point(values, lang: str) -> str:
    return "(" + _TEXT[lang]["sep"].join(_plain(v, lang, 4) for v in values) + ")"


def _count_words(n: int, lang: str) -> str:
    one, many = _TEXT[lang]["km_updates"]
    return f"{n} {one if n == 1 else many}"


def render_kmeans_step(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("kmeans-step", params)
    text = _TEXT[lang]
    plain = lambda v: _plain(v, lang, 4)  # noqa: E731
    rows = [[str(i), plain(r), plain(c)] for i, (r, c) in enumerate(ex.points, 1)]
    stations = " ".join(text["km_station"].format(k=k, point=_point(c, lang))
                        for k, c in enumerate(ex.centroids, 1))  # fmt: skip
    parts = [
        text["km_intro"],
        _table([text["km_point"], text["km_row"], text["km_col"]], rows),
        stations,
    ]
    if inputs:
        return "\n\n".join(parts)
    steps = kmeans_steps(list(ex.points), list(ex.centroids))
    current = [tuple(c) for c in ex.centroids]
    previous = None
    k = len(current)
    for number, step in enumerate(steps, 1):
        table = []
        for i, p in enumerate(ex.points):
            squared = [sum((a - b) ** 2 for a, b in zip(p, c)) for c in current]
            chosen = step.labels[i]
            notes = []
            if squared.count(min(squared)) > 1:
                notes.append(text["km_tie"])
            if previous is not None and previous[i] != chosen:
                notes.append(text["km_change"])
            mark = f"{chosen + 1} ({', '.join(notes)})" if notes else str(chosen + 1)
            table.append([str(i + 1), *(_num(d, lang) for d in squared), mark])
        header = [text["km_point"], *(text["km_to"].format(k=j) for j in range(1, k + 1)),
                  text["km_chosen"]]  # fmt: skip
        means = []
        for j in range(k):
            members = [i for i, label in enumerate(step.labels) if label == j]
            if not members:
                means.append(text["km_empty"].format(k=j + 1, point=_point(current[j], lang)))
                continue
            sums = []
            for axis in range(len(ex.points[0])):
                terms = " + ".join(plain(ex.points[i][axis]) for i in members)
                sums.append(f"({terms}) / {len(members)}")
            exact = all(_exact(v, 4) for v in step.centroids[j])
            sign = "=" if exact else "≈"
            formula = ("(" + text["sep"].join(sums) + f") {sign} "
                       + _point(step.centroids[j], lang))  # fmt: skip
            names = ", ".join(str(i + 1) for i in members)
            means.append(text["km_mean"].format(k=j + 1, members=names, formula=formula))
        lines = [f"- {line};" for line in means[:-1]] + [f"- {means[-1]}."]
        parts += [
            text["km_update"].format(k=number),
            _table(header, table),
            text["km_means"],
            "\n".join(lines),
            f"SSE {_eq(step.sse, lang, 4)}.",
        ]
        current = step.centroids
        previous = step.labels
    parts.append(text["km_stop"].format(n=_count_words(len(steps), lang)))
    return "\n\n".join(parts)


# --- split-table --------------------------------------------------------------------------


def _counts(labels, lang: str) -> str:
    order = list(dict.fromkeys(labels))
    return ", ".join(f"{_code(label)} {labels.count(label)}" for label in order)


def render_split_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("split-table", params)
    text = _TEXT[lang]
    plain = lambda v: _plain(v, lang, 4)  # noqa: E731
    names = [_code(name) for name in ex.feature_names]
    rows = [[str(i), *(plain(v) for v in f), _code(label)]
            for i, (f, label) in enumerate(ex.examples, 1)]  # fmt: skip
    splits = [f"{names[f]} ≤ {plain(t)}" for f, t in ex.candidates]
    parts = [
        _table([TEXT_ROBOT[lang], *names, TEXT_LABEL[lang]], rows),
        text["sp_candidates"].format(first=splits[0], second=splits[1]),
    ]
    if inputs:
        return "\n\n".join(parts)
    labels = [label for _, label in ex.examples]
    n = len(labels)
    order = list(dict.fromkeys(labels))
    terms = " + ".join(f"{labels.count(lab)}/{n} · log₂ {labels.count(lab)}/{n}" for lab in order)
    parts.append(text["sp_node"].format(n=n, counts=_counts(labels, lang), terms=terms,
                                        value=_eq(entropy(labels), lang, 4)))  # fmt: skip
    table = []
    gains = []
    for (f, t), name in zip(ex.candidates, splits):
        left = [label for x, label in ex.examples if x[f] <= t]
        right = [label for x, label in ex.examples if x[f] > t]
        h_left, h_right = entropy(left), entropy(right)
        weighted = len(left) / n * h_left + len(right) / n * h_right
        gain = information_gain(list(ex.examples), f, t)
        gains.append(gain)
        mean = (f"{len(left)}/{n} · {plain(h_left)} + {len(right)}/{n} · {plain(h_right)} "
                f"{_eq(weighted, lang, 4)}")  # fmt: skip
        table.append([name, _counts(left, lang), _num(h_left, lang), _counts(right, lang),
                      _num(h_right, lang), mean, _num(gain, lang)])  # fmt: skip
    parts.append(_table(text["sp_header"], table))
    if abs(gains[0] - gains[1]) <= 1e-12:
        parts.append(text["sp_tie"])
    else:
        better = splits[0] if gains[0] > gains[1] else splits[1]
        parts.append(text["sp_best"].format(split=better))
    return "\n\n".join(parts)


# --- regression-steps ---------------------------------------------------------------------


def _signed(value: float, lang: str) -> str:
    """A number in parentheses when it is negative: (−3)."""
    text = _plain(value, lang, 4)
    return f"({text})" if value < 0 else text


def render_regression_steps(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("regression-steps", params)
    text = _TEXT[lang]
    plain = lambda v: _plain(v, lang, 4)  # noqa: E731
    xs = [x for x, _ in ex.points]
    ys = [y for _, y in ex.points]
    n = len(xs)
    rows = [[str(i), plain(x), plain(y)] for i, (x, y) in enumerate(ex.points, 1)]
    parts = [
        text["rg_points"],
        _table([text["rg_point"], "*x*", "*y*"], rows),
        text["rg_rate"].format(rate=plain(ex.rate)),
    ]
    if inputs:
        return "\n\n".join(parts)
    x_mean, y_mean = sum(xs) / n, sum(ys) / n
    parts.append(text["rg_means"].format(
        xs=" + ".join(plain(x) for x in xs), ys=" + ".join(plain(y) for y in ys), n=n,
        x_mean=_eq(x_mean, lang, 4), y_mean=_eq(y_mean, lang, 4)))  # fmt: skip
    table = []
    for i, (x, y) in enumerate(ex.points, 1):
        dx, dy = x - x_mean, y - y_mean
        table.append([str(i), _num(dx, lang), _num(dy, lang), _num(dx * dy, lang),
                      _num(dx * dx, lang)])  # fmt: skip
    sxy = sum((x - x_mean) * (y - y_mean) for x, y in ex.points)
    sxx = sum((x - x_mean) ** 2 for x in xs)
    table.append([text["rg_sum"], "", "", _num(sxy, lang), _num(sxx, lang)])
    parts.append(_table([text["rg_point"], "*x* − x̄", "*y* − ȳ", "(*x* − x̄)(*y* − ȳ)",
                         "(*x* − x̄)²"], table))  # fmt: skip
    slope, intercept = fit_line(xs, ys)
    parts.append(text["rg_slope"].format(
        sxy=plain(sxy), sxx=plain(sxx), slope=_eq(slope, lang, 4), slope_plain=plain(slope),
        y_mean=plain(y_mean), x_mean=plain(x_mean), intercept=_eq(intercept, lang, 4)))  # fmt: skip
    errors = [slope * x + intercept - y for x, y in ex.points]
    parts.append(_table(text["rg_header"], [
        [str(i), _num(slope * x + intercept, lang), _num(e, lang), _num(e * e, lang)]
        for i, ((x, _), e) in enumerate(zip(ex.points, errors), 1)]))  # fmt: skip
    squares = " + ".join(plain(e * e) for e in errors)
    loss = sum(e * e for e in errors) / n
    parts.append(text["rg_mse"].format(terms=squares, n=n, value=_eq(loss, lang, 4)))
    first, second = regression_steps([((x,), y) for x, y in ex.points], ex.rate, 2)
    w_terms = " + ".join(f"{_signed(-y, lang)} · {plain(x)}" for x, y in ex.points)
    b_terms = " + ".join(_signed(-y, lang) for y in ys)
    w_sum = -sum(x * y for x, y in ex.points)
    b_sum = -sum(ys)
    gw, gb = first.gradients[0], first.bias_gradient
    lines = [
        f"- {text['rg_grad_w']}: 2/{n} · ({w_terms}) = 2/{n} · {_signed(w_sum, lang)} "
        f"{_eq(gw, lang, 4)};",
        f"- {text['rg_grad_b']}: 2/{n} · ({b_terms}) = 2/{n} · {_signed(b_sum, lang)} "
        f"{_eq(gb, lang, 4)}.",
    ]
    parts += [text["rg_step"], "\n".join(lines), text["rg_after"].format(
        rate=plain(ex.rate), gw=plain(gw), gb=plain(gb), w=_eq(second.weights[0], lang, 4),
        b=_eq(second.bias, lang, 4))]  # fmt: skip
    return "\n\n".join(parts)


# --- genome-table -------------------------------------------------------------------------


def render_genome_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("genome-table", params)
    text = _TEXT[lang]
    plain = lambda v: _plain(v, lang, 4)  # noqa: E731
    genome = list(ex.genome)
    sizes = "(" + ", ".join(str(s) for s in ex.sizes) + ")"
    parts = [
        text["gn_genes"].format(sizes=sizes, n=len(genome)),
        _table(
            [text["gn_gene"], *(str(i) for i in range(1, len(genome) + 1))],
            [[text["gn_value"], *(plain(g) for g in genome)]],
        ),  # fmt: skip
    ]
    if inputs:
        return "\n\n".join(parts)
    if len(ex.sizes) != 3 or ex.sizes[0] != 2 or ex.sizes[2] != 1:
        raise LearningBlockError("genome-table draws networks (2, h, 1) on XOR")
    hidden, output = decode(genome, ex.sizes)
    rows, k = [], 1
    for j, (weights, bias) in enumerate([*hidden, *output]):
        name = text["gn_hidden"].format(k=j + 1) if j < len(hidden) else text["gn_output"]
        end = k + len(weights)
        rows.append([name, f"{k}–{end}", _point(weights, lang), plain(bias)])
        k = end + 1
    parts += [text["gn_decoded"], _table(text["gn_header"], rows), text["gn_run"]]
    header = ["*x*₁", "*x*₂"]
    for j in range(len(hidden)):
        header += [text["gn_z_hidden"].format(k=j + 1), f"*h*{chr(0x2081 + j)}"]
    header += [text["gn_z_output"], text["gn_out"], "XOR", text["gn_right"]]
    table, wrong = [], 0
    for x, target in zip(XOR_INPUTS, XOR_TARGETS):
        row = [str(v) for v in x]
        values = []
        for weights, bias in hidden:
            z = sum(w * v for w, v in zip(weights, x)) + bias
            values.append(step_function(z))
            row += [plain(z), str(step_function(z))]
        ((weights, bias),) = output
        z = sum(w * v for w, v in zip(weights, values)) + bias
        out = step_function(z)
        wrong += out != target
        row += [plain(z), str(out), str(target), text["yes"] if out == target else text["no"]]
        table.append(row)
    parts += [_table(header, table), text["gn_wrong"].format(wrong=wrong, n=len(table))]
    return "\n\n".join(parts)


# --- minutes-table ------------------------------------------------------------------------


def render_minutes_table(params: dict[str, str]) -> str:
    ex, lang, inputs = _setup("minutes-table", params)
    text = _TEXT[lang]
    plain = lambda v: _plain(v, lang, 4)  # noqa: E731
    header = text["mn_header"]
    if inputs:
        rows = [[str(i), _code(a), _code(label)] for i, (a, label) in enumerate(ex.pairs, 1)]
        return _table(header[:3], rows)
    rows, minutes = [], []
    for i, (action, label) in enumerate(ex.pairs, 1):
        lost = MINUTES[action][label]
        left = lost > REPAIR_COSTS[action]
        minutes.append(lost)
        rows.append([str(i), _code(action), _code(label), plain(REPAIR_COSTS[action]),
                     text["mn_left"].format(downtime=plain(DOWNTIME)) if left else text["no"],
                     plain(lost)])  # fmt: skip
    mean = text["mn_mean"].format(terms=" + ".join(plain(m) for m in minutes), n=len(minutes),
                                  value=_eq(sum(minutes) / len(minutes), lang, 4))  # fmt: skip
    return "\n\n".join([_table(header, rows), mean])


RENDERERS = {
    "knn-table": render_knn_table,
    "confusion-table": render_confusion_table,
    "cv-table": render_cv_table,
    "perceptron-trace": render_perceptron_trace,
    "kmeans-step": render_kmeans_step,
    "split-table": render_split_table,
    "regression-steps": render_regression_steps,
    "genome-table": render_genome_table,
    "minutes-table": render_minutes_table,
}
