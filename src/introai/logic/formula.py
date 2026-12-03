"""Propositional formulas as trees (module 5).

A formula is built from these classes:

- ``Symbol("P")``: a proposition symbol;
- ``Not(f)``, ``And(f, g, ...)``, ``Or(f, g, ...)`` (two or more operands, kept in
  ``.operands``), ``Implies(f, g)``, ``Iff(f, g)``.

``parse`` reads ASCII text: ``~`` (not), ``&`` (and), ``|`` (or), ``=>`` (implies),
``<=>`` (if and only if) and parentheses. ``~`` binds tightest, then ``&``, ``|``,
``=>`` and ``<=>``; ``=>`` groups to the right, so ``P => Q => R`` is
``P => (Q => R)``. ``str(f)`` writes text that ``parse`` reads back, and ``show(f)``
writes the same with the symbols ¬ ∧ ∨ ⇒ ⇔.

A *model* assigns a truth value to every symbol: a dict such as ``{"P": True}``.
"""

from __future__ import annotations

import itertools
import random
import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")


@dataclass(frozen=True)
class Symbol:
    """A proposition symbol, e.g. ``Symbol("W23")``."""

    name: str

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not _NAME.match(self.name):
            raise ValueError(f"a symbol name is an identifier such as P or W23, got {self.name!r}")

    def __str__(self) -> str:
        return _text(self, ascii_ops=True)


@dataclass(frozen=True)
class Not:
    """¬operand."""

    operand: object

    def __str__(self) -> str:
        return _text(self, ascii_ops=True)


@dataclass(frozen=True, init=False)
class And:
    """operand ∧ operand ∧ …, with at least two operands in ``.operands``."""

    operands: tuple

    def __init__(self, *operands) -> None:
        if len(operands) < 2:
            raise ValueError("And needs at least two operands")
        object.__setattr__(self, "operands", tuple(operands))

    def __repr__(self) -> str:
        return f"And({', '.join(map(repr, self.operands))})"

    def __str__(self) -> str:
        return _text(self, ascii_ops=True)


@dataclass(frozen=True, init=False)
class Or:
    """operand ∨ operand ∨ …, with at least two operands in ``.operands``."""

    operands: tuple

    def __init__(self, *operands) -> None:
        if len(operands) < 2:
            raise ValueError("Or needs at least two operands")
        object.__setattr__(self, "operands", tuple(operands))

    def __repr__(self) -> str:
        return f"Or({', '.join(map(repr, self.operands))})"

    def __str__(self) -> str:
        return _text(self, ascii_ops=True)


@dataclass(frozen=True)
class Implies:
    """antecedent ⇒ consequent."""

    antecedent: object
    consequent: object

    def __str__(self) -> str:
        return _text(self, ascii_ops=True)


@dataclass(frozen=True)
class Iff:
    """left ⇔ right."""

    left: object
    right: object

    def __str__(self) -> str:
        return _text(self, ascii_ops=True)


Formula = Symbol | Not | And | Or | Implies | Iff

_PRECEDENCE = {Iff: 1, Implies: 2, Or: 3, And: 4, Not: 5, Symbol: 6}
_ASCII = {Not: "~", And: " & ", Or: " | ", Implies: " => ", Iff: " <=> "}
_UNICODE = {Not: "¬", And: " ∧ ", Or: " ∨ ", Implies: " ⇒ ", Iff: " ⇔ "}


def _text(f, ascii_ops: bool) -> str:
    ops = _ASCII if ascii_ops else _UNICODE
    kind = type(f)
    if kind is Symbol:
        return f.name

    def part(child, wrap_same: bool = True) -> str:
        inner = _text(child, ascii_ops)
        child_level, level = _PRECEDENCE[type(child)], _PRECEDENCE[kind]
        if child_level < level or (child_level == level and wrap_same):
            return f"({inner})"
        return inner

    if kind is Not:
        return ops[Not] + part(f.operand, wrap_same=False)
    if kind in (And, Or):
        return ops[kind].join(part(op) for op in f.operands)
    if kind is Implies:
        return part(f.antecedent) + ops[Implies] + part(f.consequent, wrap_same=False)
    return part(f.left) + ops[Iff] + part(f.right)


def show(formula) -> str:
    """The formula with the symbols ¬ ∧ ∨ ⇒ ⇔."""
    return _text(formula, ascii_ops=False)


# --- parsing ---------------------------------------------------------------------------

_TOKEN = re.compile(r"\s*(<=>|=>|[~&|()]|[A-Za-z_][A-Za-z0-9_]*)")


def _tokens(text: str) -> list[str]:
    tokens, pos = [], 0
    text = text.rstrip()
    while pos < len(text):
        match = _TOKEN.match(text, pos)
        if not match:
            raise ValueError(f"cannot read the formula {text!r} at position {pos}")
        tokens.append(match.group(1))
        pos = match.end()
    return tokens


class _Parser:
    def __init__(self, text: str) -> None:
        self.text = text
        self.tokens = _tokens(text)
        self.pos = 0

    def fail(self, what: str):
        raise ValueError(f"cannot read the formula {self.text!r}: {what}")

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self):
        token = self.peek()
        if token is None:
            self.fail("it ends too early")
        self.pos += 1
        return token

    def formula(self):
        result = self.iff()
        if self.peek() is not None:
            self.fail(f"unexpected {self.peek()!r}")
        return result

    def iff(self):
        left = self.implies()
        while self.peek() == "<=>":
            self.take()
            left = Iff(left, self.implies())
        return left

    def implies(self):
        left = self.disjunction()
        if self.peek() == "=>":
            self.take()
            return Implies(left, self.implies())
        return left

    def disjunction(self):
        parts = [self.conjunction()]
        while self.peek() == "|":
            self.take()
            parts.append(self.conjunction())
        return parts[0] if len(parts) == 1 else Or(*parts)

    def conjunction(self):
        parts = [self.unary()]
        while self.peek() == "&":
            self.take()
            parts.append(self.unary())
        return parts[0] if len(parts) == 1 else And(*parts)

    def unary(self):
        if self.peek() == "~":
            self.take()
            return Not(self.unary())
        token = self.take()
        if token == "(":
            inner = self.iff()
            if self.take() != ")":
                self.fail("a parenthesis is not closed")
            return inner
        if _NAME.match(token):
            return Symbol(token)
        self.fail(f"expected a symbol or '(', got {token!r}")


def parse(text: str):
    """Read a formula from ASCII text, e.g. ``parse("D12 <=> (W11 | W13)")``."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"cannot read the formula {text!r}: it is empty")
    return _Parser(text).formula()


# --- helpers ---------------------------------------------------------------------------


def symbols(formula, found: set[str] | None = None) -> set[str]:
    """The names of the symbols that occur in ``formula``."""
    found = set() if found is None else found
    kind = type(formula)
    if kind is Symbol:
        found.add(formula.name)
    elif kind is Not:
        symbols(formula.operand, found)
    elif kind in (And, Or):
        for operand in formula.operands:
            symbols(operand, found)
    elif kind is Implies:
        symbols(formula.antecedent, found)
        symbols(formula.consequent, found)
    elif kind is Iff:
        symbols(formula.left, found)
        symbols(formula.right, found)
    else:
        raise TypeError(f"not a formula: {formula!r}")
    return found


def conjoin(formulas: Iterable):
    """The conjunction of ``formulas`` (the formula itself when there is only one)."""
    formulas = list(formulas)
    if not formulas:
        raise ValueError("conjoin needs at least one formula")
    return formulas[0] if len(formulas) == 1 else And(*formulas)


def _truth(formula, model) -> bool:
    kind = type(formula)
    if kind is Symbol:
        return model[formula.name]
    if kind is Not:
        return not _truth(formula.operand, model)
    if kind is And:
        return all(_truth(op, model) for op in formula.operands)
    if kind is Or:
        return any(_truth(op, model) for op in formula.operands)
    if kind is Implies:
        return not _truth(formula.antecedent, model) or _truth(formula.consequent, model)
    return _truth(formula.left, model) == _truth(formula.right, model)


def equivalent(f, g) -> bool:
    """Whether ``f`` and ``g`` have the same truth value in every model."""
    names = sorted(symbols(f) | symbols(g))
    for values in itertools.product([False, True], repeat=len(names)):
        model = dict(zip(names, values))
        if _truth(f, model) != _truth(g, model):
            return False
    return True


def random_formula(names: Sequence[str], depth: int, rng: random.Random):
    """A random formula over ``names`` with at most ``depth`` levels of connectives."""
    if depth == 0 or rng.random() < 0.25:
        return Symbol(rng.choice(list(names)))
    kind = rng.choice([Not, And, Or, Implies, Iff])
    if kind is Not:
        return Not(random_formula(names, depth - 1, rng))
    if kind in (And, Or):
        return kind(*(random_formula(names, depth - 1, rng) for _ in range(rng.randint(2, 3))))
    return kind(random_formula(names, depth - 1, rng), random_formula(names, depth - 1, rng))
