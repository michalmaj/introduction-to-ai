"""Reference inference for module 5: model checking, forward and backward chaining.

The lessons' tasks ask the student to write ``evaluate``, ``describe_cell`` and
``tt_entails`` (5.1), ``forward_chain`` and ``fc_entails`` (5.2), and
``backward_chain`` and ``explain`` (5.3). The rest is the course's machinery: the
robot's loop in the flooded hall, the Horn version of its rules, DPLL for checking
answers, and the steps that the generated tables show.
"""

from __future__ import annotations

import itertools
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field

from introai.logic.formula import And, Iff, Implies, Not, Or, Symbol, conjoin, symbols
from introai.logic.hall import Cell, FloodedHall, damp, water
from introai.logic.proof import Proof
from introai.logic.rules import Rule

# --- 5.1: models and entailment --------------------------------------------------------


def evaluate(formula, model: dict[str, bool]) -> bool:
    """The truth value of ``formula`` in ``model`` (a dict {symbol name: bool})."""
    if isinstance(formula, Symbol):
        return model[formula.name]
    if isinstance(formula, Not):
        return not evaluate(formula.operand, model)
    if isinstance(formula, And):
        return all(evaluate(op, model) for op in formula.operands)
    if isinstance(formula, Or):
        return any(evaluate(op, model) for op in formula.operands)
    if isinstance(formula, Implies):
        return not evaluate(formula.antecedent, model) or evaluate(formula.consequent, model)
    if isinstance(formula, Iff):
        return evaluate(formula.left, model) == evaluate(formula.right, model)
    raise TypeError(f"not a formula: {formula!r}")


def describe_cell(hall: FloodedHall, cell: Cell, is_damp: bool) -> list:
    """What the robot tells its knowledge base after visiting ``cell``.

    No water on the cell itself, the moisture rule for the cell, and the percept.
    """
    around = [water(n) for n in hall.neighbours(cell)]
    rule = Iff(damp(cell), around[0] if len(around) == 1 else Or(*around))
    percept = damp(cell) if is_damp else Not(damp(cell))
    return [Not(water(cell)), rule, percept]


def tt_entails(kb, query) -> bool:
    """KB ⊨ query: ``query`` is true in every model of ``kb``.

    The models are all assignments to the symbols of ``kb`` and ``query``; the search
    stops at the first model of ``kb`` where ``query`` is false.
    """
    names = sorted(symbols(kb) | symbols(query))
    for values in itertools.product([False, True], repeat=len(names)):
        model = dict(zip(names, values))
        if evaluate(kb, model) and not evaluate(query, model):
            return False
    return True


# --- DPLL (for checking answers and for comparisons) -----------------------------------


def _nnf(f, negate: bool = False):
    if isinstance(f, Symbol):
        return ("lit", f.name, not negate)
    if isinstance(f, Not):
        return _nnf(f.operand, not negate)
    if isinstance(f, Implies):
        return _nnf(Or(Not(f.antecedent), f.consequent), negate)
    if isinstance(f, Iff):
        both = And(Or(Not(f.left), f.right), Or(Not(f.right), f.left))
        return _nnf(both, negate)
    kind = ("or" if negate else "and") if isinstance(f, And) else ("and" if negate else "or")
    return (kind, [_nnf(op, negate) for op in f.operands])


def _clauses(node) -> set[frozenset]:
    if node[0] == "lit":
        return {frozenset([(node[1], node[2])])}
    parts = [_clauses(child) for child in node[1]]
    if node[0] == "and":
        return set().union(*parts)
    result = {frozenset()}
    for part in parts:
        result = {a | b for a in result for b in part}
    return {c for c in result if not any((name, not sign) in c for name, sign in c)}


def to_clauses(formula) -> set[frozenset]:
    """The CNF of ``formula`` as a set of clauses; a clause is a frozenset of (name, sign)."""
    return _clauses(_nnf(formula))


def _dpll(clauses: list[frozenset], model: dict[str, bool]) -> bool:
    while True:
        simplified = []
        for clause in clauses:
            if any(model.get(name) == sign for name, sign in clause):
                continue
            rest = frozenset(lit for lit in clause if lit[0] not in model)
            if not rest:
                return False
            simplified.append(rest)
        clauses = simplified
        if not clauses:
            return True
        unit = next((c for c in clauses if len(c) == 1), None)
        if unit is None:
            break
        ((name, sign),) = unit
        model = {**model, name: sign}
    name = next(iter(clauses[0]))[0]
    return _dpll(clauses, {**model, name: True}) or _dpll(clauses, {**model, name: False})


def dpll_satisfiable(formula) -> bool:
    return _dpll(list(to_clauses(formula)), {})


def dpll_entails(kb, query) -> bool:
    """KB ⊨ query, checked by DPLL: KB ∧ ¬query has no model."""
    return not dpll_satisfiable(And(kb, Not(query)))


# --- the robot in the flooded hall ------------------------------------------------------


@dataclass
class Question:
    """One question the robot asked: is ``cell`` safe? (``symbols``: the KB's size)."""

    step: int
    cell: Cell
    symbols: int
    seconds: float
    safe: bool


@dataclass
class Exploration:
    """What the robot did: the cells it visited, its questions, and why it stopped."""

    hall: FloodedHall
    visited: list[Cell] = field(default_factory=list)
    questions: list[Question] = field(default_factory=list)
    stopped: str = ""
    water_found: list[Cell] = field(default_factory=list)
    unknown: list[Cell] = field(default_factory=list)
    unasked: list[Cell] = field(default_factory=list)


def _frontier(hall: FloodedHall, visited: list[Cell]) -> list[Cell]:
    return sorted({n for v in visited for n in hall.neighbours(v)} - set(visited))


def explore(
    hall: FloodedHall,
    describe_cell: Callable,
    entails: Callable,
    max_symbols: int | None = None,
) -> Exploration:
    """A knowledge-based robot: tell the KB about each visited cell, ask before each move.

    The robot asks about the frontier cells (unvisited neighbours of visited cells) in
    row order and moves to the first one proved safe. It stops when no frontier cell
    can be proved safe, when a question would need more than ``max_symbols`` symbols,
    or when it drives into water (only a wrong ``entails`` can make it do that). At the
    end it asks which frontier cells surely have water. ``unknown`` lists the frontier
    cells it asked about and could not decide, ``unasked`` those it did not ask about
    because the question was too large.
    """
    run = Exploration(hall, visited=[hall.start])
    sentences = list(describe_cell(hall, hall.start, hall.is_damp(hall.start)))
    proved_safe: set[Cell] = set()

    def ask(query, cell) -> bool | None:
        kb = conjoin(sentences)
        size = len(symbols(kb) | symbols(query))
        if max_symbols is not None and size > max_symbols:
            return None
        start = time.perf_counter()
        answer = bool(entails(kb, query))
        if isinstance(query, Not):
            run.questions.append(
                Question(len(run.visited), cell, size, time.perf_counter() - start, answer)
            )
        return answer

    while not run.stopped:
        step = None
        undecided = set()  # cells asked about in this round and not proved safe
        for cell in _frontier(hall, run.visited):
            if cell in proved_safe:
                step = cell
                break
            answer = ask(Not(water(cell)), cell)
            if answer is None:
                run.stopped = "too many symbols"
                break
            if answer:
                proved_safe.add(cell)
                step = cell
                break
            undecided.add(cell)
        if run.stopped:
            break
        if step is None:
            run.stopped = "stuck"
            break
        run.visited.append(step)
        if step in hall.water:
            run.stopped = "drove into water"
            break
        sentences.extend(describe_cell(hall, step, hall.is_damp(step)))

    if run.stopped != "drove into water":
        for cell in _frontier(hall, run.visited):
            if cell not in proved_safe and ask(water(cell), cell):
                run.water_found.append(cell)
        rest = [
            c for c in _frontier(hall, run.visited) if c not in proved_safe | set(run.water_found)
        ]
        run.unknown = [c for c in rest if c in undecided]
        run.unasked = [c for c in rest if c not in undecided]
    return run


def hall_horn_rules(hall: FloodedHall, visited: list[Cell]) -> tuple[list[Rule], list[str]]:
    """The hall's safety knowledge as Horn rules: "a dry visited cell ⇒ its neighbours are safe".

    Facts: ``safe23`` for every visited cell and ``dry23`` for every visited cell that
    is not damp.
    """
    rules, facts = [], []
    for v in visited:
        name = f"{v[0]}{v[1]}"
        facts.append(f"safe{name}")
        if not hall.is_damp(v):
            facts.append(f"dry{name}")
        for n in hall.neighbours(v):
            rules.append(Rule((f"dry{name}",), f"safe{n[0]}{n[1]}"))
    return rules, facts


def explore_with_rules(hall: FloodedHall, entails: Callable) -> Exploration:
    """The robot of ``explore`` with Horn rules and ``entails(rules, facts, query)``."""
    run = Exploration(hall, visited=[hall.start])
    while not run.stopped:
        rules, facts = hall_horn_rules(hall, run.visited)
        step = None
        for cell in _frontier(hall, run.visited):
            start = time.perf_counter()
            answer = bool(entails(rules, facts, f"safe{cell[0]}{cell[1]}"))
            run.questions.append(
                Question(len(run.visited), cell, len(rules), time.perf_counter() - start, answer)
            )
            if answer:
                step = cell
                break
        if step is None:
            run.stopped = "stuck"
        else:
            run.visited.append(step)
            if step in hall.water:
                run.stopped = "drove into water"
    run.unknown = [] if run.stopped == "drove into water" else _frontier(hall, run.visited)
    return run


@dataclass
class FrontierModels:
    """The models of a hall situation: assignments of water to the frontier cells."""

    frontier: list[Cell]
    assignments: list[dict[Cell, bool]]
    consistent: list[bool]
    safe: list[Cell]
    water: list[Cell]
    unknown: list[Cell]


def frontier_models(hall: FloodedHall, visited: list[Cell]) -> FrontierModels:
    """Which assignments of water to the frontier agree with the percepts of ``visited``."""
    frontier = _frontier(hall, visited)
    assignments, consistent = [], []
    for values in itertools.product([False, True], repeat=len(frontier)):
        wet = dict(zip(frontier, values))
        assignments.append(wet)
        consistent.append(
            all(
                hall.is_damp(v) == any(wet.get(n, False) for n in hall.neighbours(v))
                for v in visited
            )
        )
    ok = [a for a, good in zip(assignments, consistent) if good]
    safe = [c for c in frontier if all(not a[c] for a in ok)]
    wet = [c for c in frontier if all(a[c] for a in ok)]
    unknown = [c for c in frontier if c not in safe and c not in wet]
    return FrontierModels(frontier, assignments, consistent, safe, wet, unknown)


# --- 5.2: forward chaining -------------------------------------------------------------


@dataclass
class ChainStep:
    """One fact taken from the agenda: the counts after it, the rules it fired, the agenda."""

    fact: str
    skipped: bool
    changed: list[tuple[int, int]]
    fired: list[int]
    counts: list[int]
    agenda: list[str]


def forward_chain_steps(rules: list[Rule], facts: list[str]) -> list[ChainStep]:
    """Forward chaining step by step (rules numbered from 1, as in the lessons)."""
    count = [len(rule.premises) for rule in rules]
    known: set[str] = set()
    agenda = deque(facts)
    steps = []
    while agenda:
        fact = agenda.popleft()
        if fact in known:
            steps.append(ChainStep(fact, True, [], [], list(count), list(agenda)))
            continue
        known.add(fact)
        changed, fired = [], []
        for k, rule in enumerate(rules):
            if fact in rule.premises:
                count[k] -= 1
                changed.append((k + 1, count[k]))
                if count[k] == 0:
                    fired.append(k + 1)
                    agenda.append(rule.conclusion)
        steps.append(ChainStep(fact, False, changed, fired, list(count), list(agenda)))
    return steps


def forward_chain(rules: list[Rule], facts: list[str]) -> list[str]:
    """Every fact known at the end, in the order it was first taken from the agenda."""
    return [step.fact for step in forward_chain_steps(rules, facts) if not step.skipped]


def forward_chain_indexed(rules: list[Rule], facts: list[str]) -> list[str]:
    """``forward_chain`` with an index from each symbol to the rules that use it.

    Same facts in the same order, but a fact touches only its own rules instead of
    the whole list, so the time grows linearly with the size of the rule base.
    """
    count = [len(rule.premises) for rule in rules]
    using: dict[str, list[int]] = {}
    for k, rule in enumerate(rules):
        for premise in rule.premises:
            using.setdefault(premise, []).append(k)
    known: dict[str, None] = {}
    agenda = deque(facts)
    while agenda:
        fact = agenda.popleft()
        if fact in known:
            continue
        known[fact] = None
        for k in using.get(fact, ()):
            count[k] -= 1
            if count[k] == 0:
                agenda.append(rules[k].conclusion)
    return list(known)


def fc_entails(rules: list[Rule], facts: list[str], query: str) -> bool:
    """Does forward chaining from ``facts`` reach ``query``?"""
    count = [len(rule.premises) for rule in rules]
    known: set[str] = set()
    agenda = deque(facts)
    while agenda:
        fact = agenda.popleft()
        if fact == query:
            return True
        if fact in known:
            continue
        known.add(fact)
        for k, rule in enumerate(rules):
            if fact in rule.premises:
                count[k] -= 1
                if count[k] == 0:
                    agenda.append(rule.conclusion)
    return False


# --- 5.3: backward chaining ------------------------------------------------------------


def backward_chain(rules: list[Rule], goal: str, ask: Callable) -> Proof | None:
    """Prove ``goal`` from the rules, asking ``ask(observation, chain)`` about observations.

    An observation (a symbol no rule concludes) is asked at most once; ``chain`` lists
    the goals from the top goal down to the one whose rule needs the observation. A
    derived goal tries its rules in order, proving premises left to right; a goal that
    is already being proved higher up fails (no cycles). Returns the proof or None.
    """
    concluded = {rule.conclusion for rule in rules}
    answers: dict[str, bool] = {}

    def prove(fact: str, path: list[str]) -> Proof | None:
        if fact in path:
            return None
        if fact not in concluded:
            if fact not in answers:
                answers[fact] = bool(ask(fact, list(path)))
            return Proof(fact) if answers[fact] else None
        for rule in rules:
            if rule.conclusion != fact:
                continue
            proofs = []
            for premise in rule.premises:
                proof = prove(premise, path + [fact])
                if proof is None:
                    break
                proofs.append(proof)
            else:
                return Proof(fact, rule, tuple(proofs))
        return None

    return prove(goal, [])


def explain(proof: Proof) -> list[str]:
    """How a fact was established, one line per fact, two spaces per level."""
    lines = []

    def walk(node: Proof, depth: int) -> None:
        pad = "  " * depth
        if node.rule is None:
            lines.append(f"{pad}{node.fact}: observed")
            return
        lines.append(f"{pad}{node.fact}: from {' and '.join(node.rule.premises)}")
        for child in node.premises:
            walk(child, depth + 1)

    walk(proof, 0)
    return lines


def diagnose(rules: list[Rule], goals: list[str], ask: Callable) -> tuple[str, Proof] | None:
    """The first goal that can be proved, with its proof; answers are shared across goals."""
    answers: dict[str, bool] = {}

    def remembered(observation: str, chain: list[str]) -> bool:
        if observation not in answers:
            answers[observation] = bool(ask(observation, chain))
        return answers[observation]

    for goal in goals:
        proof = backward_chain(rules, goal, remembered)
        if proof is not None:
            return goal, proof
    return None
