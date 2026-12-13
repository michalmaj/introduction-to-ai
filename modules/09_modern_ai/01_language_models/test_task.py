"""Self-check for lesson 9.1: generative and language models.

Run from the repository root:

    uv run pytest modules/09_modern_ai/01_language_models

Part A answers are compared with the course's numbers within ±0.002. Part B is compared
with the course's numbers where the result is fixed (counts, probabilities, temperature,
greedy generation, perplexity) and checked for properties every correct implementation has
where it is random: how often generate draws each word, that only the given generator is
used, and that no function changes its arguments.
"""

import math
import random

import pytest

from introai.language import reference
from introai.language.examples import bigram_exercise, perplexity_exercise, temperature_exercise
from introai.language.reports import reports_train
from introai.language.text import END as COURSE_END
from introai.language.text import START as COURSE_START
from introai.language.text import vocabulary_of, words
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 5_000_000  # lines executed in task.py during one call

LOGS = [s.split() for s in ("start pick pick dock", "start charge pick dock", "start pick dock")]
VOCAB = ["charge", "dock", "pick", "start", "</s>"]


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
            f"{name} divided by zero on an ordinary case. A context that was seen has a "
            "positive total; with temperature, divide by the sum of p ** (1 / T)."
        )
    except ValueError as error:
        failure = (
            f"{name} raised ValueError ({error}) on an ordinary case. Contexts are tuples of "
            "the n − 1 tokens before a word, padded with START at the beginning."
        )
    except (IndexError, KeyError, TypeError, AttributeError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}) on an ordinary case. Sentences "
            "are lists of tokens; counts is a dict {context tuple: {word: count}}; a "
            "vocabulary is a list of words ending with END."
        )
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). Is "
            "there a loop that never ends, or does generate ignore max_words?"
        )
    pytest.fail(failure, pytrace=False)


def run(impl, name, *args, **kwargs):
    return guarded(impl, name, lambda: getattr(impl, name)(*args, **kwargs))


def raises_value_error(impl, name, *args, **kwargs):
    """True when impl.<name>(...) raises ValueError; otherwise what it returned (or a hint)."""
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = getattr(impl, name)(*args, **kwargs)
    except ValueError:
        return True
    except NotImplementedError as error:
        pytest.fail(str(error), pytrace=False)
    except Exception as error:  # noqa: BLE001 — any other crash becomes the hint
        pytest.fail(f"{name} raised {type(error).__name__} ({error}): raise a ValueError",
                    pytrace=False)  # fmt: skip
    return got


def a_dict(name, got):
    if not isinstance(got, dict):
        pytest.fail(f"{name} returned {got!r:.80}: return a dict", pytrace=False)
    return got


def a_probability_dict(name, got, keys):
    a_dict(name, got)
    if list(got) != list(keys):
        pytest.fail(
            f"{name} returned the words {list(got)!r:.120}; expected {list(keys)!r:.120}, "
            "in this order",
            pytrace=False,
        )
    for word, p in got.items():
        if isinstance(p, bool) or not isinstance(p, int | float):
            pytest.fail(f"{name} gave {word!r} the value {p!r}: probabilities are numbers",
                        pytrace=False)  # fmt: skip
    return got


def a_word_list(name, got):
    if not isinstance(got, list) or not all(isinstance(w, str) for w in got):
        pytest.fail(f"{name} returned {got!r:.80}: return a list of words", pytrace=False)
    return got


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    bigrams, temps, ppl = bigram_exercise(), temperature_exercise(), perplexity_exercise()
    ((prev, word),) = bigrams.asked
    ((prev_s, word_s),) = bigrams.asked_smoothed
    cold, hot = temps.temperatures
    numbers = {
        "P_DOCK_AFTER_PICK": bigrams.probability(prev, word),
        "P_PICK_AFTER_CHARGE_SMOOTHED": bigrams.probability(prev_s, word_s, bigrams.k),
        "P_PICK_COLD": temps.tempered(cold)["pick"],
        "P_PICK_HOT": temps.tempered(hot)["pick"],
        "PERPLEXITY": ppl.perplexity(*ppl.tests[0]),
        "PERPLEXITY_SMOOTHED": ppl.perplexity(*ppl.tests[1]),
    }
    wrong = 0
    for name, expected in numbers.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int | float):
            pytest.fail(f"Part A: {name} is a number such as 0.123", pytrace=False)
        wrong += abs(value - expected) > 0.002
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 6 answers are not right yet. A probability divides the "
            "count by the total of its context; add-1 adds 1 to every count and the size of "
            "the vocabulary (END included) to the total; temperature raises each p to 1/T "
            "and normalizes; perplexity counts END as a predicted token and START never.",
            pytrace=False,
        )


# --- Part B: the tokens -------------------------------------------------------------------


def test_tokens_match_the_course(impl):
    if (getattr(impl, "START", None), getattr(impl, "END", None)) != (COURSE_START, COURSE_END):
        pytest.fail(f'START and END must be "{COURSE_START}" and "{COURSE_END}", as in the course',
                    pytrace=False)  # fmt: skip


# --- Part B: ngram_counts -----------------------------------------------------------------


def check_counts(impl, sentences, n, expected, hint):
    got = a_dict("ngram_counts", run(impl, "ngram_counts", sentences, n))
    if got != expected:
        pytest.fail(
            f"ngram_counts({sentences}, {n}) returned {got!r:.300}; expected {expected!r}. {hint}",
            pytrace=False,
        )


def test_ngram_counts_examples(impl):
    check_counts(impl, LOGS, 2, {
        ("<s>",): {"start": 3},
        ("start",): {"pick": 2, "charge": 1},
        ("pick",): {"pick": 1, "dock": 3},
        ("charge",): {"pick": 1},
        ("dock",): {"</s>": 3},
    }, "Pad each sentence with one START in front and one END at the back; a context is a "
       "tuple, here of one token.")  # fmt: skip
    check_counts(impl, [["a", "b"], ["a"]], 1, {(): {"a": 2, "b": 1, "</s>": 2}},
                 "For n = 1 the context is the empty tuple (); END is counted, START "
                 "never.")  # fmt: skip
    check_counts(impl, [["a", "b"]], 3, {
        ("<s>", "<s>"): {"a": 1}, ("<s>", "a"): {"b": 1}, ("a", "b"): {"</s>": 1},
    }, "For n = 3 every sentence gets two START tokens in front: n − 1 of them.")  # fmt: skip
    check_counts(impl, [[]], 2, {("<s>",): {"</s>": 1}},
                 "An empty sentence still ends: END follows START.")  # fmt: skip


def test_ngram_counts_rejects_n_below_one(impl):
    for n in (0, -1):
        got = raises_value_error(impl, "ngram_counts", LOGS, n)
        if got is not True:
            pytest.fail(f"ngram_counts(..., {n}) returned {got!r:.60}: n below 1 raises a "
                        "ValueError", pytrace=False)  # fmt: skip


# --- Part B: next_word_probs --------------------------------------------------------------

COUNTS = reference.ngram_counts(LOGS, 2)


def check_probs(impl, context, k, expected, hint):
    got = a_probability_dict(
        "next_word_probs", run(impl, "next_word_probs", COUNTS, context, VOCAB, k), VOCAB
    )
    if any(not close(got[w], expected[w]) for w in VOCAB):
        shown = {w: round(p, 4) for w, p in got.items()}
        pytest.fail(f"next_word_probs(counts, {context}, vocabulary, k={k}) returned {shown}; "
                    f"expected {expected}. {hint}", pytrace=False)  # fmt: skip


def test_next_word_probs_examples(impl):
    zero = dict.fromkeys(VOCAB, 0.0)
    check_probs(impl, ("start",), 0, {**zero, "pick": 2 / 3, "charge": 1 / 3},
                "P = count / total of the context.")  # fmt: skip
    check_probs(impl, ("pick",), 0, {**zero, "dock": 0.75, "pick": 0.25},
                "P = count / total of the context.")  # fmt: skip
    hint = "With add-k: (count + k) / (total + k · len(vocabulary)), END counted in the size."
    check_probs(impl, ("charge",), 1, {**dict.fromkeys(VOCAB, 1 / 6), "pick": 2 / 6}, hint)
    check_probs(impl, ("pick",), 1, {**dict.fromkeys(VOCAB, 1 / 9), "dock": 4 / 9, "pick": 2 / 9},
                hint)  # fmt: skip
    check_probs(impl, ["start"], 0, {**zero, "pick": 2 / 3, "charge": 1 / 3},
                "The context may come as a list; look it up as a tuple.")  # fmt: skip
    check_probs(impl, ("fly",), 0.5, dict.fromkeys(VOCAB, 0.2),
                "A context never seen, with k > 0, gives the same chance to every "
                "word.")  # fmt: skip
    got = raises_value_error(impl, "next_word_probs", COUNTS, ("fly",), VOCAB)
    if got is not True:
        pytest.fail(f"next_word_probs(counts, ('fly',), vocabulary) returned {got!r:.80}: a "
                    "context never seen, with k = 0, raises a ValueError",
                    pytrace=False)  # fmt: skip


# --- Part B: with_temperature -------------------------------------------------------------


def check_tempered(impl, probs, temperature, expected, hint, tol=1e-4):
    got = a_probability_dict(
        "with_temperature", run(impl, "with_temperature", probs, temperature), probs
    )
    if any(not close(got[w], expected[w], tol) for w in probs):
        shown = {w: round(p, 4) for w, p in got.items()}
        pytest.fail(f"with_temperature({probs}, {temperature}) returned {shown}; expected about "
                    f"{expected}. {hint}", pytrace=False)  # fmt: skip


def test_with_temperature_examples(impl):
    probs = {"pick": 2 / 3, "charge": 1 / 3, "dock": 0.0}
    rule = "Raise each p to the power 1 / T, then divide by the sum."
    check_tempered(impl, probs, 1, probs, "Temperature 1 changes nothing.")
    check_tempered(impl, probs, 0.5, {"pick": 0.8, "charge": 0.2, "dock": 0.0}, rule)
    check_tempered(impl, probs, 2, {"pick": 0.5858, "charge": 0.4142, "dock": 0.0}, rule)
    a, b = 0.5**10, 0.49**10
    check_tempered(impl, {"a": 0.5, "b": 0.49, "c": 0.01}, 0.1,
                   {"a": a / (a + b), "b": b / (a + b), "c": 0.0}, rule)  # fmt: skip
    for t in (0, -1):
        got = raises_value_error(impl, "with_temperature", probs, t)
        if got is not True:
            pytest.fail(f"with_temperature(probs, {t}) returned {got!r:.80}: a temperature of "
                        "0 or below raises a ValueError", pytrace=False)  # fmt: skip


# --- Part B: generate ---------------------------------------------------------------------


def reports():
    return [words(r.pl) for r in reports_train()]


def check_greedy(impl, counts, n, vocabulary, prompt, why, max_words=50):
    rng = random.Random(0)
    state = rng.getstate()
    got = a_word_list("generate", run(impl, "generate", counts, n, vocabulary, rng, 0,
                                      prompt=prompt, max_words=max_words))  # fmt: skip
    expected = reference.generate(
        counts, n, vocabulary, random.Random(0), 0, prompt=prompt, max_words=max_words
    )
    if got != expected:
        pytest.fail(f"generate(..., n={n}, temperature=0, prompt={list(prompt)}, "
                    f"max_words={max_words}) returned {got!r:.200}; expected "
                    f"{expected!r:.200}. {why}", pytrace=False)  # fmt: skip
    if rng.getstate() != state:
        pytest.fail("generate drew from rng at temperature 0: the most probable word is chosen "
                    "without drawing", pytrace=False)  # fmt: skip


def test_generate_greedy(impl):
    test_next_word_probs_examples(impl)
    why = "At temperature 0 take the most probable word; stop at END and do not return it."
    check_greedy(impl, COUNTS, 2, VOCAB, (), why)
    tie = {(): {"b": 2, "a": 1, "c": 2, "</s>": 1}}
    check_greedy(impl, tie, 1, ["c", "b", "a", "</s>"], (), max_words=3, why=
                 "Words c and b tie; a tie goes to the first word in vocabulary (here c), not "
                 "to the first in alphabetical order or in the counts.")  # fmt: skip
    check_greedy(impl, reference.ngram_counts(LOGS, 3), 3, VOCAB, ("dock", "start", "charge"),
                 "Only the last n − 1 tokens of the prompt are the context.")  # fmt: skip
    train = reports()
    vocabulary = vocabulary_of(train)
    why += " After 'robot' every id has the same count; a tie goes to the first in vocabulary."
    for n in (2, 3):
        counts = reference.ngram_counts(train, n)
        check_greedy(impl, counts, n, vocabulary, (), why)
        check_greedy(impl, counts, n, vocabulary, ("robot", train[0][1], "."), why)


def first_word_shares(impl, counts, vocabulary, temperature, seed, runs=20_000):
    rng = random.Random(seed)

    def draw():
        return [impl.generate(counts, 2, vocabulary, rng, temperature, max_words=1)
                for _ in range(runs)]  # fmt: skip

    samples = guarded(impl, "generate", draw)
    for s in samples[:5]:
        a_word_list("generate", s)
    firsts = [s[0] if s else "</s>" for s in samples]
    return {w: firsts.count(w) / runs for w in vocabulary}


def test_generate_follows_the_model(impl):
    test_with_temperature_examples(impl)
    sentences = [["a"]] * 5 + [["b"]] * 3 + [["c"]] * 2
    counts = reference.ngram_counts(sentences, 2)
    vocabulary = ["a", "b", "c", "</s>"]
    for temperature, expected in ((1.0, (0.5, 0.3, 0.2)), (0.5, (25 / 38, 9 / 38, 4 / 38))):
        got = first_word_shares(impl, counts, vocabulary, temperature, seed=1)
        if any(abs(got[w] - e) > 0.015 for w, e in zip("abc", expected)):
            pytest.fail(
                f"after START the words a, b, c have the chances 0.5, 0.3, 0.2. At temperature "
                f"{temperature} generate chose them in the shares "
                f"{[round(got[w], 3) for w in 'abc']}; expected about "
                f"{[round(e, 3) for e in expected]}. Draw from with_temperature(probs, "
                "temperature), not from probs.",
                pytrace=False,
            )


def test_generate_stops(impl):
    rng = random.Random(3)
    for _ in range(20):
        got = a_word_list("generate", run(impl, "generate", COUNTS, 2, VOCAB, rng))
        if "</s>" in got or not got or got[-1] != "dock":
            pytest.fail(f"generate returned {got}: every log ends with dock, and END itself is "
                        "not returned", pytrace=False)  # fmt: skip
    loop = {("<s>",): {"a": 1}, ("a",): {"a": 1}}
    got = a_word_list("generate", run(impl, "generate", loop, 2, ["a", "</s>"], random.Random(0),
                                      max_words=7))  # fmt: skip
    if got != ["a"] * 7:
        pytest.fail(f"in a model that never ends, generate(..., max_words=7) returned {got}; "
                    "expected 7 words", pytrace=False)  # fmt: skip
    got = a_word_list("generate", run(impl, "generate", COUNTS, 2, VOCAB, random.Random(0), 0,
                                      prompt=["start", "charge"]))  # fmt: skip
    if got != ["start", "charge", "pick", "dock"]:
        pytest.fail(f"generate with the prompt ['start', 'charge'] returned {got}; expected "
                    "['start', 'charge', 'pick', 'dock']: the prompt comes first, then the new "
                    "words", pytrace=False)  # fmt: skip
    got = raises_value_error(impl, "generate", COUNTS, 2, VOCAB, random.Random(0), 1.0, ["fly"])
    if got is not True:
        pytest.fail(f"generate with the prompt ['fly'] returned {got!r:.80}: the context "
                    "('fly',) was never seen, so next_word_probs raises a ValueError",
                    pytrace=False)  # fmt: skip


def test_generate_uses_only_the_given_rng(impl):
    def samples(seed):
        rng = random.Random(seed)
        return guarded(impl, "generate", lambda: [
            impl.generate(COUNTS, 2, VOCAB, rng) for _ in range(40)
        ])  # fmt: skip

    random.seed(11)
    before = random.getstate()
    first = samples(3)
    if random.getstate() != before:
        pytest.fail("generate used Python's global random module: use only the rng you are "
                    "given", pytrace=False)  # fmt: skip
    if samples(3) != first:
        pytest.fail("generate gave different logs for the same seed", pytrace=False)
    if samples(4) == first:
        pytest.fail("generate gave the same logs for different seeds: draw with the rng",
                    pytrace=False)  # fmt: skip


# --- Part B: perplexity -------------------------------------------------------------------


def check_perplexity(impl, counts, n, sentences, k, expected, hint):
    got = run(impl, "perplexity", counts, n, sentences, VOCAB, k)
    if isinstance(got, bool) or not isinstance(got, int | float):
        pytest.fail(f"perplexity returned {got!r:.80}: return a number", pytrace=False)
    if not (got == expected or close(got, expected, 1e-6)):
        pytest.fail(f"perplexity of {[' '.join(s) for s in sentences]} with k = {k} returned "
                    f"{got!r}; expected {expected!r}. {hint}", pytrace=False)  # fmt: skip


INFINITY_RULE = (
    "A probability of 0 makes the text impossible for the model: return math.inf at once, "
    "before taking math.log(0) and before asking next_word_probs about any later context, "
    "which may never have been seen."
)


def check_infinite(impl, counts, n, sentences, why):
    def thunk():
        try:
            return impl.perplexity(counts, n, sentences, VOCAB, 0)
        except ValueError as error:  # math.log(0) or a later context never seen
            return error

    got = guarded(impl, "perplexity", thunk)
    shown = [" ".join(s) for s in sentences]
    if isinstance(got, ValueError):
        pytest.fail(f"perplexity of {shown} without smoothing raised ValueError ({got}). {why} "
                    f"{INFINITY_RULE}", pytrace=False)  # fmt: skip
    if got != math.inf:
        pytest.fail(f"perplexity of {shown} without smoothing returned {got!r:.60}; expected "
                    f"math.inf. {why} {INFINITY_RULE}", pytrace=False)  # fmt: skip


def test_perplexity_examples(impl):
    test_next_word_probs_examples(impl)
    rule = "Perplexity is exp(−mean of ln P) over every predicted token, END included."
    check_perplexity(impl, COUNTS, 2, [["start", "pick", "dock"]], 0, 0.5**-0.25, rule)
    check_infinite(impl, COUNTS, 2, [["start", "dock"]], "P(dock | start) = 0.")
    check_perplexity(impl, COUNTS, 2, [["start", "dock"]], 1, 32 ** (1 / 3), rule)
    unigrams = reference.ngram_counts([["start"], ["start", "start"]], 1)
    p_start, p_end = 3 / 5, 2 / 5
    expected = math.exp(-(3 * math.log(p_start) + 2 * math.log(p_end)) / 5)
    check_perplexity(impl, unigrams, 1, [["start"], ["start", "start"]], 0, expected,
                     "Two sentences, three words and two ENDs: N = 5. END is predicted and "
                     "counted; START is never predicted.")  # fmt: skip
    check_infinite(impl, reference.ngram_counts(LOGS, 3), 3, [["start", "dock", "dock"]],
                   "With trigrams P(dock | <s> start) = 0, and the next context, ('start', "
                   "'dock'), was never seen.")  # fmt: skip
    for sentences in ([["start", "fly"]], []):
        got = raises_value_error(impl, "perplexity", COUNTS, 2, sentences, VOCAB, 1)
        if got is not True:
            pytest.fail(f"perplexity of {sentences} returned {got!r:.60}: a word outside the "
                        "vocabulary, or no sentences at all, raises a ValueError",
                        pytrace=False)  # fmt: skip


def test_perplexity_of_a_uniform_model(impl):
    got = run(impl, "perplexity", COUNTS, 2, [["start", "pick", "dock"]], VOCAB, 1e9)
    if isinstance(got, bool) or not isinstance(got, int | float) or abs(got - 5) > 1e-3:
        pytest.fail(f"with a huge k every word gets the same chance 1/5, so the perplexity is "
                    f"5, the size of the vocabulary; perplexity returned {got!r}",
                    pytrace=False)  # fmt: skip


# --- Part B: all functions ----------------------------------------------------------------


def test_inputs_unchanged(impl):
    sentences = [["start", "pick", "dock"], ["start", "dock"]]
    counts = reference.ngram_counts(LOGS, 2)
    vocabulary = list(VOCAB)
    probs = {"pick": 0.5, "charge": 0.5}
    prompt = ["start"]
    run(impl, "ngram_counts", sentences, 2)
    run(impl, "next_word_probs", counts, ["start"], vocabulary, 1)
    run(impl, "with_temperature", probs, 0.5)
    run(impl, "generate", counts, 2, vocabulary, random.Random(0), 1.0, prompt)
    run(impl, "perplexity", counts, 2, sentences, vocabulary, 1)
    if (
        sentences != [["start", "pick", "dock"], ["start", "dock"]]
        or counts != reference.ngram_counts(LOGS, 2)
        or vocabulary != VOCAB
        or probs != {"pick": 0.5, "charge": 0.5}
        or prompt != ["start"]
    ):
        pytest.fail("a function changed a list or dict it was given: build new ones instead "
                    "of padding the sentences or the prompt in place", pytrace=False)  # fmt: skip


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
