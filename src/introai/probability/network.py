"""Bayesian networks with binary variables (lesson 6.2).

A node stores P(name = true | its parents' values); P(false) is 1 minus that. A
network lists its nodes in topological order: every parent comes before its child.

Network files (``data/networks/*.txt``) describe one node after another. ``#`` starts
a comment and blank lines are skipped. A node is a header line, ``name`` for a node
without parents or ``name | parent1 parent2`` for a node with parents, followed by
indented rows. A node without parents has one row: P(true). A node with *k* parents
has 2^k rows ``T F … p``: the parents' values in header order, then P(true). Each
combination appears exactly once, in any order::

    battery_worn
        0.05

    battery_light_red | power_fault
        T 0.90
        F 0.03
"""

from __future__ import annotations

import itertools
import random
import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

NETWORKS_DIR = Path(__file__).resolve().parents[3] / "data" / "networks"

_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
_VALUES = {"T": True, "F": False}


@dataclass
class Node:
    """A variable with its parents and its table: ``cpt[parent values] = P(true)``."""

    name: str
    parents: tuple[str, ...]
    cpt: dict[tuple[bool, ...], float]


def parent_rows(k: int) -> list[tuple[bool, ...]]:
    """All combinations of k parent values, true first."""
    return list(itertools.product((True, False), repeat=k))


def _row_text(row: tuple[bool, ...]) -> str:
    return " ".join("T" if v else "F" for v in row)


class BayesNet:
    """A Bayesian network: ``variables`` in topological order, ``network[name]`` a node."""

    def __init__(self, nodes: Iterable[Node]) -> None:
        self._nodes: dict[str, Node] = {}
        for node in nodes:
            if node.name in self._nodes:
                raise ValueError(f"{node.name!r} is defined twice")
            for parent in node.parents:
                if parent not in self._nodes:
                    raise ValueError(f"parent {parent!r} must come before {node.name!r}")
            if len(set(node.parents)) != len(node.parents):
                raise ValueError(f"{node.name!r} lists a parent twice")
            if set(node.cpt) != set(parent_rows(len(node.parents))):
                raise ValueError(
                    f"{node.name!r} needs {2 ** len(node.parents)} rows, "
                    "one for each combination of its parents' values"
                )
            for p in node.cpt.values():
                if not 0 <= p <= 1:
                    raise ValueError(f"{node.name!r}: probability {p} is outside [0, 1]")
            self._nodes[node.name] = node
        self.variables: list[str] = list(self._nodes)

    def __getitem__(self, name: str) -> Node:
        return self._nodes[name]

    def __contains__(self, name: object) -> bool:
        return name in self._nodes

    def __len__(self) -> int:
        return len(self._nodes)

    def __iter__(self) -> Iterator[Node]:
        return iter(self._nodes.values())

    def __repr__(self) -> str:
        return f"BayesNet({len(self)} nodes: {', '.join(self.variables)})"


def _parse_header(line: str, number: int) -> tuple[str, tuple[str, ...]]:
    name, _, rest = line.partition("|")
    name = name.strip()
    parents = tuple(rest.split()) if "|" in line else ()
    if not _NAME.match(name) or ("|" in line and not parents):
        raise ValueError(f"line {number}: a header is 'name' or 'name | parent1 parent2'")
    if not all(_NAME.match(p) for p in parents):
        raise ValueError(f"line {number}: a header is 'name' or 'name | parent1 parent2'")
    if name in parents:
        raise ValueError(f"line {number}: {name!r} cannot be its own parent")
    if len(set(parents)) != len(parents):
        raise ValueError(f"line {number}: {name!r} lists a parent twice")
    return name, parents


def _parse_row(line: str, number: int, k: int) -> tuple[tuple[bool, ...], float]:
    *values, last = line.split()
    if len(values) != k:
        raise ValueError(f"line {number}: expected {k} value{'s' * (k != 1)} and P(true)")
    if not all(v in _VALUES for v in values):
        raise ValueError(f"line {number}: parent values are T or F")
    try:
        p = float(last)
    except ValueError:
        raise ValueError(f"line {number}: {last!r} is not a probability") from None
    if not 0 <= p <= 1:
        raise ValueError(f"line {number}: probability {p} is outside [0, 1]")
    return tuple(_VALUES[v] for v in values), p


def parse_network(text: str) -> BayesNet:
    """Read a network from text in the format of ``data/networks``."""
    blocks: list[tuple[int, str, tuple[str, ...], dict]] = []
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if not line[0].isspace():
            name, parents = _parse_header(line, number)
            if any(name == b[1] for b in blocks):
                raise ValueError(f"line {number}: {name!r} is defined twice")
            blocks.append((number, name, parents, {}))
            continue
        if not blocks:
            raise ValueError(f"line {number}: a row before any node header")
        _, name, parents, cpt = blocks[-1]
        row, p = _parse_row(line, number, len(parents))
        if row in cpt:
            what = _row_text(row) if row else "P(true)"
            raise ValueError(f"line {number}: repeated row {what}".rstrip())
        cpt[row] = p
    if not blocks:
        raise ValueError("the network has no nodes")
    defined = {b[1]: b[0] for b in blocks}
    seen: set[str] = set()
    for number, name, parents, cpt in blocks:
        for parent in parents:
            if parent not in defined:
                raise ValueError(f"line {number}: unknown parent {parent!r}")
            if parent not in seen:
                raise ValueError(f"line {number}: parent {parent!r} must come before {name!r}")
        for row in parent_rows(len(parents)):
            if row not in cpt:
                what = _row_text(row) if row else "P(true)"
                raise ValueError(f"line {number}: {name!r} has a missing row {what}")
        seen.add(name)
    return BayesNet(Node(name, parents, cpt) for _, name, parents, cpt in blocks)


def read_network(path: str | Path) -> BayesNet:
    """The network of a network file."""
    return parse_network(Path(path).read_text(encoding="utf-8"))


def robot_diagnostics() -> BayesNet:
    """The faults and symptoms of a warehouse robot, ``data/networks/robot_diagnostics.txt``."""
    return read_network(NETWORKS_DIR / "robot_diagnostics.txt")


def random_network(n: int, max_parents: int, rng: random.Random) -> BayesNet:
    """A random network of ``n`` nodes, each with up to ``max_parents`` earlier parents.

    The names are shuffled, so the topological order is not alphabetical, and each
    node lists its parents in random order. Probabilities lie in [0.05, 0.95].
    """
    names = [f"x{k:02d}" for k in rng.sample(range(n), n)]
    if names == sorted(names) and n > 1:
        names.reverse()
    nodes = []
    for i, name in enumerate(names):
        parents = tuple(rng.sample(names[:i], min(i, rng.randint(0, max_parents))))
        cpt = {row: round(rng.uniform(0.05, 0.95), 2) for row in parent_rows(len(parents))}
        nodes.append(Node(name, parents, cpt))
    return BayesNet(nodes)


def perturbed(network: BayesNet, spread: float, rng: random.Random) -> BayesNet:
    """A copy of ``network`` with every P(true) multiplied by a random factor in
    [1 − spread, 1 + spread], kept within [0, 1]."""
    return BayesNet(
        Node(
            node.name,
            node.parents,
            {
                row: min(1.0, max(0.0, p * (1 + rng.uniform(-spread, spread))))
                for row, p in node.cpt.items()
            },
        )
        for node in network
    )
