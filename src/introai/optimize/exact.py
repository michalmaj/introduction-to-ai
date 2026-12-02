"""Exact tour lengths, for checking the methods of module 4 on small orders.

``held_karp`` is dynamic programming over subsets of stops (Held and Karp, 1962):
time O(n² 2ⁿ), memory O(n 2ⁿ). In pure Python it handles about 16 stops in a
second; every extra stop roughly doubles the time.
"""

from __future__ import annotations

import itertools

from introai.optimize.picking import TourProblem


def held_karp(problem: TourProblem) -> int:
    """The length of the shortest tour."""
    n = problem.n
    d = [[problem.distance(a, b) for b in range(n + 1)] for a in range(n + 1)]
    # best[(subset, k)]: the shortest path from the dock through every stop of
    # `subset` (a bit mask over stops 1…n), ending at stop k.
    best = {(1 << (k - 1), k): d[0][k] for k in range(1, n + 1)}
    for size in range(2, n + 1):
        for subset in itertools.combinations(range(1, n + 1), size):
            bits = 0
            for k in subset:
                bits |= 1 << (k - 1)
            for k in subset:
                without = bits & ~(1 << (k - 1))
                best[(bits, k)] = min(best[(without, m)] + d[m][k] for m in subset if m != k)
    everything = (1 << n) - 1
    return min(best[(everything, k)] + d[k][0] for k in range(1, n + 1))


def brute_force(problem: TourProblem) -> int:
    """The length of the shortest tour, by trying every order (at most 8 stops)."""
    if problem.n > 8:
        raise ValueError(f"brute force handles at most 8 stops, not {problem.n}")
    return min(_length(problem, tour) for tour in itertools.permutations(range(1, problem.n + 1)))


def _length(problem: TourProblem, tour) -> int:
    stops = [0, *tour, 0]
    return sum(problem.distance(a, b) for a, b in zip(stops, stops[1:]))


def min_waiting(day) -> tuple[int, dict]:
    """The least total waiting of a valid schedule, by branch and bound (lesson 4.5).

    Backtracking over the CSP of lesson 3.4 (with arrival hours), variables with the
    fewest values first, starts ascending; a branch is cut as soon as its waiting
    reaches the best found so far. Returns (waiting, schedule).
    """
    from introai.csp.reference import delivery_csp

    csp = delivery_csp(day)
    order = sorted(csp.variables, key=lambda var: len(csp.domains[var]))
    arrival = {d.name: day.arrival(d) for d in day.deliveries}
    best: list = [None, None]

    def search(assignment: dict, so_far: int) -> None:
        if best[0] is not None and so_far >= best[0]:
            return
        if len(assignment) == len(order):
            best[0], best[1] = so_far, dict(assignment)
            return
        var = order[len(assignment)]
        for value in sorted(csp.domains[var], key=lambda v: v[1]):
            if csp.consistent(var, value, assignment):
                assignment[var] = value
                search(assignment, so_far + value[1] - arrival[var])
                del assignment[var]

    search({}, 0)
    if best[0] is None:
        raise ValueError("the day has no valid schedule")
    return best[0], {d.name: best[1][d.name] for d in day.deliveries}
