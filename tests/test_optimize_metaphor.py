import random

import pytest

from introai.optimize.continuous import rastrigin_problem, stations_problem
from introai.optimize.metaphor import FATIGUE, FHO_AS_PSO, KAPPA, fho, new_momentum
from introai.optimize.reference import pso, update_velocity


@pytest.mark.parametrize("seed", range(5))
def test_without_recharge_fho_is_pso(seed):
    problem = rastrigin_problem(10)
    beacon, history, evaluations = fho(problem, 30, 200, random.Random(seed))
    best, pso_history = pso(problem, 30, 200, random.Random(seed))
    assert beacon == best
    assert history == pso_history
    assert evaluations == 30 * 201


def test_the_constants_are_clerc_and_kennedys():
    assert FATIGUE == 0.7298
    assert 2 * KAPPA == pytest.approx(1.49618)


@pytest.mark.parametrize(("every", "extra"), [(5, 40), (20, 10), (200, 1)])
def test_each_recharge_costs_one_evaluation(every, extra):
    _, history, evaluations = fho(stations_problem(), 30, 200, random.Random(0), every)
    assert evaluations == 30 * 201 + extra
    assert len(history) == 201
    assert all(b <= a for a, b in zip(history, history[1:]))


def test_recharge_changes_the_run_and_is_reproducible():
    problem = rastrigin_problem(10)
    with_recharge = fho(problem, 30, 200, random.Random(1), 20)
    assert with_recharge == fho(problem, 30, 200, random.Random(1), 20)
    assert with_recharge[1] != fho(problem, 30, 200, random.Random(1))[1]


def test_the_mapping_turns_the_momentum_rule_into_the_velocity_rule():
    values = {
        "momentum": [0.5, -1.0],
        "location": [3.0, 5.0],
        "favourite_spot": [4.0, 4.0],
        "beacon": [6.0, 7.0],
        "first_mood": [0.5, 0.25],
        "second_mood": [0.1, 0.4],
        "fatigue": FATIGUE,
    }
    renamed = {FHO_AS_PSO[term]: value for term, value in values.items()}
    assert sorted(renamed) == sorted(["v", "x", "p", "g", "r1", "r2", "w"])
    expected = update_velocity(**renamed, c1=2 * KAPPA, c2=2 * KAPPA)
    assert new_momentum(**values) == pytest.approx(expected)
