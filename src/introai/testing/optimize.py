"""Helpers for the tests of module 4."""

from __future__ import annotations

import numbers
import random
from collections.abc import Callable

from introai.trace import Trace


def evaluations(trace: Trace) -> list[tuple[tuple[int, ...], int]]:
    """The tours measured with ``tour_length`` and their lengths, in order."""
    return [(e.data["tour"], e.data["length"]) for e in trace.of_kind("evaluate")]


def is_permutation(tour: object, n: int) -> bool:
    """Whether ``tour`` is a list or tuple holding each stop 1…n exactly once."""
    if not isinstance(tour, list | tuple):
        return False
    if not all(isinstance(s, numbers.Integral) and not isinstance(s, bool) for s in tour):
        return False
    return len(tour) == n and set(tour) == set(range(1, n + 1))


def results_under_global_seeds(fn: Callable[[], object], seeds=(1, 2)) -> list:
    """Run ``fn`` once after each ``random.seed(s)``; equal results mean it ignores ``random``."""
    results = []
    for seed in seeds:
        random.seed(seed)
        results.append(fn())
    return results
