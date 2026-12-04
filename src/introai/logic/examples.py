"""Small examples for module 5: worked examples and Part A exercises.

Every factory returns a fresh object.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from introai.logic.cnf import cnf_clause_list
from introai.logic.fol import parse_term
from introai.logic.formula import Not, conjoin, parse
from introai.logic.hall import Cell, FloodedHall
from introai.logic.rules import Rule, parse_rule


@dataclass
class TruthTableExample:
    """A knowledge base as a list of sentences, queries, and the symbols in table order."""

    sentences: list
    queries: list
    symbols: list[str]

    @property
    def kb(self):
        return conjoin(self.sentences)


@dataclass
class HallExample:
    """A hall and the cells the robot visited, in order (percepts come from the hall)."""

    hall: FloodedHall
    visited: list[Cell]

    def situation(self) -> tuple[FloodedHall, list[Cell]]:
        return self.hall, list(self.visited)


@dataclass
class ForwardExample:
    rules: list[Rule]
    facts: list[str]


@dataclass
class BackwardExample:
    rules: list[Rule]
    goal: str
    answers: dict[str, bool]


@dataclass
class CnfExample:
    formula: object


@dataclass
class ResolutionExample:
    """A KB as a list of sentences and a query; ``clauses`` numbers the CNF of KB ∧ ¬query."""

    sentences: list
    query: object

    @property
    def kb(self):
        return conjoin(self.sentences)

    @property
    def clauses(self) -> list[frozenset]:
        """The clauses sentence by sentence, then those of ¬query; each one only once."""
        out: list[frozenset] = []
        for sentence in [*self.sentences, Not(self.query)]:
            out.extend(c for c in cnf_clause_list(sentence) if c not in out)
        return out


@dataclass
class UnifyExample:
    """Pairs of atoms to unify."""

    pairs: list[tuple]


def _pairs(*texts: tuple[str, str]) -> list[tuple]:
    return [(parse_term(a), parse_term(b)) for a, b in texts]


def _rules(text: str) -> list[Rule]:
    return [parse_rule(line) for line in text.strip().splitlines()]


def truth_table_worked() -> TruthTableExample:
    return TruthTableExample(
        [parse("P => Q"), parse("Q | R"), parse("~R")],
        [parse("Q"), parse("P"), parse("Q & ~R")],
        ["P", "Q", "R"],
    )


def truth_table_exercise() -> TruthTableExample:
    """Part A of lesson 5.1, exercise 1."""
    return TruthTableExample(
        [parse("P | Q"), parse("P => R"), parse("~(Q & R)")],
        [parse("Q <=> ~P"), parse("R"), parse("~(P & Q)")],
        ["P", "Q", "R"],
    )


def hall_worked() -> HallExample:
    return HallExample(FloodedHall.from_text("R..\n..W\n...\n"), [(1, 1), (1, 2), (1, 3), (2, 2)])


def hall_exercise() -> HallExample:
    """Part A of lesson 5.1, exercise 2."""
    return HallExample(
        FloodedHall.from_text("R.W.\n....\n....\n"), [(1, 1), (1, 2), (2, 1), (2, 2), (2, 3)]
    )


def fc_worked() -> ForwardExample:
    return ForwardExample(_rules("a => c\nb & c => d\nc & e => f\nd => f"), ["a", "b"])


def fc_exercise() -> ForwardExample:
    """Part A of lesson 5.2."""
    return ForwardExample(
        _rules("a => d\nb & d => e\nc & e => f\na & f => g\nd & h => g\nb => c\ne & g => b"),
        ["a", "b"],
    )


def bc_worked() -> BackwardExample:
    return BackwardExample(
        _rules("c & d => g\ne => g\na => c\nb => d\nf => e"),
        "g",
        {"a": True, "b": False, "f": True},
    )


def bc_exercise() -> BackwardExample:
    """Part A of lesson 5.3."""
    return BackwardExample(
        _rules("d & e => g\nf => g\na & b => d\nc => d\nb & h => e\nc => f"),
        "g",
        {"a": True, "b": False, "c": True, "h": True},
    )


def cnf_worked() -> CnfExample:
    return CnfExample(parse("D11 <=> (W12 | W21)"))


def cnf_exercise() -> CnfExample:
    """Part A of lesson 5.4, exercise 1."""
    return CnfExample(parse("(P => Q) <=> R"))


def resolution_worked() -> ResolutionExample:
    return ResolutionExample([parse("~D11"), parse("D11 <=> (W12 | W21)")], parse("~W21"))


def resolution_exercise() -> ResolutionExample:
    """Part A of lesson 5.4, exercise 2: the hall of the 5.1 exercise, water on (1, 3)."""
    return ResolutionExample(
        [
            parse("~W11"),
            parse("~W22"),
            parse("D12"),
            parse("D12 <=> (W11 | W13 | W22)"),
            parse("~D21"),
            parse("D21 <=> (W11 | W22 | W31)"),
        ],
        parse("W13"),
    )


def unify_worked() -> UnifyExample:
    return UnifyExample(
        _pairs(
            ("Knows(John, x)", "Knows(John, Jane)"),
            ("Knows(John, x)", "Knows(y, Bill)"),
            ("Knows(John, x)", "Knows(y, Mother(y))"),
            ("Knows(John, x)", "Knows(x, Elizabeth)"),
        )
    )


def mgu_exercise() -> UnifyExample:
    """Part A of lesson 5.5, exercise 2."""
    return UnifyExample(
        _pairs(
            ("Stored(x, ColdRoom)", "Stored(Milk, z)"),
            ("Near(x, Zone(x))", "Near(Robot1, y)"),
            ("Near(x, Zone(x))", "Near(y, y)"),
            ("Route(x, x)", "Route(Dock, AisleA)"),
            ("Path(x, y, x)", "Path(y, z, AisleA)"),
            ("Stored(x, y)", "Stored(z, z)"),
        )
    )


LOGIC_EXAMPLES: dict[str, Callable[[], object]] = {
    "truth_table_worked": truth_table_worked,
    "truth_table_exercise": truth_table_exercise,
    "hall_worked": hall_worked,
    "hall_exercise": hall_exercise,
    "fc_worked": fc_worked,
    "fc_exercise": fc_exercise,
    "bc_worked": bc_worked,
    "bc_exercise": bc_exercise,
    "cnf_worked": cnf_worked,
    "cnf_exercise": cnf_exercise,
    "resolution_worked": resolution_worked,
    "resolution_exercise": resolution_exercise,
    "unify_worked": unify_worked,
    "mgu_exercise": mgu_exercise,
}

LOGIC_EXERCISES = {
    "truth_table_exercise",
    "hall_exercise",
    "fc_exercise",
    "bc_exercise",
    "cnf_exercise",
    "resolution_exercise",
    "mgu_exercise",
}
