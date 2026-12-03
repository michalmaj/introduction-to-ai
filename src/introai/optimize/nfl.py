"""No free lunch, checked by listing every function (lesson 4.7).

A *function* here is a tuple of values, one per point: ``f[x]`` is the cost of point
``x`` (points are numbered from 0). A small domain has few enough functions to list
them all: 7 points with values 0–3 give 4⁷ = 16 384.

An *algorithm* chooses the next point to evaluate from what it has seen so far:
``algorithm(n, seen) -> point``, where ``seen`` lists ``(point, value)`` pairs in
order. It must never repeat a point. Its performance on one function is the lowest
value it has seen after ``m`` evaluations (we minimise).

Wolpert and Macready (1997): averaged over *all* functions, every such algorithm has
the same performance. Schumacher, Vose and Whitley (2001): the same holds for a set of
functions exactly when the set is closed under permutation of the points.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable, Sequence
from fractions import Fraction

Function = tuple[int, ...]
Algorithm = Callable[[int, list[tuple[int, int]]], int]


def all_functions(n: int, k: int) -> list[Function]:
    """Every function from ``n`` points to the values 0 … k−1, in lexicographic order."""
    return list(itertools.product(range(k), repeat=n))


def probes(algorithm: Algorithm, f: Function, m: int) -> list[int]:
    """The first ``m`` points ``algorithm`` evaluates on ``f``."""
    seen: list[tuple[int, int]] = []
    for _ in range(m):
        x = algorithm(len(f), list(seen))
        if not 0 <= x < len(f):
            raise ValueError(f"the algorithm chose point {x!r}, outside 0 … {len(f) - 1}")
        if any(x == p for p, _ in seen):
            raise ValueError(f"the algorithm would repeat point {x}")
        seen.append((x, f[x]))
    return [p for p, _ in seen]


def best_after(algorithm: Algorithm, f: Function, m: int) -> int:
    """The lowest value ``algorithm`` has seen on ``f`` after ``m`` evaluations."""
    return min(f[x] for x in probes(algorithm, f, m))


def mean_best(algorithm: Algorithm, functions: Sequence[Function], m: int) -> Fraction:
    """The average of :func:`best_after` over ``functions``, as an exact fraction."""
    return Fraction(sum(best_after(algorithm, f, m) for f in functions), len(functions))


def left_to_right(n: int, seen: list[tuple[int, int]]) -> int:
    """Points 0, 1, 2, … in order."""
    return len(seen)


def fixed_order(order: Sequence[int]) -> Algorithm:
    """An algorithm that evaluates the points in the given order, whatever it sees."""
    order = list(order)

    def algorithm(n: int, seen: list[tuple[int, int]]) -> int:
        return order[len(seen)]

    return algorithm


def local_search(n: int, seen: list[tuple[int, int]]) -> int:
    """Start in the middle; then an unvisited neighbour of the best point so far.

    Ties between points of equal value go to the lower point, and the left neighbour
    comes before the right one. When the good points have no unvisited neighbours
    left, the leftmost unvisited point.
    """
    if not seen:
        return n // 2
    visited = {p for p, _ in seen}
    for p, _ in sorted(seen, key=lambda pv: (pv[1], pv[0])):
        for q in (p - 1, p + 1):
            if 0 <= q < n and q not in visited:
                return q
    return min(set(range(n)) - visited)


def is_smooth(f: Function) -> bool:
    """Neighbouring points differ by at most 1."""
    return all(abs(a - b) <= 1 for a, b in zip(f, f[1:]))


def is_increasing(f: Function) -> bool:
    """Values never go down from left to right."""
    return all(a <= b for a, b in zip(f, f[1:]))


def is_decreasing(f: Function) -> bool:
    """Values never go up from left to right."""
    return all(a >= b for a, b in zip(f, f[1:]))


def has_single_zero(f: Function) -> bool:
    """Exactly one point has value 0 (a needle in a haystack)."""
    return f.count(0) == 1


def is_closed_under_permutation(functions: Sequence[Function]) -> bool:
    """Every reordering of the points of a member is a member too."""
    members = set(functions)
    return all(set(itertools.permutations(f)) <= members for f in members)
