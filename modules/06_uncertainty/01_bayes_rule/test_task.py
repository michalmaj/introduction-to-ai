"""Self-check for lesson 6.1: conditional probability and Bayes' rule.

Run from the repository root:

    uv run pytest modules/06_uncertainty/01_bayes_rule

Part A answers are compared with the course's numbers, within ±0.002. Part B is
compared with the course's reference on hand-made sensors with two and three
hypotheses, and checked for properties every correct implementation has: a posterior
sums to 1, readings can come in any order, and inputs are not changed.
"""

import copy
import itertools

import pytest

from introai.probability.examples import PROBABILITY_EXAMPLES
from introai.probability.reference import normalize as course_normalize
from introai.probability.reference import posterior as course_posterior
from introai.probability.reference import update_all as course_update_all
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 200_000  # lines executed in task.py during one call
TOLERANCE = 1e-9

FAULT_SENSOR = {
    "fault": {"alarm": 0.95, "silence": 0.05},
    "healthy": {"alarm": 0.05, "silence": 0.95},
}
SYMMETRIC = {
    "fault": {"alarm": 0.9, "silence": 0.1},
    "healthy": {"alarm": 0.1, "silence": 0.9},
}
SLOW_ROBOT = {  # three causes of a slow robot; "hot" is a reading of the motor sensor
    "battery": {"hot": 0.1, "cool": 0.9},
    "charger": {"hot": 0.2, "cool": 0.8},
    "motor": {"hot": 0.7, "cool": 0.3},
}
SLOW_PRIOR = {"battery": 0.5, "charger": 0.3, "motor": 0.2}
NEVER_HOT = {  # a sensor that never reads "hot" when the battery is the cause
    "battery": {"hot": 0.0, "cool": 1.0},
    "charger": {"hot": 0.2, "cool": 0.8},
    "motor": {"hot": 0.7, "cool": 0.3},
}


def run(impl, name, *args):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except KeyError as error:
        failure = (
            f"{name} looked up the key {error}, which is not there. A distribution has one key "
            "per hypothesis; a likelihood maps each hypothesis to {reading: probability}."
        )
    except RecursionError:
        failure = f"{name} recursed too deeply. Does every recursive call get fewer readings?"
    except ZeroDivisionError:
        failure = (
            f"{name} divided by zero on an ordinary case: the values to normalize sum to more "
            "than 0 here. Divide by their sum."
        )
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). Is "
            "there a loop that never ends, or a loop over far more cases than it needs?"
        )
    pytest.fail(failure, pytrace=False)


def checked(got, call, expected):
    """Fail with a hint unless got is a dict with the expected keys and numeric values."""
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the dict?", pytrace=False)
    if not isinstance(got, dict):
        pytest.fail(
            f"{call} returned {got!r}: it must return a dict {{hypothesis: probability}}",
            pytrace=False,
        )
    if set(got) != set(expected):
        pytest.fail(
            f"{call} returned the keys {sorted(map(repr, got))}; expected the keys "
            f"{sorted(map(repr, expected))}, one per hypothesis",
            pytrace=False,
        )
    bad = [k for k, v in got.items() if isinstance(v, bool) or not isinstance(v, int | float)]
    if bad:
        pytest.fail(f"{call} returned {got!r}: every value must be a number", pytrace=False)
    return got


def same(got, expected):
    return all(abs(got[k] - expected[k]) <= TOLERANCE for k in expected)


def rounded(dist, other=None):
    """The dict with 4 decimal places, or in full when that would hide a difference."""
    short = {k: round(v, 4) for k, v in dist.items()}
    if other is not None and short == {k: round(v, 4) for k, v in other.items()}:
        return dict(dist)
    return short


# --- Part A -----------------------------------------------------------------------------


def number(impl, name):
    value = getattr(impl, name)
    if value is None:
        pytest.fail(f"Part A: fill in {name}", pytrace=False)
    if isinstance(value, bool) or not isinstance(value, int | float):
        pytest.fail(f"Part A: {name} is a number such as 0.5", pytrace=False)
    if not 0 <= value <= 1:
        pytest.fail(f"Part A: {name} is a probability, so it lies between 0 and 1",
                    pytrace=False)  # fmt: skip
    return value


def part_a(impl, expected: dict, hint: str):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    given = {name: number(impl, name) for name in expected}
    wrong = sum(abs(given[n] - expected[n]) > 0.002 for n in expected)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the {len(expected)} values are not right yet. {hint}",
            pytrace=False,
        )


def test_part_a_joint_table(impl):
    t = PROBABILITY_EXAMPLES["joint_exercise"]().table
    p_water = t[(True, True)] + t[(True, False)]
    p_reading = t[(True, True)] + t[(False, True)]
    part_a(
        impl,
        {
            "P_WATER": p_water,
            "P_READING": p_reading,
            "P_WATER_GIVEN_READING": t[(True, True)] / p_reading,
            "P_WATER_GIVEN_NO_READING": t[(True, False)] / (1 - p_reading),
        },
        "A marginal sums a row or a column of the table; a conditional probability "
        "divides one cell by the sum of its column.",
    )


def test_part_a_alarms(impl):
    ex = PROBABILITY_EXAMPLES["alarm_exercise"]()
    after = [
        course_update_all(ex.prior, ex.likelihood, readings)["fault"]
        for readings in (["alarm"], ["alarm", "alarm"], ["alarm", "silence"])
    ]
    part_a(
        impl,
        dict(zip(["AFTER_ONE_ALARM", "AFTER_TWO_ALARMS", "AFTER_ALARM_AND_SILENCE"], after)),
        "Multiply each prior by the probability of the reading, normalize, and use the "
        "result as the prior for the next reading. A silence is a reading too.",
    )


# --- Part B: normalize -------------------------------------------------------------------


def test_normalize_examples(impl):
    cases = [
        ({"a": 1, "b": 3}, "two values"),
        ({"x": 0.2, "y": 0.1, "z": 0.1}, "three values"),
        ({"a": 0.0, "b": 2.0, "c": 6.0}, "a zero stays zero"),
        ({"fault": 0.3, "healthy": 0.7}, "an already normalized distribution"),
        ({True: 3, False: 1}, "keys that are not strings"),
        ({"only": 0.25}, "a single value"),
        ({"a": 1, "b": 2}, "thirds: no rounding"),
        ({"x": 1, "y": 1, "z": 1}, "equal values"),
    ]
    for dist, what in cases:
        call = f"normalize({dist!r})"
        got = checked(run(impl, "normalize", dict(dist)), call, dist)
        expected = course_normalize(dist)
        if not same(got, expected):
            total = sum(got.values())
            if abs(total - 1) > TOLERANCE:
                why = f"The values sum to {total:.4g}, not 1: divide each value by the sum."
            elif all(abs(got[k] - expected[k]) < 1e-4 for k in expected):
                why = "The values are close but not exact: do not round them."
            else:
                why = "Each value must keep its proportion to the others."
            pytest.fail(
                f"{call} ({what}) returned {rounded(got, expected)}, expected "
                f"{rounded(expected, got)}. {why}",
                pytrace=False,
            )


def test_normalize_rejects_all_zeros(impl):
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = impl.normalize({"a": 0.0, "b": 0.0})
        failure = (
            f"normalize({{'a': 0.0, 'b': 0.0}}) returned {got!r}. When every value is 0 there "
            "is no distribution to return: raise a ValueError (or let the division by zero "
            "raise ZeroDivisionError)."
        )
    except (ValueError, ZeroDivisionError):
        return
    except NotImplementedError as error:
        failure = str(error)
    except StepBudgetExceeded:
        failure = (
            f"normalize ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). "
            "Is there a loop that never ends, or a loop over far more cases than it needs?"
        )
    pytest.fail(failure, pytrace=False)


def test_normalize_does_not_change_its_input(impl):
    dist = {"a": 1.0, "b": 3.0}
    run(impl, "normalize", dist)
    if dist != {"a": 1.0, "b": 3.0}:
        pytest.fail(
            f"normalize changed the dict it was given into {dist}. Build and return a new "
            "dict: the caller may still need the old values.",
            pytrace=False,
        )


# --- Part B: posterior -------------------------------------------------------------------

NORMALIZE_PROBES = [{"a": 1, "b": 3}, {"a": 0.0, "b": 0.2, "c": 0.6}, {"a": 1, "b": 2}]


def normalize_first(impl, user):
    """Point at normalize when it is wrong, instead of blaming the function that uses it."""
    for dist in NORMALIZE_PROBES:
        got = checked(run(impl, "normalize", dict(dist)), f"normalize({dist!r})", dist)
        if not same(got, course_normalize(dist)):
            pytest.fail(
                f"{user} uses your normalize, and normalize({dist!r}) is wrong. Fix normalize "
                "first (test_normalize_examples).",
                pytrace=False,
            )


def check_posterior(impl, prior, likelihood, observation, what):
    call = f"posterior({prior!r}, …, {observation!r})"
    kept_prior, kept_likelihood = copy.deepcopy(prior), copy.deepcopy(likelihood)
    got = checked(run(impl, "posterior", prior, likelihood, observation), call, prior)
    if prior != kept_prior or likelihood != kept_likelihood:
        pytest.fail(f"{call} changed the prior or the likelihood passed to it", pytrace=False)
    expected = course_posterior(prior, likelihood, observation)
    if same(got, expected):
        return
    if abs(sum(got.values()) - 1) > TOLERANCE:
        why = "The result does not sum to 1: normalize the products."
    elif same(got, course_normalize({h: likelihood[h][observation] for h in prior})):
        why = "This is the normalized likelihood alone: multiply by the prior first."
    else:
        why = "Multiply each prior probability by P(observation | hypothesis), then normalize."
    pytest.fail(
        f"{call} ({what}) returned {rounded(got, expected)}, expected "
        f"{rounded(expected, got)}. {why}",
        pytrace=False,
    )


def test_posterior_examples(impl):
    normalize_first(impl, "posterior")
    check_posterior(impl, {"fault": 0.01, "healthy": 0.99}, FAULT_SENSOR, "alarm",
                    "a rare fault: most alarms are false")  # fmt: skip
    check_posterior(impl, {"fault": 0.01, "healthy": 0.99}, FAULT_SENSOR, "silence",
                    "a silence")  # fmt: skip
    check_posterior(impl, dict(SLOW_PRIOR), SLOW_ROBOT, "hot", "three hypotheses")
    equal = {h: {"x": 0.4, "y": 0.6} for h in SLOW_PRIOR}
    check_posterior(impl, dict(SLOW_PRIOR), equal, "x",
                    "a reading equally likely under every hypothesis changes nothing")  # fmt: skip
    check_posterior(impl, {"battery": 0.0, "charger": 0.5, "motor": 0.5}, SLOW_ROBOT, "hot",
                    "a hypothesis with prior 0 stays at 0")  # fmt: skip
    check_posterior(impl, {True: 0.2, False: 0.8},
                    {True: {"wet": 0.9}, False: {"wet": 0.3}}, "wet",
                    "hypotheses True and False")  # fmt: skip


def test_impossible_observation_raises(impl):
    normalize_first(impl, "posterior")
    prior = {"battery": 0.5, "charger": 0.5}
    never = {"battery": {"smoke": 0.0, "none": 1.0}, "charger": {"smoke": 0.0, "none": 1.0}}
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = impl.posterior(prior, never, "smoke")
        failure = (
            f"posterior returned {got!r} for a reading that no hypothesis can produce. "
            "Every product is 0, so there is nothing to normalize: normalize must raise."
        )
    except (ValueError, ZeroDivisionError):
        return
    except NotImplementedError as error:
        failure = str(error)
    except StepBudgetExceeded:
        failure = (
            f"posterior ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). "
            "Is there a loop that never ends, or a loop over far more cases than it needs?"
        )
    pytest.fail(failure, pytrace=False)


# --- Part B: update_all ------------------------------------------------------------------


def test_update_all_does_not_change_its_input(impl):
    prior = {"fault": 0.01, "healthy": 0.99}
    run(impl, "update_all", prior, FAULT_SENSOR, ["alarm", "alarm"])
    if prior != {"fault": 0.01, "healthy": 0.99}:
        pytest.fail(
            f"update_all changed the prior it was given into {rounded(prior)}. Start from a "
            "copy, belief = dict(prior): the caller may still need the prior.",
            pytrace=False,
        )


POSTERIOR_PROBES = [
    ({"fault": 0.01, "healthy": 0.99}, FAULT_SENSOR, "alarm"),
    (SLOW_PRIOR, SLOW_ROBOT, "hot"),
]


def posterior_first(impl, user):
    """Point at posterior (and normalize) when they are wrong, instead of blaming user."""
    normalize_first(impl, user)
    for prior, likelihood, observation in POSTERIOR_PROBES:
        got = checked(run(impl, "posterior", dict(prior), likelihood, observation),
                      "posterior", prior)  # fmt: skip
        if not same(got, course_posterior(prior, likelihood, observation)):
            pytest.fail(
                f"{user} applies Bayes' rule reading by reading, and your posterior is wrong. "
                "Fix posterior first (test_posterior_examples).",
                pytrace=False,
            )


def check_update(impl, prior, likelihood, observations, what):
    call = f"update_all({prior!r}, …, {observations!r})"
    expected = course_update_all(prior, likelihood, observations)
    got = checked(run(impl, "update_all", dict(prior), likelihood, list(observations)), call,
                  prior)  # fmt: skip
    if same(got, expected):
        return got
    one = course_update_all(prior, likelihood, observations[-1:])
    if len(observations) > 1 and same(got, one):
        why = (
            "This is the result of the last reading alone: start each reading from the "
            "posterior of the one before, not from the prior."
        )
    else:
        why = "Apply Bayes' rule once per reading, each time starting from the last result."
    pytest.fail(
        f"{call} ({what}) returned {rounded(got, expected)}, expected "
        f"{rounded(expected, got)}. {why}",
        pytrace=False,
    )


def test_update_all_examples(impl):
    posterior_first(impl, "update_all")
    rare = {"fault": 0.01, "healthy": 0.99}
    check_update(impl, rare, FAULT_SENSOR, ["alarm", "alarm"], "two alarms")
    check_update(impl, rare, FAULT_SENSOR, ["alarm", "alarm", "alarm"], "three alarms")
    check_update(impl, {"fault": 0.3, "healthy": 0.7}, SYMMETRIC, ["alarm", "silence"],
                 "an alarm and then a silence")  # fmt: skip
    check_update(impl, dict(SLOW_PRIOR), SLOW_ROBOT, [], "no readings: the prior")
    check_update(impl, dict(SLOW_PRIOR), NEVER_HOT, ["hot", "cool"],
                 "a reading that rules out one hypothesis")  # fmt: skip
    readings = ["alarm", "alarm", "silence", "alarm"]
    for order in sorted(set(itertools.permutations(readings))):
        check_update(impl, rare, FAULT_SENSOR, list(order), "the order must not matter")


def test_update_all_matches_posterior_step_by_step(impl):
    posterior_first(impl, "update_all")
    for readings in (["hot"], ["hot", "cool"], ["cool", "hot", "hot", "cool", "hot"]):
        belief = dict(SLOW_PRIOR)
        for reading in readings:
            belief = run(impl, "posterior", belief, SLOW_ROBOT, reading)
        call = f"update_all(…, {readings!r})"
        got = checked(run(impl, "update_all", dict(SLOW_PRIOR), SLOW_ROBOT, readings), call,
                      SLOW_PRIOR)  # fmt: skip
        if not same(got, belief):
            pytest.fail(
                f"{call} returned {rounded(got)}, but your posterior applied reading by "
                f"reading gives {rounded(belief)}",
                pytrace=False,
            )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
