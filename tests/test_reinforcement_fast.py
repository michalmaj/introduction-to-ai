import math
import random
import statistics

import pytest

from introai.reinforcement.bandits import FREE_PROBABILITIES, queue_change, regret_curve, stations
from introai.reinforcement.bandits import thompson as thompson_choice
from introai.reinforcement.fast import BanditStats, bandit_stats
from introai.reinforcement.reference import epsilon_greedy, run_bandit, ucb1

STRATEGIES = {
    ("epsilon", 0.0): lambda e, n, r: epsilon_greedy(e, n, 0.0, r),
    ("epsilon", 0.1): lambda e, n, r: epsilon_greedy(e, n, 0.1, r),
    ("ucb", math.sqrt(2)): lambda e, n, r: ucb1(e, n, math.sqrt(2)),
    ("thompson", None): thompson_choice,
}


def reference_runs(strategy, runs, steps, make=stations, alpha=None):
    regrets, stuck = [], 0
    for seed in range(runs):
        s = make()
        choices, _ = run_bandit(s, STRATEGIES[strategy], steps, random.Random(seed), alpha)
        regrets.append(regret_curve(make(), choices)[-1])
        final = make().probabilities_at(steps - 1)
        best = final.index(max(final))
        stuck += max(range(len(s)), key=choices[-100:].count) != best
    return regrets, stuck / runs


def agree(fast: BanditStats, regrets, stuck, runs):
    se = math.sqrt(
        statistics.variance(fast.run_regrets) / len(fast.run_regrets)
        + statistics.variance(regrets) / len(regrets)
    )
    assert abs(statistics.mean(fast.run_regrets) - statistics.mean(regrets)) < 3 * se + 1e-9
    p = (fast.stuck_share + stuck) / 2
    se_p = math.sqrt(p * (1 - p) * (1 / len(fast.run_regrets) + 1 / runs))
    assert abs(fast.stuck_share - stuck) < 3 * se_p + 0.01


@pytest.mark.parametrize("strategy", list(STRATEGIES))
def test_fast_runs_agree_with_the_reference(strategy):
    fast = bandit_stats(strategy, 1000, 1000, seed=0)
    regrets, stuck = reference_runs(strategy, 200, 1000)
    agree(fast, regrets, stuck, 200)


def test_fast_runs_agree_with_the_reference_after_the_queue_change():
    fast = bandit_stats(("epsilon", 0.1), 1000, 1000, seed=1, change=(500, 2, 0.30), alpha=0.1)
    regrets, stuck = reference_runs(("epsilon", 0.1), 200, 1000, make=queue_change, alpha=0.1)
    agree(fast, regrets, stuck, 200)


def test_bandit_stats_shape_and_reproducibility():
    stats = bandit_stats(("ucb", 0.5), 300, 50, seed=3)
    assert len(stats.regret) == 300 and len(stats.run_regrets) == 50
    assert stats.regret[-1] == pytest.approx(statistics.mean(stats.run_regrets))
    assert all(b >= a - 1e-12 for a, b in zip(stats.regret, stats.regret[1:]))
    assert 0.0 <= stats.best_share_last_100 <= 1.0 and 0.0 <= stats.stuck_share <= 1.0
    assert bandit_stats(("ucb", 0.5), 300, 50, seed=3) == stats
    assert bandit_stats(("ucb", 0.5), 300, 50, seed=4) != stats


def test_the_story_of_the_lesson():
    greedy = bandit_stats(("epsilon", 0.0), 1000, 1000, seed=0)
    eps = bandit_stats(("epsilon", 0.1), 1000, 1000, seed=0)
    ucb_small = bandit_stats(("ucb", 0.5), 1000, 1000, seed=0)
    assert 0.35 < greedy.stuck_share < 0.55
    assert eps.stuck_share < greedy.stuck_share
    assert ucb_small.regret[-1] < eps.regret[-1] < greedy.regret[-1]
    assert FREE_PROBABILITIES.index(max(FREE_PROBABILITIES)) == 2


def test_bad_strategies_are_rejected():
    with pytest.raises(ValueError, match="strategy"):
        bandit_stats(("softmax", 1.0), 10, 10, seed=0)
    with pytest.raises(ValueError, match="alpha"):
        bandit_stats(("thompson", None), 10, 10, seed=0, alpha=0.1)
