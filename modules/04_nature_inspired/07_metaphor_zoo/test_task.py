"""Self-check for lesson 4.7: a critical look at the metaphor zoo.

Run from the repository root:

    uv run pytest modules/04_nature_inspired/07_metaphor_zoo

The tests check Part A. To keep you thinking, a wrong answer only reports how many of
its entries are wrong, not which ones.
"""

import numbers

import pytest

from introai.optimize.examples import OPTIMIZE_EXAMPLES
from introai.optimize.metaphor import FHO_AS_PSO, KAPPA
from introai.optimize.nfl import best_after, fixed_order, mean_best

TOLERANCE = 0.005
SYMBOLS = {"x", "v", "p", "g", "w", "c1", "c2", "r1", "r2"}


def expected():
    ex = OPTIMIZE_EXAMPLES["nfl_exercise"]()
    left, jump = (fixed_order(ex.algorithms[name]) for name in ("left", "jump"))
    return {
        "BEST_LEFT": [best_after(left, f, ex.m) for f in ex.functions],
        "BEST_JUMP": [best_after(jump, f, ex.m) for f in ex.functions],
        "MEANS_ALL": [float(mean_best(a, ex.functions, ex.m)) for a in (left, jump)],
        "MEANS_DECREASING": [float(mean_best(a, ex.members(), ex.m)) for a in (left, jump)],
    }


def numbers_of(impl, name, length):
    # pytrace=False everywhere: no traceback, so pytest cannot print the answers.
    given = getattr(impl, name)
    if not isinstance(given, list | tuple) or len(given) != length:
        pytest.fail(f"Part A: {name} must be a list of {length} numbers", pytrace=False)
    if any(g is None for g in given):
        pytest.fail(f"Part A: fill in every number of {name}", pytrace=False)
    if not all(isinstance(g, numbers.Real) and not isinstance(g, bool) for g in given):
        pytest.fail(f"Part A: {name} must hold numbers", pytrace=False)
    return given


def check(impl, name, length, hint):
    given = numbers_of(impl, name, length)
    wrong = sum(abs(g - e) > TOLERANCE for g, e in zip(given, expected()[name]))
    if wrong:
        entries = "entry is" if wrong == 1 else "entries are"
        pytest.fail(
            f"Part A: {wrong} of the {length} {entries} in {name} not right yet. {hint}",
            pytrace=False,
        )


BEST_HINT = (
    "For each function look up the values at the two points the algorithm evaluates and "
    "keep the lower one. The functions go in the order 000, 001, …, 111, as f(1) f(2) f(3)."
)


def test_part_a_best_left(impl):
    check(impl, "BEST_LEFT", 8, BEST_HINT)


def test_part_a_best_jump(impl):
    check(impl, "BEST_JUMP", 8, BEST_HINT)


def test_part_a_means_all(impl):
    check(impl, "MEANS_ALL", 2, "Average each algorithm's best values over all 8 functions.")


def test_part_a_means_decreasing(impl):
    check(
        impl,
        "MEANS_DECREASING",
        2,
        "A function is non-increasing when its values never go up from left to right: "
        "f(1) ≥ f(2) ≥ f(3). Average only over those functions.",
    )


def test_part_a_mapping(impl):
    given = impl.FHO_AS_PSO
    if not isinstance(given, dict) or set(given) != set(FHO_AS_PSO):
        pytest.fail(
            "Part A: FHO_AS_PSO must stay a dictionary with the keys from task.py", pytrace=False
        )
    empty = [term for term, symbol in given.items() if symbol is None]
    if empty:
        pytest.fail(f"Part A: fill in FHO_AS_PSO for {', '.join(empty)}", pytrace=False)
    unknown = {term: s for term, s in given.items() if s not in SYMBOLS}
    if unknown:
        term, symbol = next(iter(unknown.items()))
        pytest.fail(
            f"Part A: {symbol!r} (for {term}) is not one of {', '.join(sorted(SYMBOLS))}",
            pytrace=False,
        )
    wrong = sum(given[term] != FHO_AS_PSO[term] for term in FHO_AS_PSO)
    if wrong:
        entries = "entry is" if wrong == 1 else "entries are"
        pytest.fail(
            f"Part A: {wrong} of the {len(FHO_AS_PSO)} {entries} in FHO_AS_PSO not right yet. "
            "Put FHO's momentum rule next to PSO's velocity rule and match them term by term.",
            pytrace=False,
        )


def test_part_a_two_kappa(impl):
    given = impl.TWO_KAPPA
    if given is None:
        pytest.fail("Part A: fill in TWO_KAPPA", pytrace=False)
    if not isinstance(given, numbers.Real) or isinstance(given, bool):
        pytest.fail("Part A: TWO_KAPPA must be a number", pytrace=False)
    if abs(given - 2 * KAPPA) > TOLERANCE:
        pytest.fail(
            "Part A: TWO_KAPPA is not right yet. Which number multiplies each mood in FHO's "
            "momentum rule?",
            pytrace=False,
        )
