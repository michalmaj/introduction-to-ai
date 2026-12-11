"""Many bandit runs at once with NumPy, for the experiments of lesson 8.1.

The rules are those of ``introai.reinforcement.reference`` (unvisited stations first, the
lowest number first; ties to the lowest number; *t* is the number of charges so far), but
the random numbers come from NumPy, so single runs differ from the reference while the
averages agree. The tests check that agreement.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from introai.reinforcement.bandits import FREE_PROBABILITIES, Change


@dataclass(frozen=True)
class BanditStats:
    """Averages over many runs of one strategy.

    - ``regret``: the mean cumulative regret after each charge;
    - ``best_share_last_100``: how often the last 100 charges went to the station that is
      best at the end;
    - ``stuck_share``: the share of runs whose most frequent station in the last 100
      charges is not the best one at the end;
    - ``run_regrets``: the total regret of each run.
    """

    regret: tuple[float, ...]
    best_share_last_100: float
    stuck_share: float
    run_regrets: tuple[float, ...]


def bandit_stats(
    strategy: tuple[str, float | None],
    steps: int,
    runs: int,
    seed: int,
    *,
    probabilities: Sequence[float] = FREE_PROBABILITIES,
    change: Change | None = None,
    alpha: float | None = None,
) -> BanditStats:
    """Run ``runs`` independent robots for ``steps`` charges each.

    ``strategy`` is ``("epsilon", ε)``, ``("ucb", c)`` or ``("thompson", None)``.
    ``change`` is ``(after_charges, station, new_probability)``; ``alpha`` a constant step.
    """
    kind, parameter = strategy
    if kind not in ("epsilon", "ucb", "thompson"):
        raise ValueError(f"unknown strategy {kind!r}; use 'epsilon', 'ucb' or 'thompson'")
    if kind == "thompson" and alpha is not None:
        raise ValueError("Thompson sampling counts successes: it cannot use a constant alpha")
    rng = np.random.default_rng(seed)
    p = np.array(probabilities, dtype=float)
    k = len(p)
    rows = np.arange(runs)
    estimates = np.zeros((runs, k))
    counts = np.zeros((runs, k), dtype=int)
    wins = np.zeros((runs, k), dtype=int)
    last = np.zeros((runs, k), dtype=int)
    total = np.zeros(runs)
    curve = np.zeros(steps)
    for t in range(steps):
        if change is not None and t == change[0]:
            p[change[1]] = change[2]
        if kind == "thompson":
            choice = rng.beta(1 + wins, 1 + counts - wins).argmax(axis=1)
        else:
            if kind == "epsilon":
                explore = rng.random(runs) < float(parameter or 0.0)
                drawn = rng.integers(0, k, runs)
                choice = np.where(explore, drawn, estimates.argmax(axis=1))
            else:
                with np.errstate(divide="ignore", invalid="ignore"):
                    log_t = np.log(np.maximum(counts.sum(axis=1), 1))[:, None]
                    scores = estimates + float(parameter or 0.0) * np.sqrt(log_t / counts)
                choice = np.nan_to_num(scores, nan=np.inf).argmax(axis=1)
            unvisited = counts == 0
            choice = np.where(unvisited.any(axis=1), unvisited.argmax(axis=1), choice)
        reward = (rng.random(runs) < p[choice]).astype(int)
        counts[rows, choice] += 1
        wins[rows, choice] += reward
        step = 1.0 / counts[rows, choice] if alpha is None else alpha
        estimates[rows, choice] += step * (reward - estimates[rows, choice])
        total += p.max() - p[choice]
        curve[t] = total.mean()
        if t >= steps - 100:
            last[rows, choice] += 1
    best = int(p.argmax())
    window = min(100, steps)
    return BanditStats(
        regret=tuple(float(x) for x in curve),
        best_share_last_100=float(last[:, best].sum() / (runs * window)) if window else 0.0,
        stuck_share=float((last.argmax(axis=1) != best).mean()),
        run_regrets=tuple(float(x) for x in total),
    )
