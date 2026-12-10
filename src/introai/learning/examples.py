"""Small examples of module 7: worked examples and Part A exercises.

The generated blocks (``introai.authoring.learning_blocks``) and the lesson tests read
them from here, so the numbers in the READMEs, the answers and the tests stay the same.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class KnnExample:
    """A few robots with two measurements, a new robot, and the log's statistics."""

    robots: tuple[tuple[tuple[float, float], str], ...]
    query: tuple[float, float]
    feature_names: tuple[str, str]
    means: tuple[float, float]
    deviations: tuple[float, float]


@dataclass(frozen=True)
class EvaluationExample:
    """True and predicted labels of a few robots, in the same order."""

    actual: tuple[str, ...]
    predicted: tuple[str, ...]


@dataclass(frozen=True)
class CvExample:
    """Validation accuracy of each k (``ks``) on each fold: ``folds[i][j]`` for ``ks[i]``."""

    ks: tuple[int, ...]
    folds: tuple[tuple[float, ...], ...]

    def means(self) -> list[float]:
        return [sum(row) / len(row) for row in self.folds]

    def best(self) -> tuple[int, float]:
        """The k with the highest mean (the first on a tie) and that mean."""
        means = self.means()
        i = means.index(max(means))
        return self.ks[i], means[i]


@dataclass(frozen=True)
class PerceptronExample:
    """Examples in the order the perceptron reads them, and the learning rate."""

    examples: tuple[tuple[tuple[int, ...], int], ...]
    rate: float = 1.0


@dataclass(frozen=True)
class KMeansExample:
    """Pick points and the starting stations, as (row, col)."""

    points: tuple[tuple[float, float], ...]
    centroids: tuple[tuple[float, float], ...]


@dataclass(frozen=True)
class SplitExample:
    """Robots with two measurements, their names, and the candidate splits to compare,
    as (feature, threshold) pairs."""

    examples: tuple[tuple[tuple[float, float], str], ...]
    feature_names: tuple[str, str]
    candidates: tuple[tuple[int, float], ...]


def knn_worked() -> KnnExample:
    """Motor temperature and speed: raw units pick a healthy robot, standardized ones not."""
    return KnnExample(
        robots=(
            ((57.0, 1.52), "wait"),
            ((61.5, 1.31), "reduce_load"),
            ((44.0, 1.49), "wait"),
            ((55.0, 1.28), "reduce_load"),
            ((60.0, 1.55), "wait"),
            ((47.0, 1.33), "wait"),
        ),
        query=(58.0, 1.30),
        feature_names=("motor_temp", "speed"),
        means=(47.0, 1.47),
        deviations=(8.0, 0.12),
    )


def knn_exercise() -> KnnExample:
    """Part A of lesson 7.1: voltage and charging time."""
    return KnnExample(
        robots=(
            ((25.10, 64.0), "wait"),
            ((24.20, 88.0), "replace_battery"),
            ((24.45, 61.0), "replace_battery"),
            ((25.30, 67.0), "wait"),
            ((24.90, 98.0), "repair_charger"),
            ((25.00, 57.0), "wait"),
        ),
        query=(24.30, 66.0),
        feature_names=("voltage", "charge_minutes"),
        means=(25.0, 61.0),
        deviations=(0.5, 10.0),
    )


def evaluation_worked() -> EvaluationExample:
    return EvaluationExample(
        actual=(
            "wait",
            "replace_battery",
            "wait",
            "reduce_load",
            "wait",
            "wait",
            "reduce_load",
            "wait",
            "repair_charger",
            "wait",
        ),
        predicted=(
            "wait",
            "replace_battery",
            "wait",
            "wait",
            "reduce_load",
            "wait",
            "reduce_load",
            "wait",
            "wait",
            "wait",
        ),
    )


def evaluation_exercise() -> EvaluationExample:
    """Part A of lesson 7.2, exercise 1."""
    return EvaluationExample(
        actual=(
            "wait",
            "wait",
            "reduce_load",
            "wait",
            "replace_battery",
            "wait",
            "reduce_load",
            "wait",
            "wait",
            "repair_charger",
            "wait",
            "reduce_load",
        ),
        predicted=(
            "wait",
            "wait",
            "wait",
            "wait",
            "replace_battery",
            "reduce_load",
            "reduce_load",
            "wait",
            "wait",
            "wait",
            "wait",
            "wait",
        ),
    )


def cv_worked() -> CvExample:
    """Example numbers for practice, not a measurement."""
    return CvExample(
        ks=(1, 5, 15, 51),
        folds=((0.88, 0.86, 0.87), (0.90, 0.91, 0.89), (0.92, 0.90, 0.91), (0.89, 0.90, 0.88)),
    )


def cv_exercise() -> CvExample:
    """Part A of lesson 7.2, exercise 2 (example numbers for practice)."""
    return CvExample(
        ks=(1, 3, 9, 25),
        folds=((0.86, 0.90, 0.88), (0.91, 0.89, 0.92), (0.93, 0.90, 0.91), (0.92, 0.91, 0.90)),
    )


def perceptron_worked() -> PerceptronExample:
    """Standardized (temperature, speed) of four robots; 1 = overloaded."""
    return PerceptronExample(examples=(((-2, -1), 0), ((1, -2), 1), ((0, -1), 0), ((1, 0), 1)))


def perceptron_exercise() -> PerceptronExample:
    """Part A of lesson 7.3, exercise 3."""
    return PerceptronExample(examples=(((1, 1), 0), ((1, -1), 1), ((1, -2), 1), ((0, -1), 0)))


def band_worked() -> list:
    """The band network: 1 when 50 < motor temperature ≤ 60 (with the step activation)."""
    return [[((1.0,), -50.0), ((1.0,), -60.0)], [((1.0, -1.0), -0.5)]]


def kmeans_worked() -> KMeansExample:
    """Two stations: a tie in the first assignment, a change in the second."""
    points = ((1, 1), (2, 1), (1, 3), (5, 5), (6, 6), (6, 4), (1, 5), (2, 5))
    return KMeansExample(
        points=tuple((float(r), float(c)) for r, c in points),
        centroids=((1.0, 1.0), (5.0, 5.0)),
    )


def kmeans_exercise() -> KMeansExample:
    """Part A of lesson 7.4."""
    points = ((1, 1), (1, 3), (2, 2), (2, 7), (5, 5), (6, 6), (5, 7), (6, 2))
    return KMeansExample(
        points=tuple((float(r), float(c)) for r, c in points),
        centroids=((1.0, 2.0), (6.0, 5.0)),
    )


def split_worked() -> SplitExample:
    """Speed and charging time of six robots."""
    return SplitExample(
        examples=(
            ((1.50, 58.0), "wait"),
            ((1.38, 104.0), "repair_charger"),
            ((1.47, 62.0), "wait"),
            ((1.33, 96.0), "repair_charger"),
            ((1.52, 66.0), "wait"),
            ((1.36, 60.0), "replace_battery"),
        ),
        feature_names=("speed", "charge_minutes"),
        candidates=((0, 1.425), (1, 81.0)),
    )


def split_exercise() -> SplitExample:
    """Part A of lesson 7.5: motor temperature and voltage of eight robots."""
    return SplitExample(
        examples=(
            ((45.0, 25.2), "wait"),
            ((62.0, 25.0), "reduce_load"),
            ((48.0, 24.0), "replace_battery"),
            ((64.0, 25.1), "reduce_load"),
            ((44.0, 25.3), "wait"),
            ((50.0, 24.1), "replace_battery"),
            ((47.0, 25.0), "wait"),
            ((63.0, 24.9), "wait"),
        ),
        feature_names=("motor_temp", "voltage"),
        candidates=((0, 56.0), (1, 24.5)),
    )


@dataclass(frozen=True)
class RegressionExample:
    """Points (x, y) for one feature and the rate of one gradient step from 0."""

    points: tuple[tuple[float, float], ...]
    rate: float


def regression_worked() -> RegressionExample:
    """Four short routes: length in tens of metres, energy in Wh."""
    return RegressionExample(points=((1.0, 1.0), (2.0, 3.0), (4.0, 4.0), (5.0, 6.0)), rate=0.05)


def regression_exercise() -> RegressionExample:
    """Part A of lesson 7.6: three points."""
    return RegressionExample(points=((1.0, 2.0), (2.0, 3.0), (3.0, 5.0)), rate=0.1)


@dataclass(frozen=True)
class GenomeExample:
    """A genome and the layer sizes of its network."""

    genome: tuple[float, ...]
    sizes: tuple[int, ...]


def genome_worked() -> GenomeExample:
    """A 2–2–1 network whose hidden neurons copy x₁ and x₂ and whose output is OR."""
    return GenomeExample(genome=(1, 0, -0.5, 0, 1, -0.5, 1, 1, -0.5), sizes=(2, 2, 1))


def genome_exercise() -> GenomeExample:
    """Part A of lesson 7.7: a 2–2–1 network to decode and run on XOR by hand."""
    return GenomeExample(genome=(2, 1, -1, 1, 1, -2, 1, -1, 0), sizes=(2, 2, 1))


@dataclass(frozen=True)
class MinutesExample:
    """Robots as (action, label) pairs: the repair chosen and the right repair."""

    pairs: tuple[tuple[str, str], ...]


def minutes_worked() -> MinutesExample:
    """Four robots: a right repair, an unneeded one, a missed fault and a full service."""
    return MinutesExample(
        pairs=(
            ("replace_battery", "replace_battery"),
            ("repair_charger", "wait"),
            ("wait", "reduce_load"),
            ("full_service", "repair_charger"),
        )
    )


def minutes_exercise() -> MinutesExample:
    """Part A of lesson 7.7: five robots."""
    return MinutesExample(
        pairs=(
            ("reduce_load", "wait"),
            ("wait", "replace_battery"),
            ("full_service", "reduce_load"),
            ("replace_battery", "full_service"),
            ("reduce_load", "reduce_load"),
        )
    )


LEARNING_EXAMPLES: dict[str, Callable[[], object]] = {
    "knn_worked": knn_worked,
    "knn_exercise": knn_exercise,
    "evaluation_worked": evaluation_worked,
    "evaluation_exercise": evaluation_exercise,
    "cv_worked": cv_worked,
    "cv_exercise": cv_exercise,
    "perceptron_worked": perceptron_worked,
    "perceptron_exercise": perceptron_exercise,
    "band_worked": band_worked,
    "kmeans_worked": kmeans_worked,
    "kmeans_exercise": kmeans_exercise,
    "split_worked": split_worked,
    "split_exercise": split_exercise,
    "regression_worked": regression_worked,
    "regression_exercise": regression_exercise,
    "genome_worked": genome_worked,
    "genome_exercise": genome_exercise,
    "minutes_worked": minutes_worked,
    "minutes_exercise": minutes_exercise,
}

LEARNING_EXERCISES = {
    "knn_exercise",
    "evaluation_exercise",
    "cv_exercise",
    "perceptron_exercise",
    "kmeans_exercise",
    "split_exercise",
    "regression_exercise",
    "genome_exercise",
    "minutes_exercise",
}
"""Examples whose results are Part A answers: blocks show them only with ``show=inputs``."""
