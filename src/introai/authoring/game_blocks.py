"""Generated blocks for game trees: Mermaid drawings and alpha-beta trace tables.

    <!-- generated:game-tree example=worked_tree values=minimax -->
    <!-- generated:alpha-beta-table example=worked_tree lang=pl -->
    <!-- generated:game-tree example=worked_chance_tree values=expectiminimax lang=pl -->
    <!-- generated:mcts-tree example=mcts_worked show=ucb lang=pl -->

``game-tree`` draws MAX nodes as ``▲`` and MIN nodes as ``▼``; leaves are
rounded and show their value for MAX. ``values=minimax`` adds the minimax value
of every inner node (with ``depth=N``: the tree cut off N moves deep, with the
estimates at the cutoff), ``values=alpha-beta`` what alpha-beta learned about
each node and which nodes it never visited. The thick edges are the moves both
players choose.

On a tree with chance nodes (lesson 3.7) chance nodes are circles and their
edges carry the probabilities; ``values=expectiminimax`` adds the values, and
``transform=square`` squares every leaf first. The thick edges are the choices
of MAX and MIN that optimal play can reach; chance does not choose, so every
edge below a chance node is thin. ``lang=pl`` writes decimals with a comma.

``mcts-tree`` (lesson 3.8) draws an MCTS tree with its statistics, U/N at every
node and N at the root; untried moves are dashed. ``show=ucb`` adds UCB1 on the
edges SELECT compares and thickens the path it takes, ``show=after`` draws the
tree after one more iteration with the changed nodes in bold.
"""

from __future__ import annotations

import math
import random
from collections import deque

from introai.games.core import CHANCE
from introai.games.examples import (
    CHANCE_EXAMPLES,
    GAME_EXAMPLES,
    GAME_EXERCISES,
    MCTS_EXAMPLES,
    squared_leaves,
)
from introai.games.mcts import Node
from introai.games.reference import (
    alpha_beta_search,
    backpropagate,
    expand,
    select,
    simulate,
    ucb1,
)
from introai.games.trees import ChanceTree, GameTree
from introai.trace import record


class GameBlockError(ValueError):
    """Raised for a game block that cannot be rendered; blocks.py reports it."""


_TEXT = {
    "pl": {
        "header": "| Krok | Węzeł | α | β | v | Co się stało |",
        "leaf": "liść",
        "return": "zwraca {v}",
        "cutoff_min": "odcięcie: v ≤ α, pominięte {skipped}",
        "cutoff_max": "odcięcie: v ≥ β, pominięte {skipped}",
        "last_min": "odcięcie przy ostatnim dziecku (v ≤ α): nic do pominięcia",
        "last_max": "odcięcie przy ostatnim dziecku (v ≥ β): nic do pominięcia",
        "summary": "Wartość korzenia: **{v}**, ruch: **{move}**. Pominięte liście: {pruned}.",
        "none": "brak",
    },
    "en": {
        "header": "| Step | Node | α | β | v | What happened |",
        "leaf": "leaf",
        "return": "returns {v}",
        "cutoff_min": "cutoff: v ≤ α, skipped {skipped}",
        "cutoff_max": "cutoff: v ≥ β, skipped {skipped}",
        "last_min": "cutoff at the last child (v ≤ α): nothing to skip",
        "last_max": "cutoff at the last child (v ≥ β): nothing to skip",
        "summary": "Root value: **{v}**, move: **{move}**. Pruned leaves: {pruned}.",
        "none": "none",
    },
}


def reveals_answers(kind: str, params: dict[str, str]) -> bool:
    """Whether a block would show the values, the pruning or the statistics of a Part A tree."""
    if params.get("example") not in GAME_EXERCISES:
        return False
    if kind == "game-tree":
        return "values" in params or "transform" in params
    if kind == "mcts-tree":
        return "show" in params
    return kind == "alpha-beta-table"


def _number(value: float) -> str:
    if value == math.inf:
        return "+∞"
    if value == -math.inf:
        return "−∞"
    return f"{value:g}".replace("-", "−")


def _decimal(value: float, lang: str) -> str:
    text = _number(value)
    return text.replace(".", ",") if lang == "pl" else text


def _lang(params: dict[str, str]) -> str:
    lang = params.get("lang", "en")
    if lang not in _TEXT:
        raise GameBlockError(f"unknown lang {lang!r}")
    return lang


def _tree(params: dict[str, str]) -> GameTree | ChanceTree:
    name = params.get("example")
    examples = {**GAME_EXAMPLES, **CHANCE_EXAMPLES}
    if name not in examples:
        raise GameBlockError(f"unknown example {name!r}")
    return examples[name]()


def _mark(tree: GameTree, node: str) -> str:
    return "▲" if tree.to_move(node) == "MAX" else "▼"


def _levels(tree: GameTree, depth: int | None = None) -> list[str]:
    """Inner nodes to draw, level by level, down to ``depth`` moves below the root."""
    order, queue = [], deque([tree.initial])
    while queue:
        node = queue.popleft()
        if tree.is_terminal(node) or (depth is not None and tree.depth(node) >= depth):
            continue
        order.append(node)
        queue.extend(tree.actions(node))
    return order


def _principal_variation(tree: GameTree, best: dict[str, str]) -> set[tuple[str, str]]:
    edges, node = set(), tree.initial
    while node in best:
        edges.add((node, best[node]))
        node = best[node]
    return edges


def _minimax_labels(tree: GameTree, depth: int | None):
    """Labels of inner nodes and each node's best move, by minimax (cut off at ``depth``)."""
    labels: dict[str, str] = {}
    best: dict[str, str] = {}

    def value(node: str) -> float:
        if tree.is_terminal(node):
            return tree.leaves[node]
        if depth is not None and tree.depth(node) >= depth:
            if not tree.evaluations or node not in tree.evaluations:
                raise GameBlockError(f"no evaluation for {node!r} at depth {depth}")
            v = tree.evaluations[node]
            labels[node] = f"{_mark(tree, node)} {node}: e = {_number(v)}"
            return v
        values = {child: value(child) for child in tree.actions(node)}
        pick = max if tree.to_move(node) == "MAX" else min
        v = pick(values.values())
        best[node] = next(child for child, w in values.items() if w == v)
        labels[node] = f"{_mark(tree, node)} {node} = {_number(v)}"
        return v

    value(tree.initial)
    return labels, best


def _alpha_beta_labels(tree: GameTree):
    """Labels from what alpha-beta returned at each node, and the nodes it never visited."""
    with record(kinds={"alpha-beta"}) as trace:
        alpha_beta_search(tree, tree.initial)
    labels: dict[str, str] = {}
    for event in trace.of_kind("alpha-beta"):
        data = event.data
        node, v = data["node"], data["value"]
        if data["outcome"] == "leaf":
            continue
        low, high = data["window"]
        sign = "≤" if v <= low else "≥" if v >= high else "="
        labels[node] = f"{_mark(tree, node)} {node} {sign} {_number(v)}"
    visited = {event.data["node"] for event in trace.of_kind("alpha-beta")}
    return labels, _minimax_labels(tree, None)[1], visited


def _preorder(tree: GameTree) -> list[str]:
    order, stack = [], [tree.initial]
    while stack:
        node = stack.pop()
        order.append(node)
        stack.extend(reversed(tree.actions(node)))
    return order


def render_game_tree(params: dict[str, str]) -> str:
    tree = _tree(params)
    lang = _lang(params)
    if isinstance(tree, ChanceTree):
        return _render_chance_tree(tree, params, lang)
    if params.get("values") == "expectiminimax":
        raise GameBlockError("values=expectiminimax needs a tree with chance nodes")
    if "transform" in params:
        raise GameBlockError("transform=square works only on trees with chance nodes")
    values = params.get("values")
    if values not in (None, "minimax", "alpha-beta"):
        raise GameBlockError(f"unknown values {values!r} (minimax or alpha-beta)")
    depth = None
    if "depth" in params:
        if values != "minimax":
            raise GameBlockError("depth=N works only with values=minimax")
        try:
            depth = int(params["depth"])
        except ValueError:
            raise GameBlockError(f"depth must be a whole number, got {params['depth']!r}") from None

    labels: dict[str, str] = {}
    best: dict[str, str] = {}
    visited: set[str] | None = None
    if values == "minimax":
        labels, best = _minimax_labels(tree, depth)
    elif values == "alpha-beta":
        labels, best, visited = _alpha_beta_labels(tree)

    thick = _principal_variation(tree, best)
    defined: set[str] = set()

    def node_text(node: str) -> str:
        if node in defined:
            return node
        defined.add(node)
        if tree.is_terminal(node):
            return f'{node}(["{node}: {_number(tree.leaves[node])}"])'
        return f'{node}["{labels.get(node, f"{_mark(tree, node)} {node}")}"]'

    lines = ["```mermaid", "graph TD"]
    for parent in _levels(tree, depth):
        for child in tree.actions(parent):
            arrow = "==>" if (parent, child) in thick else "-->"
            lines.append(f"    {node_text(parent)} {arrow} {node_text(child)}")
    if visited is not None:
        pruned = [node for node in _preorder(tree) if node not in visited]
        if pruned:
            lines += [
                "    classDef pruned stroke-dasharray: 5 4",
                f"    class {','.join(pruned)} pruned",
            ]
    lines.append("```")
    return "\n".join(lines)


def _render_chance_tree(tree: ChanceTree, params: dict[str, str], lang: str) -> str:
    values = params.get("values")
    if values not in (None, "expectiminimax"):
        raise GameBlockError(
            f"a tree with chance nodes takes values=expectiminimax, not {values!r}"
        )
    transform = params.get("transform")
    if transform not in (None, "square"):
        raise GameBlockError(f"unknown transform {transform!r} (square)")
    if transform == "square":
        tree = squared_leaves(tree)

    labels: dict[str, float] = {}
    best: dict[str, str] = {}
    if values == "expectiminimax":

        def value(node: str) -> float:
            if tree.is_terminal(node):
                return tree.leaves[node]
            kids = {child: value(child) for child in tree.actions(node)}
            if tree.to_move(node) == CHANCE:
                v = sum(tree.probability(node, child) * w for child, w in kids.items())
            else:
                v = (max if tree.to_move(node) == "MAX" else min)(kids.values())
                best[node] = next(child for child, w in kids.items() if w == v)
            labels[node] = v
            return v

        value(tree.initial)

    thick: set[tuple[str, str]] = set()
    reach = [tree.initial] if best else []
    while reach:
        node = reach.pop()
        if node in best:
            thick.add((node, best[node]))
            reach.append(best[node])
        elif not tree.is_terminal(node):
            reach.extend(tree.actions(node))

    defined: set[str] = set()

    def node_text(node: str) -> str:
        if node in defined:
            return node
        defined.add(node)
        if tree.is_terminal(node):
            return f'{node}(["{node}: {_decimal(tree.leaves[node], lang)}"])'
        text = node if node not in labels else f"{node} = {_decimal(labels[node], lang)}"
        if tree.to_move(node) == CHANCE:
            return f'{node}(("{text}"))'
        return f'{node}["{_mark(tree, node)} {text}"]'

    lines = ["```mermaid", "graph TD"]
    for parent in _levels(tree):
        chance = tree.to_move(parent) == CHANCE
        for child in tree.actions(parent):
            if chance:
                arrow = f"-->|{_decimal(tree.probability(parent, child), lang)}|"
            else:
                arrow = "==>" if (parent, child) in thick else "-->"
            lines.append(f"    {node_text(parent)} {arrow} {node_text(child)}")
    lines.append("```")
    return "\n".join(lines)


def _nodes(root: Node) -> list[Node]:
    """The nodes of an MCTS tree, level by level."""
    order, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        order.append(node)
        queue.extend(node.children)
    return order


def render_mcts_tree(params: dict[str, str]) -> str:
    lang = _lang(params)
    name = params.get("example")
    if name not in MCTS_EXAMPLES:
        raise GameBlockError(f"unknown example {name!r} (an MCTS example)")
    show = params.get("show")
    if show not in (None, "ucb", "after"):
        raise GameBlockError(f"unknown show {show!r} (ucb or after)")
    game, root = MCTS_EXAMPLES[name]()

    edge_ucb: dict[int, float] = {}
    path: set[int] = set()
    changed: set[int] = set()
    if show == "ucb":
        node = root
        while not node.untried and node.children:
            for child in node.children:
                edge_ucb[id(child)] = ucb1(child)
            node = max(node.children, key=ucb1)
            path.add(id(node))
    elif show == "after":
        before = {id(n): (n.total, n.visits) for n in _nodes(root)}
        new = expand(game, select(root))
        backpropagate(game, new, simulate(game, new.state, random.Random(0)))
        changed = {id(n) for n in _nodes(root) if before.get(id(n)) != (n.total, n.visits)}

    def label(node: Node) -> str:
        if node is root:
            return f'{node.state}["{_mark(game, node.state)} {node.state} {node.visits}"]'
        numbers = f"{_decimal(node.total, lang)}/{node.visits}"
        if game.is_terminal(node.state):
            return f'{node.state}(["{node.state} {numbers}"])'
        return f'{node.state}["{_mark(game, node.state)} {node.state} {numbers}"]'

    def untried(state: str) -> str:
        return f'{state}(["{state}"])' if game.is_terminal(state) else f'{state}["{state}"]'

    defined: set[str] = set()

    def text(node: Node) -> str:
        if node.state in defined:
            return node.state
        defined.add(node.state)
        return label(node)

    lines = ["```mermaid", "graph TD"]
    dashed: list[str] = []
    for node in _nodes(root):
        for child in node.children:
            arrow = "==>" if id(child) in path else "-->"
            if id(child) in edge_ucb:
                arrow += f"|{_decimal(round(edge_ucb[id(child)], 2), lang)}|"
            lines.append(f"    {text(node)} {arrow} {text(child)}")
        own = 0 if node is root else 1
        elided = node.visits > own + sum(child.visits for child in node.children)
        if elided and not game.is_terminal(node.state):
            rest = f"{node.state}_rest"
            lines.append(f'    {text(node)} -.- {rest}["⋯"]')
            dashed.append(rest)
            continue
        for move in node.untried:
            state = game.result(node.state, move)
            lines.append(f"    {text(node)} -.-> {untried(state)}")
            dashed.append(state)
    if dashed:
        lines += [
            "    classDef untried stroke-dasharray: 5 4",
            f"    class {','.join(dashed)} untried",
        ]
    if changed:
        bold = [n.state for n in _nodes(root) if id(n) in changed]
        lines += [
            "    classDef changed stroke-width:3px,font-weight:bold",
            f"    class {','.join(bold)} changed",
        ]
    lines.append("```")
    return "\n".join(lines)


def render_alpha_beta_table(params: dict[str, str]) -> str:
    lang = params.get("lang")
    if lang not in _TEXT:
        raise GameBlockError(f"unknown lang {lang!r}")
    tree = _tree(params)
    text = _TEXT[lang]
    with record(kinds={"alpha-beta", "utility"}) as trace:
        value, move = alpha_beta_search(tree, tree.initial)
    rows = []
    for step, event in enumerate(trace.of_kind("alpha-beta"), start=1):
        data = event.data
        node = data["node"]
        if data["outcome"] == "leaf":
            name, outcome = node, text["leaf"]
        else:
            name = f"{_mark(tree, node)} {node}"
            if data["outcome"] == "return":
                outcome = text["return"].format(v=_number(data["value"]))
            else:
                side = "max" if tree.to_move(node) == "MAX" else "min"
                key = f"cutoff_{side}" if data["skipped"] else f"last_{side}"
                outcome = text[key].format(skipped=", ".join(data["skipped"]))
        rows.append(
            f"| {step} | {name} | {_number(data['alpha'])} | {_number(data['beta'])} "
            f"| {_number(data['value'])} | {outcome} |"
        )
    seen = {event.data["state"] for event in trace.of_kind("utility")}
    pruned = [leaf for leaf in tree.leaves if leaf not in seen]
    separator = "|" + "---|" * (text["header"].count("|") - 1)
    summary = text["summary"].format(
        v=_number(value), move=move, pruned=", ".join(pruned) or text["none"]
    )
    return "\n".join([text["header"], separator, *rows]) + "\n\n" + summary
