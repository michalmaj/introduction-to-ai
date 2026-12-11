import random

import pytest

from introai.reinforcement.bandits import (
    FREE_PROBABILITIES,
    WAIT_MINUTES,
    ChargingStations,
    minutes_waited,
    queue_change,
    regret_curve,
    stations,
    thompson,
)


def test_the_default_stations():
    s = stations()
    assert FREE_PROBABILITIES == (0.45, 0.60, 0.75, 0.65, 0.35)
    assert WAIT_MINUTES == 20
    assert len(s) == 5
    assert s.probabilities_at(0) == FREE_PROBABILITIES


def test_charge_follows_the_probabilities():
    s = ChargingStations((0.2, 0.9))
    rng = random.Random(3)
    free = [sum(s.charge(i, rng) for _ in range(20_000)) / 20_000 for i in range(2)]
    assert free[0] == pytest.approx(0.2, abs=0.015)
    assert free[1] == pytest.approx(0.9, abs=0.015)
    assert s.charges == 40_000


def test_charge_draws_once_per_charge():
    s = ChargingStations((0.5,))
    rng = random.Random(1)
    got = [s.charge(0, rng) for _ in range(10)]
    check = random.Random(1)
    assert got == [1 if check.random() < 0.5 else 0 for _ in range(10)]


def test_charge_rejects_unknown_stations():
    s = stations()
    with pytest.raises(ValueError, match="station"):
        s.charge(5, random.Random(0))
    with pytest.raises(ValueError, match="station"):
        s.charge(-1, random.Random(0))


def test_bad_probabilities_are_rejected():
    with pytest.raises(ValueError):
        ChargingStations((0.5, 1.2))
    with pytest.raises(ValueError):
        ChargingStations(())
    with pytest.raises(ValueError):
        ChargingStations((0.5,), changes=((10, 1, 0.3),))


def test_queue_change():
    s = queue_change()
    assert s.probabilities_at(499) == FREE_PROBABILITIES
    assert s.probabilities_at(500) == (0.45, 0.60, 0.30, 0.65, 0.35)
    rng = random.Random(0)
    for _ in range(500):
        s.charge(2, rng)
    assert s.probabilities == (0.45, 0.60, 0.30, 0.65, 0.35)
    s.reset()
    assert s.charges == 0
    assert s.probabilities == FREE_PROBABILITIES


def test_regret_curve():
    s = ChargingStations((0.5, 0.8, 0.6))
    curve = regret_curve(s, [0, 1, 2, 2, 1, 2, 2, 2])
    assert curve == pytest.approx([0.3, 0.3, 0.5, 0.7, 0.7, 0.9, 1.1, 1.3])
    assert regret_curve(s, []) == []


def test_regret_curve_follows_a_change():
    s = ChargingStations((0.5, 0.8), changes=((2, 1, 0.1),))
    # charges 0 and 1 see (0.5, 0.8); charges 2 and 3 see (0.5, 0.1)
    assert regret_curve(s, [0, 0, 0, 1]) == pytest.approx([0.3, 0.6, 0.6, 1.0])


def test_thompson_prefers_the_better_record():
    rng = random.Random(4)
    picks = [thompson([0.9, 0.1], [10, 10], rng) for _ in range(1000)]
    assert picks.count(0) > 990


def test_thompson_explores_an_uncertain_station():
    rng = random.Random(5)
    picks = [thompson([0.6, 0.0], [50, 1], rng) for _ in range(2000)]
    assert 0.05 < picks.count(1) / 2000 < 0.5


def test_minutes_waited():
    assert minutes_waited([1, 0, 0, 1, 0]) == 60
    assert minutes_waited([]) == 0
