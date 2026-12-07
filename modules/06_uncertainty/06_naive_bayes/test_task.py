"""Self-check for lesson 6.6: the naive Bayes classifier.

Run from the repository root:

    uv run pytest modules/06_uncertainty/06_naive_bayes

Part A answers are compared with the course's numbers, within ±0.002, and labels
exactly. Part B is compared with the course's reference on hand-made robots and on the
robot repair data, and checked for properties every correct implementation has: smoothed
probabilities are never 0 or 1, a posterior sums to 1, logarithms keep hundreds of
symptoms from underflowing, ties go to the first label, and inputs are not changed.
"""

import copy
import math

import pytest

from introai.probability.examples import PROBABILITY_EXAMPLES
from introai.probability.reference import class_posterior as course_posterior
from introai.probability.reference import classify as course_classify
from introai.probability.reference import train as course_train
from introai.probability.robots import repairs_test, repairs_train
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 200_000  # lines executed in task.py during one call
TOLERANCE = 1e-9


def rows(*items):
    """(label, noisy, drifts) triples as examples."""
    return [({"noisy": a, "drifts": b}, label) for label, a, b in items]


ROBOTS = rows(
    ("wait", False, False),
    ("replace_wheel", True, True),
    ("clean_sensor", False, True),
    ("wait", False, False),
    ("replace_wheel", True, False),
    ("wait", True, False),
    ("clean_sensor", False, True),
    ("wait", False, False),
    ("replace_wheel", True, True),
    ("wait", False, True),
    ("clean_sensor", False, False),
    ("wait", False, False),
    ("replace_wheel", True, False),
)
QUERIES = [
    {"noisy": True, "drifts": True},
    {"noisy": False, "drifts": True},
    {"noisy": False, "drifts": False},
    {"noisy": True, "drifts": False},
]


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
            f"{name} looked up the key {error}, which is not there. Priors map labels to "
            "probabilities; likelihoods map each label to {symptom: P(True | label)}."
        )
    except ValueError as error:
        failure = (
            f"{name} raised ValueError ({error}) on an ordinary case. If it came from "
            "math.log, a factor was 0: check for 0 first (that label is impossible)."
        )
    except ZeroDivisionError:
        failure = f"{name} divided by zero on an ordinary case: the values to divide by are > 0."
    except RecursionError:
        failure = f"{name} recursed too deeply. A loop over the examples is all it needs."
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). Is "
            "there a loop that never ends, or a loop over far more cases than it needs?"
        )
    pytest.fail(failure, pytrace=False)


def checked_dict(got, call, keys, what):
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return {what}?", pytrace=False)
    if not isinstance(got, dict):
        pytest.fail(f"{call} returned {got!r}: {what} is a dict", pytrace=False)
    if set(got) != set(keys):
        pytest.fail(
            f"{call} returned the keys {sorted(map(str, got))}; expected the keys "
            f"{sorted(map(str, keys))}",
            pytrace=False,
        )
    return got


def same(got, expected):
    return all(abs(got[k] - expected[k]) <= TOLERANCE for k in expected)


def rounded(dist, other=None):
    """The dict with 4 decimal places, or in full when that would hide a difference."""
    short = {k: round(v, 4) for k, v in dist.items()}
    if other is not None and short == {k: round(v, 4) for k, v in other.items()}:
        return dict(dist)
    return short


def trained(impl, examples, alpha):
    call = f"train(…, alpha={alpha})"
    got = run(impl, "train", copy.deepcopy(examples), alpha)
    if not isinstance(got, tuple) or len(got) != 2:
        pytest.fail(f"{call} returned {got!r}: return the pair (priors, likelihoods)",
                    pytrace=False)  # fmt: skip
    labels = list(dict.fromkeys(label for _, label in examples))
    priors = checked_dict(got[0], call, labels, "priors")
    likelihoods = checked_dict(got[1], call, labels, "likelihoods")
    return priors, likelihoods


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    ex = PROBABILITY_EXAMPLES["nb_exercise"]()
    priors, likelihoods = course_train(ex.examples)
    numbers = {
        "PRIOR_WAIT": priors["wait"],
        "P_LIGHT_GIVEN_BATTERY": likelihoods["replace_battery"]["light"],
        "P_HOT_GIVEN_WAIT": likelihoods["wait"]["hot"],
    }
    labels = {
        "FIRST": course_classify(priors, likelihoods, ex.queries[0]),
        "SECOND": course_classify(priors, likelihoods, ex.queries[1]),
    }
    wrong = 0
    for name, expected in numbers.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int | float) or not 0 <= value <= 1:
            pytest.fail(f"Part A: {name} is a probability such as 0.125", pytrace=False)
        wrong += abs(value - expected) > 0.002
    for name, expected in labels.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if value not in priors:
            pytest.fail(f"Part A: {name} is one of the labels {sorted(priors)}", pytrace=False)
        wrong += value != expected
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 5 answers are not right yet. Count the robots of each "
            "label, add 1 to the count of robots with the symptom and 2 to the count of the "
            "label; an absent symptom contributes 1 − P(symptom | label).",
            pytrace=False,
        )


# --- Part B: train -----------------------------------------------------------------------


def check_train(impl, examples, alpha, what):
    priors, likelihoods = trained(impl, examples, alpha)
    expected_priors, expected = course_train(examples, alpha)
    if list(priors) != list(expected_priors):
        pytest.fail(
            f"train ({what}) returned the labels in the order {list(priors)}; expected "
            f"{list(expected_priors)}, the order of their first appearance in the examples",
            pytrace=False,
        )
    if not same(priors, expected_priors):
        pytest.fail(
            f"train ({what}) returned the priors {rounded(priors, expected_priors)}, expected "
            f"{rounded(expected_priors, priors)}: P(label) is the share of examples with "
            "that label",
            pytrace=False,
        )
    for label in expected:
        got = checked_dict(likelihoods[label], f"train ({what})", expected[label],
                           f"likelihoods[{label!r}]")  # fmt: skip
        if same(got, expected[label]):
            continue
        n = sum(1 for _, lab in examples if lab == label)
        hits = {s: sum(1 for sym, lab in examples if lab == label and sym[s]) for s in got}
        if all(abs(got[s] - (hits[s] + alpha) / (n + alpha)) <= TOLERANCE for s in got):
            why = "Add alpha on top, but 2 · alpha below: one alpha for True, one for False."
        elif all(abs(got[s] - hits[s] / n) <= TOLERANCE for s in got):
            why = "These are plain shares: add alpha on top and 2 · alpha below (smoothing)."
        else:
            why = (
                "P(symptom | label) = (examples of the label with the symptom True + alpha) / "
                "(examples of the label + 2 · alpha)."
            )
        pytest.fail(
            f"train ({what}) returned the likelihoods of {label!r} "
            f"{rounded(got, expected[label])}, expected {rounded(expected[label], got)}. {why}",
            pytrace=False,
        )


def test_train_examples(impl):
    check_train(impl, ROBOTS, 1.0, "thirteen robots, alpha = 1")
    check_train(impl, ROBOTS, 2.0, "the same robots, alpha = 2")
    check_train(impl, ROBOTS, 0.0, "the same robots, alpha = 0: plain shares")
    check_train(impl, ROBOTS[:5], 1.0, "the first five robots")
    same_label = rows(("wait", True, False), ("wait", False, False), ("wait", False, True))
    check_train(impl, same_label, 1.0, "one label only")


def test_train_smooths_unseen_symptoms(impl):
    priors, likelihoods = trained(impl, ROBOTS, 1.0)
    # no clean_sensor robot was noisy, and every replace_wheel robot was
    for label, symptom, plain in [("clean_sensor", "noisy", 0.0), ("replace_wheel", "noisy", 1.0)]:
        p = likelihoods[label][symptom]
        if abs(p - plain) <= TOLERANCE:
            seen = "no" if plain == 0 else "every"
            pytest.fail(
                f"train(…, alpha=1) gives P({symptom} | {label}) = {p}: {seen} {label} robot "
                f"was {symptom}, but with smoothing the probability is never exactly 0 or 1. "
                "Add alpha on top and 2 · alpha below.",
                pytrace=False,
            )
    check_train(impl, ROBOTS, 1.0, "smoothing")


def test_train_needs_examples(impl):
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = impl.train([], 1.0)
        failure = f"train([]) returned {got!r}: with no examples, raise a ValueError"
    except ValueError:
        return
    except NotImplementedError as error:
        failure = str(error)
    except (IndexError, ZeroDivisionError) as error:
        failure = (
            f"train([]) raised {type(error).__name__}: check for an empty list first and "
            "raise a ValueError"
        )
    except StepBudgetExceeded:
        failure = "train([]) ran for too long"
    pytest.fail(failure, pytrace=False)


# --- Part B: class_posterior -------------------------------------------------------------


def train_first(impl, user):
    """Point at train when it is wrong, instead of blaming the function that uses it."""
    priors, likelihoods = trained(impl, ROBOTS, 1.0)
    expected_priors, expected = course_train(ROBOTS)
    if not same(priors, expected_priors) or any(
        not same(likelihoods[label], expected[label]) for label in expected
    ):
        pytest.fail(
            f"{user} is checked on what your train learns, and train is wrong. Fix train "
            "first (test_train_examples).",
            pytrace=False,
        )


def ignoring_absent(priors, likelihoods, symptoms):
    scores = {
        label: priors[label]
        * math.prod(likelihoods[label][s] for s, present in symptoms.items() if present)
        for label in priors
    }
    total = sum(scores.values())
    return {label: v / total for label, v in scores.items()}


def without_prior(priors, likelihoods, symptoms):
    return course_posterior({label: 1.0 for label in priors}, likelihoods, symptoms)


def check_posterior(impl, priors, likelihoods, symptoms, what):
    call = f"class_posterior(…, {symptoms!r})"
    got = checked_dict(run(impl, "class_posterior", priors, likelihoods, dict(symptoms)), call,
                       priors, "the posterior")  # fmt: skip
    expected = course_posterior(priors, likelihoods, symptoms)
    if same(got, expected):
        return
    if abs(sum(got.values()) - 1) > TOLERANCE:
        why = "The result does not sum to 1: normalize at the end."
    elif same(got, ignoring_absent(priors, likelihoods, symptoms)):
        why = "An absent symptom (False) contributes 1 − P(symptom | label); do not skip it."
    elif same(got, without_prior(priors, likelihoods, symptoms)):
        why = "Multiply by P(label) too: add log P(label) to the score."
    else:
        why = (
            "The score of a label is log P(label) plus log P(symptom | label) for each True "
            "symptom and log(1 − P(symptom | label)) for each False one."
        )
    pytest.fail(
        f"{call} ({what}) returned {rounded(got, expected)}, expected "
        f"{rounded(expected, got)}. {why}",
        pytrace=False,
    )


def test_class_posterior_examples(impl):
    train_first(impl, "class_posterior")
    priors, likelihoods = course_train(ROBOTS)
    for query in QUERIES:
        check_posterior(impl, priors, likelihoods, query, "thirteen robots")
    flat = {"a": 0.5, "b": 0.5}
    check_posterior(impl, flat, {"a": {"x": 0.9, "y": 0.2}, "b": {"x": 0.3, "y": 0.6}},
                    {"x": False, "y": False}, "only absent symptoms")  # fmt: skip
    equal = {"a": {"x": 0.5}, "b": {"x": 0.5}}
    check_posterior(impl, {"a": 0.9, "b": 0.1}, equal, {"x": True},
                    "a symptom equally likely for both: the prior decides")  # fmt: skip


def test_class_posterior_with_many_symptoms(impl):
    names = [f"s{k:03d}" for k in range(600)]
    priors = {"a": 0.4, "b": 0.6}
    likelihoods = {"a": {s: 0.2 for s in names}, "b": {s: 0.2 for s in names}}
    likelihoods["b"]["s000"] = 0.6
    symptoms = {s: True for s in names}
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = impl.class_posterior(priors, likelihoods, symptoms)
    except (ValueError, ZeroDivisionError) as error:
        failure = (
            f"class_posterior with 600 symptoms raised {type(error).__name__}. A product of "
            "600 probabilities of 0.2 is about 1e-420, below the smallest float, so it "
            "becomes 0 for every label. Add logarithms instead of multiplying, subtract the "
            "largest score, then take exp."
        )
    except NotImplementedError as error:
        failure = str(error)
    except StepBudgetExceeded:
        failure = f"class_posterior ran for too long (over {STEP_BUDGET:,} lines of task.py)"
    if failure:
        pytest.fail(failure, pytrace=False)
    expected = course_posterior(priors, likelihoods, symptoms)
    got = checked_dict(got, "class_posterior (600 symptoms)", priors, "the posterior")
    if any(not isinstance(v, int | float) or math.isnan(v) for v in got.values()):
        pytest.fail(
            f"class_posterior with 600 symptoms returned {got!r}. The plain products underflow "
            "to 0 and 0 / 0 is not a number: work with logarithms.",
            pytrace=False,
        )
    if not same(got, expected):
        pytest.fail(
            f"class_posterior with 600 symptoms returned {rounded(got, expected)}, expected "
            f"{rounded(expected, got)}. Add log P(label) and the log of each symptom's "
            "factor, then subtract the largest score, take exp and normalize.",
            pytrace=False,
        )


def test_class_posterior_with_impossible_labels(impl):
    train_first(impl, "class_posterior")
    priors, likelihoods = course_train(ROBOTS, alpha=0)
    # with alpha = 0: no clean_sensor robot was noisy, every replace_wheel robot was
    check_posterior(impl, priors, likelihoods, {"noisy": True, "drifts": True},
                    "a symptom never seen with clean_sensor rules it out")  # fmt: skip
    check_posterior(impl, priors, likelihoods, {"noisy": False, "drifts": True},
                    "a symptom always seen with replace_wheel, now absent")  # fmt: skip
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = impl.class_posterior({"a": 0.5, "b": 0.5}, {"a": {"x": 0.0}, "b": {"x": 0.0}},
                                       {"x": True})  # fmt: skip
        failure = (
            f"class_posterior returned {got!r} although every label has a factor 0: raise a "
            "ValueError, there is no posterior to return"
        )
    except ValueError:
        return
    except ZeroDivisionError:
        failure = (
            "class_posterior divided by zero when every label is impossible: raise a "
            "ValueError instead"
        )
    except NotImplementedError as error:
        failure = str(error)
    except StepBudgetExceeded:
        failure = f"class_posterior ran for too long (over {STEP_BUDGET:,} lines of task.py)"
    pytest.fail(failure, pytrace=False)


# --- Part B: classify --------------------------------------------------------------------


def posterior_first(impl):
    """Point at class_posterior when it is wrong, instead of blaming classify."""
    priors, likelihoods = course_train(ROBOTS)
    for query in QUERIES[:2]:
        got = run(impl, "class_posterior", priors, likelihoods, dict(query))
        expected = course_posterior(priors, likelihoods, query)
        if not isinstance(got, dict) or set(got) != set(expected) or not same(got, expected):
            pytest.fail(
                "classify needs your class_posterior, and class_posterior is wrong. Fix it "
                "first (test_class_posterior_examples).",
                pytrace=False,
            )


def check_classify(impl, priors, likelihoods, symptoms, what):
    got = run(impl, "classify", priors, likelihoods, dict(symptoms))
    expected = course_classify(priors, likelihoods, symptoms)
    if got != expected:
        posterior = rounded(course_posterior(priors, likelihoods, symptoms))
        pytest.fail(
            f"classify(…, {symptoms!r}) ({what}) returned {got!r}, expected {expected!r}. The "
            f"posterior is {posterior}: take the largest; on a tie, the label that comes "
            "first in priors.",
            pytrace=False,
        )


def test_classify_examples(impl):
    posterior_first(impl)
    priors, likelihoods = course_train(ROBOTS)
    for query in QUERIES:
        check_classify(impl, priors, likelihoods, query, "thirteen robots")
    same_stats = {"x": {"light": 0.5}, "y": {"light": 0.5}}
    check_classify(impl, {"x": 0.5, "y": 0.5}, same_stats, {"light": True},
                   "two equal labels: the first wins")  # fmt: skip
    check_classify(impl, {"y": 0.5, "x": 0.5}, same_stats, {"light": True},
                   "two equal labels in the other order")  # fmt: skip


def test_on_the_robot_data(impl):
    examples = repairs_train()
    priors, likelihoods = trained(impl, examples, 1.0)
    expected_priors, expected = course_train(examples)
    if not same(priors, expected_priors) or any(
        not same(likelihoods[label], expected[label]) for label in expected
    ):
        pytest.fail(
            "On the 2000 training robots your train learns other numbers than the reference. "
            "Fix train first (test_train_examples).",
            pytrace=False,
        )
    for k, (symptoms, _) in enumerate(repairs_test()):
        got = run(impl, "classify", priors, likelihoods, dict(symptoms))
        if got != course_classify(expected_priors, expected, symptoms):
            pytest.fail(
                f"Test robot {k} with {symptoms!r}: your classify says {got!r}, the reference "
                f"says {course_classify(expected_priors, expected, symptoms)!r}",
                pytrace=False,
            )


def test_functions_do_not_change_their_input(impl):
    examples = copy.deepcopy(ROBOTS)
    run(impl, "train", examples, 1.0)
    if examples != ROBOTS:
        pytest.fail("train changed the examples it was given", pytrace=False)
    priors, likelihoods = course_train(ROBOTS)
    kept = copy.deepcopy((priors, likelihoods))
    symptoms = {"noisy": True, "drifts": False}
    run(impl, "class_posterior", priors, likelihoods, symptoms)
    run(impl, "classify", priors, likelihoods, symptoms)
    if (priors, likelihoods) != kept or symptoms != {"noisy": True, "drifts": False}:
        pytest.fail(
            "class_posterior or classify changed the priors, the likelihoods or the symptoms "
            "they were given",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
