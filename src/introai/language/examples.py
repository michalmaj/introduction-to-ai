"""Small examples of module 9: worked examples and Part A exercises.

The examples of 9.1–9.2 use robot event logs (``start``, ``pick``, ``charge``, ``dock``),
those of 9.3 English words from such logs, and the Part A exercise of 9.4 robot ids and
outcome counts, so the answers are the same in both languages. The worked F1 example of
9.4 differs between the languages on purpose: it shows what Polish inflection does.

The generated blocks (``introai.authoring.language_blocks``) and the lesson tests read the
examples from here, so the numbers in the READMEs, the answers and the tests stay the same.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from introai.language import reference
from introai.language.bpe import END_OF_WORD
from introai.language.reports import Facts, Record
from introai.language.text import PUNCTUATION, vocabulary_of, words

_WORKED_LOGS = ("start pick pick dock", "start charge pick dock", "start pick dock")
_EXERCISE_LOGS = (
    "start pick charge pick dock",
    "start pick pick dock",
    "start charge charge dock",
    "start pick dock",
)


def _sentences(logs) -> list[list[str]]:
    return [log.split() for log in logs]


# --- lesson 9.1 ---------------------------------------------------------------------------


@dataclass(frozen=True)
class NgramExample:
    """Event logs, a bigram model of them, and the probabilities asked about.

    ``asked`` are (previous event, next event) pairs without smoothing, ``asked_smoothed``
    pairs with add-``k``.
    """

    logs: tuple[str, ...]
    asked: tuple[tuple[str, str], ...]
    asked_smoothed: tuple[tuple[str, str], ...]
    k: float = 1.0

    def sentences(self) -> list[list[str]]:
        return _sentences(self.logs)

    def vocabulary(self) -> list[str]:
        return vocabulary_of(self.sentences())

    def counts(self) -> dict:
        return reference.ngram_counts(self.sentences(), 2)

    def probability(self, previous: str, word: str, k: float = 0.0) -> float:
        return reference.next_word_probs(self.counts(), (previous,), self.vocabulary(), k)[word]


@dataclass(frozen=True)
class TemperatureExample:
    """The bigram distribution after ``context`` in ``logs``, and the temperatures."""

    logs: tuple[str, ...]
    context: str = "start"
    temperatures: tuple[float, ...] = (0.5, 2.0)

    def probabilities(self) -> dict[str, float]:
        """The words with a positive probability, in vocabulary order."""
        sentences = _sentences(self.logs)
        probs = reference.next_word_probs(
            reference.ngram_counts(sentences, 2), (self.context,), vocabulary_of(sentences)
        )
        return {w: p for w, p in probs.items() if p > 0}

    def powered(self, temperature: float) -> dict[str, float]:
        """p^(1/T) before normalizing."""
        return {w: p ** (1 / temperature) for w, p in self.probabilities().items()}

    def tempered(self, temperature: float) -> dict[str, float]:
        return reference.with_temperature(self.probabilities(), temperature)


@dataclass(frozen=True)
class PerplexityExample:
    """A bigram model of ``logs`` and test logs, each with its *k*."""

    logs: tuple[str, ...]
    tests: tuple[tuple[str, float], ...]

    def vocabulary(self) -> list[str]:
        return vocabulary_of(_sentences(self.logs))

    def steps(self, log: str, k: float) -> list[tuple[str, str, float]]:
        """(context, word, P) for every predicted token; stops after the first P = 0."""
        counts = reference.ngram_counts(_sentences(self.logs), 2)
        tokens = ["<s>", *log.split(), "</s>"]
        out = []
        for previous, word in zip(tokens, tokens[1:]):
            p = reference.next_word_probs(counts, (previous,), self.vocabulary(), k)[word]
            out.append((previous, word, p))
            if p == 0:
                break
        return out

    def perplexity(self, log: str, k: float) -> float:
        counts = reference.ngram_counts(_sentences(self.logs), 2)
        return reference.perplexity(counts, 2, [log.split()], self.vocabulary(), k)


def bigram_worked() -> NgramExample:
    return NgramExample(
        _WORKED_LOGS,
        asked=(("start", "pick"), ("pick", "dock")),
        asked_smoothed=(("charge", "pick"), ("pick", "dock"), ("pick", "start")),
    )


def bigram_exercise() -> NgramExample:
    return NgramExample(
        _EXERCISE_LOGS, asked=(("pick", "dock"),), asked_smoothed=(("charge", "pick"),)
    )


def temperature_worked() -> TemperatureExample:
    return TemperatureExample(_WORKED_LOGS)


def temperature_exercise() -> TemperatureExample:
    return TemperatureExample(_EXERCISE_LOGS)


def perplexity_worked() -> PerplexityExample:
    return PerplexityExample(
        _WORKED_LOGS, (("start pick dock", 0.0), ("start dock", 0.0), ("start dock", 1.0))
    )


def perplexity_exercise() -> PerplexityExample:
    return PerplexityExample(_EXERCISE_LOGS, (("start charge pick dock", 0.0), ("start dock", 1.0)))


# --- lesson 9.2 ---------------------------------------------------------------------------


@dataclass(frozen=True)
class VerdictExample:
    """A small register and reports about its robots, each as (robot, symptoms, repairs)."""

    register_rows: tuple[tuple[str, tuple[str, ...], str], ...]
    reports: tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...]

    def register(self) -> dict[str, Record]:
        return {r: Record(frozenset(s), repair) for r, s, repair in self.register_rows}

    def facts(self) -> list[Facts]:
        return [Facts(r, frozenset(s), tuple(rep)) for r, s, rep in self.reports]

    def verdicts(self) -> tuple[str, ...]:
        register = self.register()
        return tuple(reference.check_report(f, register) for f in self.facts())


@dataclass(frozen=True)
class FormsExample:
    """The chance of the masculine and the feminine verb form at one point of a report."""

    masculine: float
    feminine_share: float
    temperatures: tuple[float, ...] = (0.5, 2.0)

    def probabilities(self) -> dict[str, float]:
        return {"masculine": self.masculine, "feminine": self.feminine_share}

    def powered(self, temperature: float) -> dict[str, float]:
        """p^(1/T) before normalizing."""
        return {w: p ** (1 / temperature) for w, p in self.probabilities().items()}

    def tempered(self, temperature: float) -> dict[str, float]:
        return reference.with_temperature(self.probabilities(), temperature)

    def feminine(self, temperature: float) -> float:
        return self.tempered(temperature)["feminine"]


@dataclass(frozen=True)
class CopyExample:
    """Training logs and a generated log."""

    logs: tuple[str, ...]
    generated: str

    def longest(self) -> int:
        return reference.longest_copy(self.generated.split(), _sentences(self.logs))

    def runs(self) -> list[tuple[list[str], int]]:
        """For each start in the generated log: the longest run from there that appears in
        one training log, and the first such log (−1 when even one token is not there)."""
        generated, logs = self.generated.split(), _sentences(self.logs)

        def found(piece: list[str]) -> int:
            for index, sentence in enumerate(logs):
                if any(sentence[i : i + len(piece)] == piece for i in range(len(sentence))):
                    return index
            return -1

        out = []
        for start in range(len(generated)):
            piece, where = [], -1
            for end in range(start + 1, len(generated) + 1):
                index = found(generated[start:end])
                if index < 0:
                    break
                piece, where = generated[start:end], index
            out.append((piece, where))
        return out

    def run(self) -> tuple[list[str], int]:
        """The longest copied run (the first one found) and the training log it comes from."""
        runs = self.runs()
        best = max(len(piece) for piece, _ in runs) if runs else 0
        return next(((p, i) for p, i in runs if len(p) == best), ([], -1))


def verdict_worked() -> VerdictExample:
    return VerdictExample(
        (
            ("r-0301", ("battery_light_red", "robot_slow"), "replace_battery"),
            ("r-0302", ("motor_hot",), "wait"),
        ),
        (
            ("r-0301", ("robot_slow", "battery_light_red"), ("replace_battery",)),
            ("r-0302", ("motor_hot",), ("wait", "reduce_load")),
            ("r-0399", ("motor_hot",), ("reduce_load",)),
        ),
    )


def verdict_exercise() -> VerdictExample:
    return VerdictExample(
        (
            ("r-0101", ("robot_slow", "motor_hot"), "reduce_load"),
            ("r-0102", ("battery_light_red",), "replace_battery"),
            ("r-0103", ("charging_slow",), "wait"),
        ),
        (
            ("r-0101", ("motor_hot", "robot_slow"), ("reduce_load",)),
            ("r-0102", ("battery_light_red",), ("repair_charger",)),
            ("r-0107", ("charging_slow",), ("repair_charger",)),
            ("r-0103", ("charging_slow", "robot_slow"), ("wait",)),
        ),
    )


def forms_worked() -> FormsExample:
    return FormsExample(0.8, 0.2)


def forms_exercise() -> FormsExample:
    return FormsExample(0.7, 0.3)


def copy_worked() -> CopyExample:
    return CopyExample(_WORKED_LOGS[:2], "start pick charge pick dock")


def copy_exercise() -> CopyExample:
    return CopyExample(_EXERCISE_LOGS, "start pick pick charge pick dock")


# --- lesson 9.3 ---------------------------------------------------------------------------


@dataclass(frozen=True)
class BpeStep:
    """One merge: the highest pair count, the pairs that have it (sorted), the chosen pair
    and the words after the merge (``{symbols: count}``)."""

    count: int
    tied: tuple[tuple[str, str], ...]
    chosen: tuple[str, str]
    words: dict


@dataclass(frozen=True)
class BpeExample:
    """Word counts and the number of merges to learn from them."""

    counts: dict
    merges: int

    def rules(self) -> list[tuple[str, str]]:
        return reference.learn_bpe(self.counts, self.merges)

    def start(self) -> dict:
        """The words split into characters and END_OF_WORD, with their counts."""
        return {(*word, END_OF_WORD): count for word, count in self.counts.items()}

    def steps(self) -> list[BpeStep]:
        words, out = self.start(), []
        for chosen in self.rules():
            counts = reference.pair_counts(words)
            top = counts[chosen]
            tied = tuple(sorted(p for p, c in counts.items() if c == top))
            words = {reference.merge_pair(w, chosen): c for w, c in words.items()}
            out.append(BpeStep(top, tied, chosen, words))
        return out


@dataclass(frozen=True)
class EncodeExample:
    """Rules in their order and the words to encode with them."""

    rules: tuple[tuple[str, str], ...]
    words: tuple[str, ...]

    def encodings(self) -> list[list[str]]:
        return [reference.encode(word, self.rules) for word in self.words]

    def trace(self, word: str) -> list[tuple[bool, tuple[str, ...]]]:
        """For each rule in order: whether it changed the word, and the symbols after it."""
        symbols: tuple[str, ...] = (*word, END_OF_WORD)
        out = []
        for rule in self.rules:
            after = reference.merge_pair(symbols, rule)
            out.append((after != symbols, after))
            symbols = after
        return out

    def longest_match(self, word: str) -> list[str]:
        """The common mistake: from the left, always the longest symbol the rules make."""
        made = {a + b for a, b in self.rules}
        symbols, out, i = [*word, END_OF_WORD], [], 0
        while i < len(symbols):
            j = max(
                (j for j in range(i + 1, len(symbols) + 1) if "".join(symbols[i:j]) in made),
                default=i + 1,
            )
            out.append("".join(symbols[i:j]))
            i = j
        return out


def bpe_worked() -> BpeExample:
    return BpeExample({"pick": 4, "picked": 3, "dock": 3, "docked": 2}, 3)


def bpe_exercise() -> BpeExample:
    return BpeExample({"dock": 5, "docks": 2, "stock": 3, "stocks": 2, "sock": 1}, 3)


def encode_worked() -> EncodeExample:
    return EncodeExample(tuple(bpe_worked().rules()), ("picking", "dock"))


def encode_exercise() -> EncodeExample:
    return EncodeExample((("o", "c"), ("oc", "k"), ("k", "s"), ("d", "oc")), ("docks",))


TOKEN_RATIO_WORKED = (30, 3.5, 40, 1.5)
"""Polish words, Polish tokens per word, English words, English tokens per word."""

TOKEN_RATIO_EXERCISE = (45, 4.0, 56, 1.25)
"""The same for the Part A exercise of lesson 9.3."""


# --- lesson 9.4 ---------------------------------------------------------------------------


@dataclass(frozen=True)
class F1Row:
    """One answer compared with the reference: its tokens without punctuation, the common
    tokens, precision, recall, F1, exact match and the outcome known by construction."""

    text: str
    tokens: list
    common: int
    precision: float
    recall: float
    f1: float
    exact: bool
    outcome: str


@dataclass(frozen=True)
class F1Example:
    """A question, its reference answer and answers given as (PL, EN, outcome)."""

    question_pl: str
    question_en: str
    reference_pl: str
    reference_en: str
    answers: tuple[tuple[str, str, str], ...]

    def question(self, lang: str) -> str:
        return self.question_pl if lang == "pl" else self.question_en

    def reference(self, lang: str) -> list[str]:
        return words(self.reference_pl if lang == "pl" else self.reference_en)

    def rows(self, lang: str) -> list[F1Row]:
        reference_tokens = self.reference(lang)
        out = []
        for pl, en, outcome in self.answers:
            text = pl if lang == "pl" else en
            tokens = [t for t in words(text) if t not in PUNCTUATION]
            left = list(reference_tokens)
            common = 0
            for token in tokens:
                if token in left:
                    left.remove(token)
                    common += 1
            precision = common / len(tokens) if tokens else 0.0
            recall = common / len(reference_tokens) if reference_tokens else 0.0
            f1 = reference.token_f1(tokens, reference_tokens)
            exact = reference.exact_match(tokens, reference_tokens)
            out.append(F1Row(text, tokens, common, precision, recall, f1, exact, outcome))
        return out


@dataclass(frozen=True)
class ScoreExample:
    """The outcomes of two systems on the same questions, and the penalties to score with."""

    systems: dict
    penalties: tuple[float, ...]

    def counts(self) -> dict[str, tuple[int, int, int]]:
        """{system: (correct, wrong, abstained)}."""
        return {
            name: tuple(outcomes.count(o) for o in ("correct", "wrong", "abstained"))
            for name, outcomes in self.systems.items()
        }

    def scores(self) -> dict[str, list[float]]:
        return {
            name: [reference.penalized_score(outcomes, p) for p in self.penalties]
            for name, outcomes in self.systems.items()
        }


@dataclass(frozen=True)
class CalibrationExample:
    """Confidences of answers, whether each was right, and the number of bins."""

    confidences: tuple[float, ...]
    correct: tuple[bool, ...]
    bins: int

    def sorted(self) -> list[tuple[float, bool]]:
        """The answers from the most confident."""
        return sorted(zip(self.confidences, self.correct), key=lambda a: -a[0])

    def table(self) -> list:
        return reference.calibration_table(self.confidences, self.correct, self.bins)


def f1_worked() -> F1Example:
    return F1Example(
        "Gdzie leży mleko?",
        "Where is the milk stored?",
        "chłodnia",
        "cold room",
        (
            ("Chłodnia.", "Cold room.", "correct"),
            ("Mleko leży w chłodni.", "Milk is in the cold room.", "correct"),
            ("Mleko nie leży w chłodni.", "Milk is not in the cold room.", "wrong"),
            ("Nie wiem.", "I don't know.", "abstained"),
        ),
    )


def f1_exercise() -> F1Example:
    return F1Example(
        "Który robot potrzebuje nowej baterii?",
        "Which robot needs a new battery?",
        "r-0102",
        "r-0102",
        (
            ("Nie r-0102.", "Not r-0102.", "wrong"),
            ("To jest robot r-0102.", "It is robot r-0102.", "correct"),
        ),
    )


def score_worked() -> ScoreExample:
    c, w, a = "correct", "wrong", "abstained"
    return ScoreExample(
        {"careful": (c, a, c, c, a, c, a, c), "guesser": (c, w, c, c, c, w, c, c)}, (0, 1)
    )


def score_exercise() -> ScoreExample:
    c, w, a = "correct", "wrong", "abstained"
    return ScoreExample(
        {
            "careful": (c, a, c, w, c, a, c, c, a, c),
            "guesser": (c, w, c, c, w, c, c, w, c, c),
        },
        (3,),
    )


def calibration_worked() -> CalibrationExample:
    return CalibrationExample(
        (0.95, 0.9, 0.85, 0.75, 0.6, 0.55, 0.35, 0.15),
        (True, True, False, True, True, False, False, True),
        4,
    )


THRESHOLD_PENALTIES_WORKED = (1, 9)
"""Penalties for a wrong answer whose break-even confidences the README works out."""

THRESHOLD_PENALTY_EXERCISE = 4
"""The penalty of the Part A exercise of lesson 9.4."""


LANGUAGE_EXAMPLES: dict[str, Callable[[], object]] = {
    "bigram_worked": bigram_worked,
    "bigram_exercise": bigram_exercise,
    "temperature_worked": temperature_worked,
    "temperature_exercise": temperature_exercise,
    "perplexity_worked": perplexity_worked,
    "perplexity_exercise": perplexity_exercise,
    "verdict_worked": verdict_worked,
    "verdict_exercise": verdict_exercise,
    "forms_worked": forms_worked,
    "forms_exercise": forms_exercise,
    "copy_worked": copy_worked,
    "copy_exercise": copy_exercise,
    "bpe_worked": bpe_worked,
    "bpe_exercise": bpe_exercise,
    "encode_worked": encode_worked,
    "encode_exercise": encode_exercise,
    "f1_worked": f1_worked,
    "f1_exercise": f1_exercise,
    "score_worked": score_worked,
    "score_exercise": score_exercise,
    "calibration_worked": calibration_worked,
}

LANGUAGE_EXERCISES = {name for name in LANGUAGE_EXAMPLES if name.endswith("_exercise")}
"""Examples whose results are Part A answers: blocks show them only with ``show=inputs``."""
