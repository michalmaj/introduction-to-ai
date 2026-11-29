"""Constraint satisfaction problems in the standard notation: (X, D, C).

A CSP has variables X, a domain of values for each variable, and binary
constraints. A constraint ⟨scope, relation⟩ names two variables and says which
pairs of their values may go together. A rule about one variable (a unary
constraint) is applied by narrowing that variable's domain, and a global rule
such as "all different" is written as one constraint per pair.

    csp = CSP(
        ["X", "Y"],
        {"X": (1, 2, 3), "Y": (1, 2, 3)},
        [Constraint(("X", "Y"), lambda x, y: x < y, "X < Y")],
    )
    csp.satisfies("X", 1, "Y", 2)   # True, and one "check" event

An assignment is a ``dict`` from variable to value. Every pair the search tests
goes through :meth:`CSP.satisfies`, which emits a ``"check"`` event: that is how
the tests and the notebooks count the work a search does.
"""

from __future__ import annotations

from collections.abc import Callable, Hashable, Iterable, Iterator, Mapping
from dataclasses import dataclass
from typing import Any

from introai.trace import emit

Variable = Hashable
Value = Hashable


@dataclass(frozen=True)
class Constraint:
    """A binary constraint: ``relation(value of scope[0], value of scope[1])`` must hold."""

    scope: tuple[Variable, Variable]
    relation: Callable[[Any, Any], bool]
    name: str = ""


class ReadOnlyDomains(Mapping):
    """The domains of a CSP: a mapping you can read and copy, but not change."""

    def __init__(self, domains: dict[Variable, tuple]):
        self._domains = domains

    def __getitem__(self, var: Variable) -> tuple:
        return self._domains[var]

    def __iter__(self) -> Iterator[Variable]:
        return iter(self._domains)

    def __len__(self) -> int:
        return len(self._domains)

    def copy(self) -> dict:
        """A plain, writable ``dict`` with the same domains."""
        return dict(self._domains)

    def __setitem__(self, var, values):
        raise TypeError("csp.domains is read-only: copy it with dict(csp.domains)")

    def __delitem__(self, var):
        raise TypeError("csp.domains is read-only: copy it with dict(csp.domains)")

    def __repr__(self) -> str:
        return f"ReadOnlyDomains({self._domains!r})"


class CSP:
    """Variables, their domains and binary constraints between them."""

    def __init__(
        self,
        variables: Iterable[Variable],
        domains: Mapping[Variable, Iterable[Value]],
        constraints: Iterable[Constraint],
    ):
        self.variables: tuple = tuple(variables)
        known = set()
        for var in self.variables:
            if var in known:
                raise ValueError(f"variable {var!r} appears more than once")
            known.add(var)
        for var in self.variables:
            if var not in domains:
                raise ValueError(f"variable {var!r} has no domain")
        for var in domains:
            if var not in known:
                raise ValueError(f"{var!r} has a domain but is not a variable of the CSP")

        checked: dict[Variable, tuple] = {}
        for var in self.variables:
            values = tuple(domains[var])
            for value in values:
                try:
                    hash(value)
                except TypeError:
                    raise TypeError(
                        f"the domain of {var!r} contains {value!r}, which cannot be used as "
                        "a value because it is not hashable: use tuples such as ('R1', 6) "
                        "instead of lists"
                    ) from None
            checked[var] = values
        self.domains = ReadOnlyDomains(checked)

        self.constraints: tuple[Constraint, ...] = tuple(constraints)
        self._between: dict[tuple, list[Callable[[Any, Any], bool]]] = {}
        neighbours: dict[Variable, set] = {var: set() for var in self.variables}
        for constraint in self.constraints:
            if not isinstance(constraint, Constraint):
                raise TypeError(
                    f"constraints must be Constraint objects, got {constraint!r}; write "
                    "Constraint((x, y), relation, name)"
                )
            scope = constraint.scope
            if (
                not isinstance(scope, tuple)
                or len(scope) != 2
                or scope[0] == scope[1]
                or scope[0] not in known
                or scope[1] not in known
            ):
                raise ValueError(
                    f"a constraint's scope must be two different variables of the CSP, got "
                    f"{scope!r}. A rule about one variable (a unary constraint) does not "
                    "need a constraint: narrow that variable's domain instead."
                )
            x, y = scope
            relation = constraint.relation
            self._between.setdefault((x, y), []).append(relation)
            self._between.setdefault((y, x), []).append(
                lambda vy, vx, relation=relation: relation(vx, vy)
            )
            neighbours[x].add(y)
            neighbours[y].add(x)
        order = {var: i for i, var in enumerate(self.variables)}
        self._neighbours = {
            var: tuple(sorted(neighbours[var], key=order.__getitem__)) for var in self.variables
        }

    def neighbours(self, var: Variable) -> tuple:
        """The variables that share a constraint with ``var``, in ``variables`` order."""
        return self._neighbours[var]

    def satisfies(self, x: Variable, vx: Value, y: Variable, vy: Value) -> bool:
        """Whether ``x = vx`` and ``y = vy`` together break no constraint (one check)."""
        emit("check")
        for relation in self._between.get((x, y), ()):
            if not relation(vx, vy):
                return False
        return True

    def consistent(self, var: Variable, value: Value, assignment: Mapping) -> bool:
        """Whether ``var = value`` agrees with every assigned neighbour of ``var``."""
        for other in self._neighbours[var]:
            if other in assignment and not self.satisfies(var, value, other, assignment[other]):
                return False
        return True

    def violated(self, assignment: Mapping) -> list[Constraint]:
        """The constraints whose two variables are assigned and whose relation fails."""
        return [
            c
            for c in self.constraints
            if c.scope[0] in assignment
            and c.scope[1] in assignment
            and not c.relation(assignment[c.scope[0]], assignment[c.scope[1]])
        ]

    def is_solution(self, assignment: Mapping) -> bool:
        """Whether ``assignment`` is complete, uses domain values and breaks no constraint."""
        if set(assignment) != set(self.variables):
            return False
        if any(assignment[var] not in self.domains[var] for var in self.variables):
            return False
        return not self.violated(assignment)

    def __repr__(self) -> str:
        return f"CSP({len(self.variables)} variables, {len(self.constraints)} constraints)"
