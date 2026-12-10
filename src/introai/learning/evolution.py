"""Neuroevolution support (lesson 7.7): minutes lost, a linear repair classifier, a
softmax baseline and the XOR loss.

A repair costs minutes of work; a robot that still has a fault after it loses a shift,
``DOWNTIME`` minutes. The labels of the service log say which faults a robot has:
``wait`` none, ``full_service`` two or more (fixed only by a full service), every other
label one fault, fixed by its own repair or by a full service. The costs are those of
lesson 6.3 (``introai.probability.decision``).

The linear classifier has 25 genes in the order of ``decode(genome, (4, 5))``: for each
repair, four weights and a bias. Its action is the repair with the largest score, the
first one (in ``LABELS`` order) on a tie.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from introai.learning.robots import LABELS
from introai.probability.decision import DOWNTIME as _DOWNTIME
from introai.probability.decision import REPAIRS

REPAIR_COSTS: dict[str, float] = {name: REPAIRS[name].cost for name in LABELS}
"""Minutes of work of each repair."""

DOWNTIME: float = _DOWNTIME
"""Minutes lost when a robot still has a fault after its repair."""


def _fixed(action: str, label: str) -> bool:
    return label == "wait" or action == "full_service" or action == label


def minutes_table(costs: dict[str, float], downtime: float) -> dict[str, dict[str, float]]:
    """``table[action][label]``: the repair's cost, plus ``downtime`` when a fault remains."""
    return {
        action: {
            label: costs[action] + (0 if _fixed(action, label) else downtime) for label in LABELS
        }
        for action in LABELS
    }


MINUTES: dict[str, dict[str, float]] = minutes_table(REPAIR_COSTS, DOWNTIME)
"""``MINUTES[action][label]``: the minutes lost when a robot with that label gets that
repair."""


def _array(table: dict[str, dict[str, float]]) -> np.ndarray:
    return np.array([[table[a][label] for label in LABELS] for a in LABELS])


_TABLE = _array(MINUTES)


def as_arrays(
    examples: Sequence[tuple[Sequence[float], str]],
    mean: Sequence[float],
    deviation: Sequence[float],
) -> tuple[np.ndarray, np.ndarray]:
    """Standardized measurements (n × 4) and the labels as indices into ``LABELS``."""
    x = (np.array([f for f, _ in examples], dtype=float) - np.asarray(mean)) / np.asarray(deviation)
    y = np.array([LABELS.index(label) for _, label in examples])
    return x, y


def _scores(genome: Sequence[float], x: np.ndarray) -> np.ndarray:
    table = np.asarray(genome, dtype=float).reshape(len(LABELS), x.shape[1] + 1)
    return x @ table[:, :-1].T + table[:, -1]


def linear_actions(genome: Sequence[float], x: np.ndarray) -> list[str]:
    """The repair of each robot: the largest score, the first on a tie."""
    return [LABELS[i] for i in np.argmax(_scores(genome, x), axis=1)]


def fast_minutes_lost(
    genome: Sequence[float],
    x: np.ndarray,
    y: np.ndarray,
    table: dict[str, dict[str, float]] | None = None,
) -> float:
    """The mean minutes lost by the linear classifier ``genome`` (NumPy), with ``MINUTES``
    or another ``minutes_table``."""
    minutes = _TABLE if table is None else _array(table)
    return float(minutes[np.argmax(_scores(genome, x), axis=1), y].mean())


def train_softmax(x: np.ndarray, y: np.ndarray, epochs: int, rate: float) -> list[float]:
    """Softmax regression trained by full-batch gradient descent on the cross-entropy,
    from zeros. Returns the 25 genes of the linear classifier."""
    k, m = len(LABELS), x.shape[1]
    weights, bias = np.zeros((k, m)), np.zeros(k)
    targets = np.eye(k)[y]
    for _ in range(epochs):
        z = x @ weights.T + bias
        z -= z.max(axis=1, keepdims=True)
        p = np.exp(z)
        p /= p.sum(axis=1, keepdims=True)
        d = (p - targets) / len(y)
        weights -= rate * d.T @ x
        bias -= rate * d.sum(axis=0)
    return [float(v) for v in np.hstack([weights, bias[:, None]]).ravel()]


def xor_loss(network: list) -> float:
    """Σ (output − target)² of a sigmoid network over the four XOR inputs."""
    from introai.learning.network import XOR_INPUTS, XOR_TARGETS, sigmoid
    from introai.learning.reference import forward

    return sum((forward(network, x, sigmoid)[0] - t) ** 2 for x, t in zip(XOR_INPUTS, XOR_TARGETS))
