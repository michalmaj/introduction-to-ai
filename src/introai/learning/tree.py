"""Decision trees (lesson 7.5): the tree classes, prediction, printing, and a fast builder.

A tree is either a ``Leaf`` with a label or a ``Split`` that asks one question,
``features[feature] <= threshold``: yes goes ``left``, no goes ``right``.

``fast_build_tree`` builds the same tree as the lesson's ``build_tree`` (the same
entropy, thresholds and tie rules), but sorts each feature once per node and counts
labels as it sweeps, instead of recounting every split. The notebook uses it on the
whole log.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

Example = tuple[Sequence[float], str]


@dataclass(frozen=True)
class Leaf:
    """The answer at the end of a path."""

    label: str


@dataclass(frozen=True)
class Split:
    """A question: is ``features[feature] <= threshold``? Yes: ``left``; no: ``right``."""

    feature: int
    threshold: float
    left: Leaf | Split
    right: Leaf | Split


def predict(tree: Leaf | Split, features: Sequence[float]) -> str:
    """Follow the questions from the root to a leaf."""
    while isinstance(tree, Split):
        tree = tree.left if features[tree.feature] <= tree.threshold else tree.right
    return tree.label


def depth(tree: Leaf | Split) -> int:
    """The number of questions on the longest path."""
    return 0 if isinstance(tree, Leaf) else 1 + max(depth(tree.left), depth(tree.right))


def leaves(tree: Leaf | Split) -> int:
    return 1 if isinstance(tree, Leaf) else leaves(tree.left) + leaves(tree.right)


def _number(value: float) -> str:
    """At most six decimal places, without trailing zeros: 58.45, 1.425, 60."""
    return f"{value:.6f}".rstrip("0").rstrip(".")


def tree_text(tree: Leaf | Split, names: Sequence[str]) -> list[str]:
    """The tree as indented lines, the ``<=`` branch first."""
    if isinstance(tree, Leaf):
        return [f"-> {tree.label}"]
    name, t = names[tree.feature], _number(tree.threshold)
    lines = [f"{name} <= {t}"] + ["  " + line for line in tree_text(tree.left, names)]
    lines += [f"{name} > {t}"] + ["  " + line for line in tree_text(tree.right, names)]
    return lines


def _exact(value: float) -> str:
    """The short form when it reads back as the same float, else the full ``repr``:
    (24.25 + 24.27) / 2 is 24.259999999999998, not 24.26."""
    short = _number(value)
    return short if float(short) == value else repr(value)


def _observation(name: str, op: str, number: str) -> str:
    word = {"<=": "at_most", ">": "above"}[op]
    number = number.replace(".", "_").replace("-", "minus_").replace("+", "")
    return f"{name}_{word}_{number}"


def tree_to_technician(tree: Leaf | Split, names: Sequence[str]) -> str:
    """The tree as a technician's file (lesson 7.2): one observation per question and
    side, one rule per leaf that is not ``wait``. ``parse_technician`` reads it, and
    forward chaining gives the same label as ``predict``: an observation keeps the exact
    threshold, and its name is short (``voltage_at_most_24_26``) unless two thresholds
    would share it."""
    observations: dict[str, str] = {}
    meaning: dict[str, tuple[int, str, float]] = {}
    rules: list[str] = []

    def walk(node: Leaf | Split, path: list[str]) -> None:
        if isinstance(node, Leaf):
            if node.label != "wait":
                rules.append(" & ".join(path) + f" => {node.label}" if path else "")
            return
        name, t = names[node.feature], node.threshold
        for op, child in (("<=", node.left), (">", node.right)):
            key = (node.feature, op, t)
            observation = _observation(name, op, _number(t))
            if meaning.get(observation, key) != key:
                observation = _observation(name, op, _exact(t))
            suffix = 2
            while meaning.get(observation, key) != key:
                observation = f"{_observation(name, op, _exact(t))}_v{suffix}"
                suffix += 1
            meaning[observation] = key
            observations[observation] = f"{observation}: {name} {op} {_exact(t)}"
            walk(child, [*path, observation])

    walk(tree, [])
    rules = [rule for rule in rules if rule]
    if not rules:
        raise ValueError("the tree has no leaf other than wait under a question: no rules to write")
    return "\n".join([*observations.values(), "", *rules]) + "\n"


def _entropy(counts: Counter, n: int) -> float:
    """In bits, summed over the counts in increasing order, like ``reference.entropy``,
    so equal gains come out bitwise equal in both builders."""
    return -sum(c / n * math.log2(c / n) for c in sorted(counts.values()) if c) if n else 0.0


def _majority(labels: Sequence[str]) -> str:
    counts = Counter(labels)
    most = max(counts.values())
    return next(label for label in labels if counts[label] == most)


def _best_split(examples: Sequence[Example]) -> tuple[int, float, float] | None:
    n = len(examples)
    total = Counter(label for _, label in examples)
    whole = _entropy(total, n)
    best = None
    for feature in range(len(examples[0][0])):
        ordered = sorted(examples, key=lambda e: e[0][feature])
        left: Counter = Counter()
        right = Counter(total)
        for i in range(n - 1):
            label = ordered[i][1]
            left[label] += 1
            right[label] -= 1
            a, b = ordered[i][0][feature], ordered[i + 1][0][feature]
            if a == b:
                continue
            m = i + 1
            gain = whole - (m / n * _entropy(left, m) + (n - m) / n * _entropy(right, n - m))
            if gain > 0 and (best is None or gain > best[2]):
                best = (feature, (a + b) / 2, gain)
    return best


def fast_build_tree(examples: Sequence[Example], max_depth: int) -> Leaf | Split:
    """The lesson's ``build_tree``, with a sweep over sorted values for each split."""
    if not examples:
        raise ValueError("build_tree needs at least one example")
    labels = [label for _, label in examples]
    if max_depth == 0 or len(set(labels)) == 1:
        return Leaf(_majority(labels))
    split = _best_split(examples)
    if split is None:
        return Leaf(_majority(labels))
    feature, threshold, _ = split
    left = [e for e in examples if e[0][feature] <= threshold]
    right = [e for e in examples if e[0][feature] > threshold]
    return Split(feature, threshold, fast_build_tree(left, max_depth - 1),
                 fast_build_tree(right, max_depth - 1))  # fmt: skip
