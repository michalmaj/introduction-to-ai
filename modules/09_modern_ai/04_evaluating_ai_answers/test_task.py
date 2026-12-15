"""Self-check for lesson 9.4: evaluating AI answers.

Run from the repository root:

    uv run pytest modules/09_modern_ai/04_evaluating_ai_answers

Part A answers are compared with the course's within ±0.002. Part B is compared with
hand-made cases for every rule, and then with the course's measurements: the metrics of
the 250 prepared answers in both languages, and the scores and calibration table of the
answering system that knows the network of lesson 6.2.
"""

import pytest

from introai.language import reference
from introai.language.answers import network_answers, outcomes, prepared_answers
from introai.language.examples import (
    THRESHOLD_PENALTY_EXERCISE,
    f1_exercise,
    f1_worked,
    score_exercise,
    score_worked,
)
from introai.language.reports import reports_test
from introai.language.text import PUNCTUATION, words
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 5_000_000  # lines executed in task.py during one call


def guarded(impl, name, thunk):
    """Run thunk() (which calls impl.<name>). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return thunk()
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except ZeroDivisionError:
        failure = (
            f"{name} divided by zero. In token_f1 decide the empty cases before dividing: two "
            "empty lists give 1.0, one empty list or no common token 0.0. In "
            "calibration_table an empty bin is None, not a mean."
        )
    except (IndexError, KeyError, TypeError, ValueError, AttributeError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}) on an ordinary case. Answers and "
            "references are lists of tokens; outcomes are the strings correct, wrong and "
            "abstained; confidences are numbers from 0 to 1, and correct a list of booleans."
        )
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). "
            "Check that every loop ends."
        )
    pytest.fail(failure, pytrace=False)


def run(impl, name, *args):
    return guarded(impl, name, lambda: getattr(impl, name)(*args))


def raises_value_error(impl, name, *args):
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = getattr(impl, name)(*args)
    except ValueError:
        return True
    except NotImplementedError as error:
        pytest.fail(str(error), pytrace=False)
    except Exception as error:  # noqa: BLE001 — any other crash becomes the hint
        pytest.fail(f"{name} raised {type(error).__name__} ({error}): raise a ValueError",
                    pytrace=False)  # fmt: skip
    return got


def a_number(got, name):
    if isinstance(got, bool) or not isinstance(got, int | float):
        pytest.fail(f"{name} returned {got!r:.60}: return a number", pytrace=False)
    return got


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    rows = f1_exercise().rows("en")
    scores = score_exercise().scores()
    penalty = THRESHOLD_PENALTY_EXERCISE
    expected = {
        "F1_NEGATION": rows[0].f1,
        "F1_SENTENCE": rows[1].f1,
        "SCORE_CAREFUL": scores["careful"][0],
        "SCORE_GUESSER": scores["guesser"][0],
        "THRESHOLD": penalty / (1 + penalty),
    }
    wrong = 0
    for name, value in expected.items():
        got = getattr(impl, name)
        if got is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(got, bool) or not isinstance(got, int | float):
            pytest.fail(f"Part A: {name} is a number such as 0.123", pytrace=False)
        wrong += abs(got - value) > 0.002
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 5 answers are not right yet. Drop the punctuation before "
            "counting tokens; precision divides the common tokens by the answer's tokens, "
            "recall by the reference's; the score divides by all the questions, abstentions "
            "included; answering pays when p - (1 - p) * penalty > 0.",
            pytrace=False,
        )


# --- Part B: PUNCTUATION and exact_match --------------------------------------------------


def test_punctuation_matches_the_course(impl):
    if tuple(getattr(impl, "PUNCTUATION", ())) != PUNCTUATION:
        pytest.fail(f"PUNCTUATION must be {PUNCTUATION}, as in the lesson", pytrace=False)


def check_match(impl, answer, ref, expected, why):
    got = run(impl, "exact_match", answer, ref)
    if not isinstance(got, bool) or got != expected:
        pytest.fail(f"exact_match({answer}, {ref}) returned {got!r:.40}; expected {expected}: "
                    f"{why}", pytrace=False)  # fmt: skip


def test_exact_match_examples(impl):
    check_match(impl, ["cold", "room"], ["cold", "room"], True, "the same tokens")
    check_match(impl, ["cold", "room", "."], ["cold", "room"], True,
                "punctuation is dropped before comparing")  # fmt: skip
    check_match(impl, ["chłodnia", "!"], ["chłodnia", "."], True,
                "punctuation is dropped from both lists")  # fmt: skip
    check_match(impl, ["room", "cold"], ["cold", "room"], False,
                "the order of the tokens matters for an exact match")  # fmt: skip
    check_match(impl, ["cold", "room", "room"], ["cold", "room"], False,
                "a repeated token makes the lists different")  # fmt: skip
    check_match(impl, [], [], True, "two empty answers are equal")
    check_match(impl, ["?"], [], True, "a punctuation-only answer is empty once punctuation goes")


# --- Part B: token_f1 ---------------------------------------------------------------------


def check_f1(impl, answer, ref, expected, why):
    got = a_number(run(impl, "token_f1", answer, ref), "token_f1")
    if abs(got - expected) > 1e-9:
        pytest.fail(f"token_f1({answer}, {ref}) returned {got:.4f}; expected {expected:.4f}: "
                    f"{why}", pytrace=False)  # fmt: skip


def test_token_f1_examples(impl):
    worked = f1_worked()
    for lang in ("pl", "en"):
        ref = worked.reference(lang)
        for (pl, en, _), row in zip(worked.answers, worked.rows(lang), strict=True):
            check_f1(impl, words(pl if lang == "pl" else en), ref, row.f1,
                     "the worked example of the lesson; F1 = 2PR / (P + R), not the mean of P "
                     "and R")  # fmt: skip
    check_f1(impl, ["a", "a"], ["a", "b"], 0.5,
             "a is in the reference once, so the two a share only one token: precision 1/2, "
             "recall 1/2")  # fmt: skip
    check_f1(impl, ["a", "a", "b"], ["a", "a", "c"], 2 / 3,
             "both lists have a twice, so they share two tokens")  # fmt: skip
    check_f1(impl, ["x", "y"], ["a"], 0.0, "no common token gives 0")
    check_f1(impl, [], [], 1.0, "two empty answers agree completely")
    check_f1(impl, ["."], [], 1.0, "a punctuation-only answer is empty, like the reference")
    check_f1(impl, [], ["a"], 0.0, "an empty answer to a non-empty reference gives 0")
    check_f1(impl, ["a"], [], 0.0, "a non-empty answer to an empty reference gives 0")
    for a, b in ((["a", "b", "c"], ["a"]), (["a", "a"], ["a", "b", "b"])):
        one = a_number(run(impl, "token_f1", a, b), "token_f1")
        other = a_number(run(impl, "token_f1", b, a), "token_f1")
        if abs(one - other) > 1e-9 or not 0 <= one <= 1:
            pytest.fail(f"token_f1({a}, {b}) = {one:.4f} but token_f1({b}, {a}) = {other:.4f}: "
                        "F1 is the same both ways and between 0 and 1", pytrace=False)  # fmt: skip


# --- Part B: penalized_score --------------------------------------------------------------


def check_score(impl, outcomes_, penalty, expected, why):
    got = a_number(run(impl, "penalized_score", outcomes_, penalty), "penalized_score")
    if abs(got - expected) > 1e-9:
        pytest.fail(f"penalized_score({outcomes_}, {penalty}) returned {got:.4f}; expected "
                    f"{expected:.4f}: {why}", pytrace=False)  # fmt: skip


def test_penalized_score_examples(impl):
    worked = score_worked()
    for name, outcomes_ in worked.systems.items():
        for penalty, expected in zip(worked.penalties, worked.scores()[name], strict=True):
            check_score(impl, list(outcomes_), penalty, expected,
                        "the worked example: divide by all 8 questions, and an abstention "
                        "scores 0, not minus the penalty")  # fmt: skip
    check_score(
        impl,
        ["correct", "abstained", "wrong", "abstained"],
        0,
        0.25,
        "with penalty 0 the score is the share of right answers among all questions",
    )
    check_score(impl, ["abstained"] * 3, 5, 0.0, "a system that always abstains scores 0")
    check_score(impl, ["wrong", "wrong", "correct", "abstained"], 0.5, -0.0,
                "(1 - 0.5 * 2) / 4 = 0")  # fmt: skip
    for args in (([], 1), (["correct", "right"], 1), (["correct"], -1)):
        got = raises_value_error(impl, "penalized_score", *args)
        if got is not True:
            pytest.fail(f"penalized_score{args} returned {got!r:.40}: an empty list, an unknown "
                        "outcome or a negative penalty raise a ValueError",
                        pytrace=False)  # fmt: skip


# --- Part B: calibration_table ------------------------------------------------------------


def check_table(impl, confidences, correct, bins, expected, why):
    got = run(impl, "calibration_table", confidences, correct, bins)
    if not isinstance(got, list | tuple) or len(got) != len(expected):
        pytest.fail(f"calibration_table({confidences}, {correct}, {bins}) returned {got!r:.80}: "
                    f"return a list with one entry per bin, {len(expected)} here, None for an "
                    "empty bin", pytrace=False)  # fmt: skip
    for row, want in zip(got, expected):
        same = (row is None and want is None) or (
            row is not None and want is not None and len(row) == 3
            and all(abs(a - b) < 1e-9 for a, b in zip(row, want))
        )  # fmt: skip
        if not same:
            pytest.fail(f"calibration_table({confidences}, {correct}, {bins}) returned "
                        f"{list(got)}; expected {expected}: {why}", pytrace=False)  # fmt: skip


def test_calibration_table_examples(impl):
    confidences = [0.95, 0.9, 0.85, 0.75, 0.6, 0.55, 0.35, 0.15]
    correct = [True, True, False, True, True, False, False, True]
    check_table(impl, confidences, correct, 4,
                [(0.15, 1.0, 1), (0.35, 0.0, 1), (0.575, 0.5, 2), (0.8625, 0.75, 4)],
                "the worked example of the lesson: each row is (mean confidence, share right, "
                "count)")  # fmt: skip
    check_table(impl, [0.0, 0.25, 0.5, 0.75, 1.0], [True, False, True, False, True], 4,
                [(0.0, 1.0, 1), (0.25, 0.0, 1), (0.5, 1.0, 1), (0.875, 0.5, 2)],
                "a confidence on an edge goes to the higher bin: bin min(int(c * bins), "
                "bins - 1), so 1.0 is in the last bin")  # fmt: skip
    check_table(impl, [0.9, 1.0], [True, False], 4, [None, None, None, (0.95, 0.5, 2)],
                "an empty bin is None, and it stays in its place in the list")  # fmt: skip
    check_table(impl, [0.3, 0.1], [True, False], 1, [(0.2, 0.5, 2)],
                "with one bin every answer is in it")  # fmt: skip
    check_table(impl, [], [], 2, [None, None], "no answers: every bin is empty")
    for args in (([0.5], [True, False], 2), ([1.5], [True], 2), ([-0.1], [True], 2),
                 ([0.5], [True], 0)):  # fmt: skip
        got = raises_value_error(impl, "calibration_table", *args)
        if got is not True:
            pytest.fail(f"calibration_table{args} returned {got!r:.60}: lists of different "
                        "lengths, a confidence outside [0, 1] or fewer than one bin raise a "
                        "ValueError", pytrace=False)  # fmt: skip


# --- Part B: the course's measurements ----------------------------------------------------


def test_metrics_on_prepared_answers(impl):
    test_exact_match_examples(impl)
    test_token_f1_examples(impl)
    for answer in prepared_answers():
        for lang in ("pl", "en"):
            tokens = words(getattr(answer, lang))
            ref = words(getattr(answer.question, f"reference_{lang}"))
            if run(impl, "exact_match", tokens, ref) != reference.exact_match(tokens, ref):
                pytest.fail(f"exact_match differs from the course's on {getattr(answer, lang)!r}",
                            pytrace=False)  # fmt: skip
            got = a_number(run(impl, "token_f1", tokens, ref), "token_f1")
            if abs(got - reference.token_f1(tokens, ref)) > 1e-9:
                pytest.fail(f"token_f1 differs from the course's on {getattr(answer, lang)!r}: "
                            f"{got:.4f} against {reference.token_f1(tokens, ref):.4f}",
                            pytrace=False)  # fmt: skip


def test_scores_of_the_answering_systems(impl):
    test_penalized_score_examples(impl)
    test_calibration_table_examples(impl)
    answers = network_answers(reports_test())
    for threshold in (0.0, 0.5, 0.75):
        decided = outcomes(answers, threshold)
        for penalty in (0, 1, 3):
            got = a_number(run(impl, "penalized_score", decided, penalty), "penalized_score")
            if abs(got - reference.penalized_score(decided, penalty)) > 1e-9:
                pytest.fail(f"on the network system's 304 answers at threshold {threshold} and "
                            f"penalty {penalty} penalized_score gave {got:.4f}; the course "
                            f"gives {reference.penalized_score(decided, penalty):.4f}",
                            pytrace=False)  # fmt: skip
    confidences = [a.confidence for a in answers]
    correct = [a.correct for a in answers]
    check_table(impl, confidences, correct, 4,
                reference.calibration_table(confidences, correct, 4),
                "the network system's 304 answers")  # fmt: skip


def test_inputs_unchanged(impl):
    answer, ref = ["cold", "room", "."], ["room", "cold"]
    decided = ["correct", "abstained", "wrong"]
    confidences, correct = [0.9, 0.2, 0.6], [True, False, True]
    run(impl, "exact_match", answer, ref)
    run(impl, "token_f1", answer, ref)
    run(impl, "penalized_score", decided, 1)
    run(impl, "calibration_table", confidences, correct, 2)
    if (
        answer != ["cold", "room", "."]
        or ref != ["room", "cold"]
        or decided != ["correct", "abstained", "wrong"]
        or confidences != [0.9, 0.2, 0.6]
        or correct != [True, False, True]
    ):
        pytest.fail("a function changed a list it was given: build new lists instead of "
                    "removing tokens or sorting the ones you get", pytrace=False)  # fmt: skip


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
