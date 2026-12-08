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
  (``show=inputs``: the first paragraph only).

Numbers in tables are rounded to four decimal places and final answers to three;
"≈" marks a rounded number. ``lang=pl`` writes decimals with a comma. For Part A
exercises (``LEARNING_EXERCISES``) lesson pages may show only the inputs.
"""

from __future__ import annotations

from introai.authoring.probability_blocks import _eq, _num, _plain, _table
from introai.learning.examples import (
    LEARNING_EXAMPLES,
    LEARNING_EXERCISES,
    CvExample,
    EvaluationExample,
    KnnExample,
    PerceptronExample,
)
from introai.learning.reference import (
    accuracy,
    confusion_matrix,
    distance,
    knn_classify,
    nearest,
    perceptron_steps,
    standardize,
)
from introai.learning.robots import LABELS

KINDS = {
    "knn-table": KnnExample,
    "confusion-table": EvaluationExample,
    "cv-table": CvExample,
    "perceptron-trace": PerceptronExample,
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
    },
}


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


RENDERERS = {
    "knn-table": render_knn_table,
    "confusion-table": render_confusion_table,
    "cv-table": render_cv_table,
    "perceptron-trace": render_perceptron_trace,
}
