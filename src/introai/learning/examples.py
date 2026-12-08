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
}

LEARNING_EXERCISES = {"knn_exercise", "evaluation_exercise", "cv_exercise", "perceptron_exercise"}
"""Examples whose results are Part A answers: blocks show them only with ``show=inputs``."""
