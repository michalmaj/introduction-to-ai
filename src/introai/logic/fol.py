"""First-order terms, substitutions, rules and forward chaining (lesson 5.5).

Names follow the textbook convention:

- a **variable** starts with a lower-case letter: ``x``, ``p``, ``z17``;
- a **constant** starts with an upper-case letter: ``Milk``, ``AisleA``, ``Robot1``;
- a **compound** is a name with arguments in parentheses. It is a function term, such
  as ``Mother(x)``, or an atom (a predicate applied to terms), such as
  ``Knows(John, Mother(x))``. Both are ``Compound``; the position tells which.

A **substitution** θ is a dict {``Var``: term}. It may be *triangular*: ``x`` bound to
``y`` and ``y`` to ``AisleA``. ``subst`` follows such chains to the end.

A rule file has one rule ``On(p, s) & ShelfIn(s, z) => Stored(p, z)`` or one fact
``On(Milk, ColdRoom1)`` per line; ``#`` starts a comment and blank lines are skipped.
Every variable of a rule's conclusion must appear in a premise, and facts have no
variables, so forward chaining derives only facts without variables.
"""

from __future__ import annotations

import random
import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path

from introai.logic.rules import RULES_DIR

WAREHOUSE = RULES_DIR / "warehouse_storage.txt"

_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z")


def _check(name: str, upper: bool, what: str, example: str) -> None:
    if not isinstance(name, str) or not _NAME.match(name) or name[0].isupper() != upper:
        case = "an upper-case" if upper else "a lower-case"
        raise ValueError(f"a {what} name starts with {case} letter, e.g. {example}; got {name!r}")


@dataclass(frozen=True)
class Var:
    """A variable, e.g. ``Var("x")``."""

    name: str

    def __post_init__(self) -> None:
        _check(self.name, False, "variable", "x")

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True)
class Const:
    """A constant, e.g. ``Const("Milk")``."""

    name: str

    def __post_init__(self) -> None:
        _check(self.name, True, "constant", "Milk")

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True)
class Compound:
    """A function term or an atom: ``op`` applied to the terms in ``args`` (a tuple)."""

    op: str
    args: tuple

    def __post_init__(self) -> None:
        _check(self.op, True, "predicate or function", "Knows")
        if not isinstance(self.args, tuple) or not self.args:
            raise ValueError(f"{self.op} needs a tuple of one or more arguments")

    def __str__(self) -> str:
        return f"{self.op}({', '.join(str(a) for a in self.args)})"


# --- parsing ----------------------------------------------------------------------------

_TOKEN = re.compile(r"\s*(?:([A-Za-z][A-Za-z0-9_]*)|(=>|[(),&]))")


def _tokens(text: str) -> list[str]:
    tokens, pos, text = [], 0, text.strip()
    while pos < len(text):
        match = _TOKEN.match(text, pos)
        if not match:
            raise ValueError(f"unexpected character {text[pos]!r} in {text!r}")
        tokens.append(match.group(1) or match.group(2))
        pos = match.end()
        while pos < len(text) and text[pos].isspace():
            pos += 1
    return tokens


class _Parser:
    def __init__(self, text: str) -> None:
        self.text = text
        self.tokens = _tokens(text)
        self.pos = 0

    def peek(self) -> str | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self, expected: str | None = None) -> str:
        token = self.peek()
        if token is None or (expected is not None and token != expected):
            want = f"{expected!r}" if expected else "a name"
            raise ValueError(f"expected {want} at token {self.pos + 1} of {self.text!r}")
        self.pos += 1
        return token

    def term(self):
        name = self.take()
        if not _NAME.match(name):
            raise ValueError(f"expected a name, got {name!r} in {self.text!r}")
        if self.peek() != "(":
            return Var(name) if name[0].islower() else Const(name)
        self.take("(")
        args = [self.term()]
        while self.peek() == ",":
            self.take(",")
            args.append(self.term())
        self.take(")")
        return Compound(name, tuple(args))

    def done(self) -> None:
        if self.peek() is not None:
            raise ValueError(f"unexpected {self.peek()!r} at token {self.pos + 1} of {self.text!r}")


def parse_term(text: str):
    """Read a term or an atom, e.g. ``parse_term("Knows(John, Mother(x))")``."""
    parser = _Parser(text)
    if parser.peek() is None:
        raise ValueError("empty text: write a term such as Knows(John, x)")
    term = parser.term()
    parser.done()
    return term


# --- substitutions ----------------------------------------------------------------------


def subst(theta: dict, x):
    """``x`` with every variable bound in ``theta`` replaced, following chains.

    Raises ``ValueError`` when a variable is bound, directly or through other
    variables, to a term that contains it (a unifier without the occurs check can
    produce that).
    """

    def walk(term, seen: tuple):
        if isinstance(term, Var):
            if term not in theta:
                return term
            if term in seen:
                raise ValueError(
                    f"cyclic substitution: {term} is bound to a term that contains {term}"
                )
            return walk(theta[term], seen + (term,))
        if isinstance(term, Compound):
            return Compound(term.op, tuple(walk(a, seen) for a in term.args))
        return term

    return walk(x, ())


def variables(x) -> set[Var]:
    """The variables in a term or an atom."""
    if isinstance(x, Var):
        return {x}
    if isinstance(x, Compound):
        return set().union(*(variables(a) for a in x.args))
    return set()


def has_function_symbols(atom: Compound) -> bool:
    """Whether an atom has a compound argument (a function term)."""
    return any(isinstance(a, Compound) for a in atom.args)


def rename_variables(x):
    """``x`` with its variables renamed v1, v2, … in order of first appearance."""
    names: dict[Var, Var] = {}

    def walk(term):
        if isinstance(term, Var):
            if term not in names:
                names[term] = Var(f"v{len(names) + 1}")
            return names[term]
        if isinstance(term, Compound):
            return Compound(term.op, tuple(walk(a) for a in term.args))
        return term

    return walk(x)


def same_up_to_renaming(a, b) -> bool:
    """Whether ``a`` and ``b`` differ only in the names of their variables."""
    return rename_variables(a) == rename_variables(b)


# --- rules ------------------------------------------------------------------------------


@dataclass(frozen=True)
class FolRule:
    """A definite clause: the conjunction of ``premises`` implies ``conclusion``."""

    premises: tuple
    conclusion: Compound

    def __str__(self) -> str:
        return f"{' & '.join(str(p) for p in self.premises)} => {self.conclusion}"


def _atom(term, text: str) -> Compound:
    if not isinstance(term, Compound):
        raise ValueError(f"{term} is not an atom such as Door(Dock, AisleA) in {text!r}")
    return term


def parse_fol_rule(line: str) -> FolRule:
    """Read ``A(x) & B(x, y) => C(y)``; every variable of C must appear on the left."""
    parser = _Parser(line)
    premises = [_atom(parser.term(), line)]
    while parser.peek() == "&":
        parser.take("&")
        premises.append(_atom(parser.term(), line))
    parser.take("=>")
    conclusion = _atom(parser.term(), line)
    parser.done()
    free = variables(conclusion) - set().union(*(variables(p) for p in premises))
    if free:
        names = ", ".join(sorted(v.name for v in free))
        raise ValueError(f"the conclusion of {line!r} has variables no premise binds: {names}")
    return FolRule(tuple(premises), conclusion)


def _fact(line: str) -> Compound:
    atom = _atom(parse_term(line), line)
    if variables(atom):
        raise ValueError(f"a fact has no variables, but {line!r} has one")
    return atom


def read_fol_rules(path: str | Path) -> tuple[list[FolRule], list[Compound]]:
    """The rules and the facts of a rule file, each in file order."""
    rules, facts = [], []
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if "=>" in line:
            rules.append(parse_fol_rule(line))
        else:
            facts.append(_fact(line))
    return rules, facts


def standardize_apart(rule: FolRule, suffix: str) -> FolRule:
    """The rule with every variable ``v`` renamed ``v_{suffix}``."""
    names = set().union(*(variables(p) for p in rule.premises), variables(rule.conclusion))
    theta = {v: Var(f"{v.name}_{suffix}") for v in names}
    return FolRule(tuple(subst(theta, p) for p in rule.premises), subst(theta, rule.conclusion))


def constants(rules: Iterable[FolRule], facts: Iterable[Compound]) -> set[str]:
    """The names of the constants in the rules and the facts."""
    found: set[str] = set()

    def walk(term) -> None:
        if isinstance(term, Const):
            found.add(term.name)
        elif isinstance(term, Compound):
            for a in term.args:
                walk(a)

    for rule in rules:
        for atom in (*rule.premises, rule.conclusion):
            walk(atom)
    for atom in facts:
        walk(atom)
    return found


def ground_rule_count(rules: Iterable[FolRule], names: Iterable[str]) -> int:
    """How many propositional rules the rules give with every variable set to every constant."""
    n = len(set(names))
    total = 0
    for rule in rules:
        k = len(set().union(*(variables(p) for p in rule.premises), variables(rule.conclusion)))
        total += n**k
    return total


def hall_fol_facts(rows: int, cols: int, dry: Iterable[tuple[int, int]]) -> list[Compound]:
    """``Adjacent(Cr_c, …)`` for every ordered pair of neighbouring cells, then ``Dry`` facts."""

    def cell(r: int, c: int) -> Const:
        return Const(f"C{r}_{c}")

    facts = []
    for r in range(1, rows + 1):
        for c in range(1, cols + 1):
            for dr, dc in [(-1, 0), (0, -1), (0, 1), (1, 0)]:
                if 1 <= r + dr <= rows and 1 <= c + dc <= cols:
                    facts.append(Compound("Adjacent", (cell(r, c), cell(r + dr, c + dc))))
    facts.extend(Compound("Dry", (cell(r, c),)) for r, c in dry)
    return facts


# --- forward chaining -------------------------------------------------------------------


@dataclass
class FolChain:
    """The facts known at the end, the new facts of each round, and the ``unify`` calls."""

    known: list[Compound]
    rounds: list[list[Compound]] = field(default_factory=list)
    unify_calls: int = 0


def fol_forward_chain(
    rules: list[FolRule], facts: list[Compound], unify: Callable, max_rounds: int | None = None
) -> FolChain:
    """Forward chaining for definite clauses (generalized modus ponens), in rounds.

    In each round every rule is standardized apart and its premises are matched, left
    to right, against the facts known at the start of the round, with
    ``unify(premise, fact, theta)``. The new conclusions are added at the end of the
    round. It stops after a round with nothing new, or after ``max_rounds`` rounds. A
    rule with a function symbol can produce new facts forever, so it needs
    ``max_rounds``.
    """
    for atom in facts:
        if variables(atom):
            raise ValueError(f"a fact has no variables, but {atom} has one")
    if max_rounds is None and any(
        has_function_symbols(atom) for rule in rules for atom in (*rule.premises, rule.conclusion)
    ):
        raise ValueError(
            "a rule with a function symbol can produce new facts forever; pass max_rounds"
        )
    chain = FolChain(list(dict.fromkeys(facts)))
    seen = set(chain.known)

    def counted(a, b, theta):
        chain.unify_calls += 1
        return unify(a, b, theta)

    def matches(premises: tuple, known: list, theta: dict):
        if not premises:
            yield theta
            return
        for fact in known:
            result = counted(premises[0], fact, theta)
            if result is not None:
                yield from matches(premises[1:], known, result)

    while max_rounds is None or len(chain.rounds) < max_rounds:
        known = list(chain.known)
        new: list[Compound] = []
        for k, rule in enumerate(rules, 1):
            renamed = standardize_apart(rule, f"{len(chain.rounds) + 1}_{k}")
            for theta in matches(renamed.premises, known, {}):
                fact = subst(theta, renamed.conclusion)
                if variables(fact):
                    raise ValueError(
                        f"the derived fact {fact} still has a variable: unify left it unbound"
                    )
                if fact not in seen:
                    seen.add(fact)
                    new.append(fact)
        if not new:
            break
        chain.rounds.append(new)
        chain.known.extend(new)
    return chain


# --- random terms for tests -------------------------------------------------------------


def random_term(rng: random.Random, depth: int = 2):
    """A random atom over P, Q with variables x, y, z, constants A, B and function F, G."""

    def term(d: int):
        roll = rng.random()
        if d == 0 or roll < 0.4:
            return Var(rng.choice("xyz"))
        if roll < 0.7:
            return Const(rng.choice("AB"))
        return Compound(rng.choice("FG"), (term(d - 1),))

    op = rng.choice("PQ")
    arity = 2 if op == "P" else rng.choice([2, 3])
    return Compound(op, tuple(term(depth) for _ in range(arity)))
