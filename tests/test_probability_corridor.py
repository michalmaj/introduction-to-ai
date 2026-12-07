import random

import pytest

from introai.probability.corridor import (
    CORRIDORS_DIR,
    Corridor,
    FilterRun,
    Sensor,
    sample_step,
    simulate,
    warehouse_loop,
)
from introai.probability.examples import corridor_exercise, corridor_worked
from introai.probability.reference import predict, update

MOTION = {0: 0.05, 1: 0.9, 2: 0.05}
SENSOR = Sensor(0.9, 0.05)


def test_corridor_from_text():
    corridor = Corridor.from_text("..S.S\n")
    assert corridor.n == 5
    assert corridor.stations == (2, 4)
    assert str(corridor) == "..S.S"
    assert corridor == Corridor(5, [4, 2])


def test_corridor_text_skips_comments_and_blank_lines():
    corridor = Corridor.from_text("# a short loop\n\n  .S..  # stations: one\n\n")
    assert corridor == Corridor(4, [1])


def test_a_corridor_may_have_no_station():
    corridor = Corridor.from_text("....")
    assert corridor.stations == ()
    assert corridor.likelihood(True, SENSOR) == [0.05] * 4


@pytest.mark.parametrize(
    "text, message",
    [
        ("", "no cells"),
        ("# only a comment\n", "no cells"),
        ("..X.", "line 1: 'X'"),
        ("..S\n.S.", "line 2: a corridor is one line"),
    ],
)
def test_corridor_text_errors(text, message):
    with pytest.raises(ValueError, match=message):
        Corridor.from_text(text)


@pytest.mark.parametrize(
    "n, stations, message",
    [(0, [], "at least one cell"), (3, [3], "outside"), (3, [-1], "outside"), (3, [1, 1], "twice")],
)
def test_corridor_checks_its_cells(n, stations, message):
    with pytest.raises(ValueError, match=message):
        Corridor(n, stations)


def test_warehouse_loop():
    corridor = warehouse_loop()
    assert corridor.n == 20
    assert corridor.stations == (3, 4, 10)
    assert str(corridor) == "...SS.....S........."
    assert corridor == Corridor.from_file(CORRIDORS_DIR / "warehouse_loop.txt")


def test_likelihood_of_each_reading():
    corridor = Corridor.from_text("S..S")
    assert corridor.likelihood(True, SENSOR) == [0.9, 0.05, 0.05, 0.9]
    assert corridor.likelihood(False, SENSOR) == pytest.approx([0.1, 0.95, 0.95, 0.1])


@pytest.mark.parametrize("hit, false_alarm", [(1.2, 0.1), (0.9, -0.1)])
def test_sensor_probabilities_lie_in_0_1(hit, false_alarm):
    with pytest.raises(ValueError, match="outside"):
        Sensor(hit, false_alarm)


def test_sample_step_follows_the_motion_model():
    rng = random.Random(3)
    steps = [sample_step({0: 0.25, 1: 0.5, 3: 0.25}, rng) for _ in range(4000)]
    assert set(steps) == {0, 1, 3}
    assert steps.count(1) / len(steps) == pytest.approx(0.5, abs=0.03)
    assert sample_step({2: 1.0}, rng) == 2


@pytest.mark.parametrize("motion", [{}, {1: 0.5, 2: 0.4}, {1: 1.2, 2: -0.2}])
def test_sample_step_needs_a_distribution(motion):
    with pytest.raises(ValueError, match="motion"):
        sample_step(motion, random.Random(0))


def test_simulate_is_reproducible_with_a_seed():
    a = simulate(warehouse_loop(), MOTION, SENSOR, 30, random.Random(5))
    b = simulate(warehouse_loop(), MOTION, SENSOR, 30, random.Random(5))
    assert a == b
    c = simulate(warehouse_loop(), MOTION, SENSOR, 30, random.Random(6))
    assert c != a


def test_simulate_runs_the_filter_on_the_robot():
    corridor = warehouse_loop()
    run = simulate(corridor, MOTION, SENSOR, 40, random.Random(7), start=18)
    assert isinstance(run, FilterRun)
    assert run.positions[0] == 18
    assert len(run.positions) == len(run.beliefs) == 41
    assert len(run.readings) == 40
    assert run.beliefs[0] == [1 / 20] * 20
    for t in range(1, 41):
        assert (run.positions[t] - run.positions[t - 1]) % 20 in MOTION
        expected = update(
            predict(run.beliefs[t - 1], MOTION), corridor.likelihood(run.readings[t - 1], SENSOR)
        )
        assert run.beliefs[t] == pytest.approx(expected)
    # the robot passes stations, and the sensor sees most of them
    at_station = [
        run.readings[t - 1] for t in range(1, 41) if run.positions[t] in corridor.stations
    ]
    assert at_station and sum(at_station) >= len(at_station) // 2


def test_simulate_uses_the_functions_it_is_given():
    calls = []

    def my_predict(belief, motion):
        calls.append("predict")
        return predict(belief, motion)

    def my_update(belief, likelihood):
        calls.append("update")
        return update(belief, likelihood)

    simulate(warehouse_loop(), MOTION, SENSOR, 3, random.Random(1), my_predict, my_update)
    assert calls == ["predict", "update"] * 3


def test_simulate_rejects_a_bad_start():
    with pytest.raises(ValueError, match="start"):
        simulate(warehouse_loop(), MOTION, SENSOR, 3, random.Random(1), start=20)


def test_confident_step():
    run = FilterRun(
        positions=[0, 1, 2, 3],
        readings=[False, True, False],
        beliefs=[[0.25] * 4, [0.4, 0.6, 0, 0], [0.1, 0.05, 0.85, 0.0], [0, 0, 0.1, 0.9]],
    )
    assert run.most_likely() == [0, 1, 2, 3]
    assert run.confident_step(0.8) == (2, True)
    assert run.confident_step(0.5) == (1, True)
    assert run.confident_step(0.95) is None
    wrong = FilterRun([0, 1], [True], [[0.5, 0.5], [0.9, 0.1]])
    assert wrong.confident_step(0.8) == (1, False)


# --- predict and update (lesson 6.4) -----------------------------------------------------


@pytest.mark.parametrize(
    "belief, motion, expected",
    [
        ([1, 0, 0, 0], {1: 1.0}, [0, 1, 0, 0]),
        ([0, 0, 0, 1], {1: 1.0}, [1, 0, 0, 0]),  # around the loop
        ([0, 0, 1, 0], {2: 1.0}, [1, 0, 0, 0]),
        ([0, 1, 0, 0], {5: 1.0}, [0, 0, 1, 0]),  # n + 1 is one step
        ([0.2, 0.3, 0.5, 0], {0: 1.0}, [0.2, 0.3, 0.5, 0]),
        ([0.5, 0.5, 0, 0], {0: 0.5, 1: 0.5}, [0.25, 0.5, 0.25, 0]),  # two cells into one
        ([0, 0, 0.4, 0.6], {0: 0.1, 1: 0.8, 2: 0.1}, [0.52, 0.06, 0.04, 0.38]),
    ],
)
def test_predict(belief, motion, expected):
    assert predict(belief, motion) == pytest.approx(expected)


def test_predict_keeps_the_sum_and_its_input():
    rng = random.Random(4)
    for _ in range(50):
        n = rng.randint(1, 12)
        belief = [rng.random() for _ in range(n)]
        total = sum(belief)
        belief = [b / total for b in belief]
        before = list(belief)
        steps = rng.sample(range(-2, 2 * n + 2), min(3, 2 * n + 4))
        weights = [rng.random() for _ in steps]
        motion = {s: w / sum(weights) for s, w in zip(steps, weights)}
        assert sum(predict(belief, motion)) == pytest.approx(1)
        assert belief == before


def test_update():
    assert update([0.25] * 4, [0.9, 0.1, 0.1, 0.9]) == pytest.approx([0.45, 0.05, 0.05, 0.45])
    assert update([0.5, 0.5, 0, 0], [0.2, 0.6, 0.9, 0.9]) == pytest.approx([0.25, 0.75, 0, 0])
    assert update([0.1, 0.2, 0.7], [0, 0, 1]) == pytest.approx([0, 0, 1])
    belief, likelihood = [0.5, 0.5], [0.9, 0.3]
    update(belief, likelihood)
    assert belief == [0.5, 0.5] and likelihood == [0.9, 0.3]
    with pytest.raises(ValueError, match="0"):
        update([0.5, 0.5, 0], [0, 0, 1])


def test_the_corridor_examples():
    worked, exercise = corridor_worked(), corridor_exercise()
    assert str(worked.corridor) == "S....." and worked.events == ["station", "move", "no station"]
    assert worked.motion == {0: 0.2, 1: 0.8} and worked.sensor == Sensor(0.9, 0.1)
    rounded = [[round(b, 3) for b in belief] for belief in worked.beliefs()]
    assert rounded == [
        [0.167] * 6,
        [0.643] + [0.071] * 5,
        [0.186, 0.529] + [0.071] * 4,
        [0.025, 0.633] + [0.086] * 4,
    ]
    assert str(exercise.corridor) == ".SS.." and exercise.motion == {1: 0.7, 2: 0.3}
    assert exercise.sensor == Sensor(0.8, 0.1)
    rounded = [[round(b, 3) for b in belief] for belief in exercise.beliefs()]
    assert rounded[1:] == [
        [0.053, 0.421, 0.421, 0.053, 0.053],
        [0.053, 0.053, 0.311, 0.421, 0.163],
        [0.073, 0.016, 0.096, 0.587, 0.227],
    ]
    final = exercise.beliefs()[-1]
    assert max(range(5), key=final.__getitem__) == 3


def test_example_beliefs_use_the_functions_they_are_given():
    calls = []
    corridor_worked().beliefs(
        lambda b, m: calls.append("p") or predict(b, m),
        lambda b, lik: calls.append("u") or update(b, lik),
    )
    assert calls == ["u", "p", "u"]


def test_the_warehouse_loop_localizes_the_robot():
    """The story of lesson 6.4, measured on the reference filter."""
    corridor, rng = warehouse_loop(), random.Random(11)
    found = [simulate(corridor, MOTION, SENSOR, 120, rng).confident_step(0.8) for _ in range(60)]
    reached = [f for f in found if f]
    assert len(reached) >= 55
    assert sum(not right for _, right in reached) <= len(reached) // 3
    symmetric = Corridor.from_text("S....S....S....S....")
    runs = [simulate(symmetric, MOTION, SENSOR, 120, rng) for _ in range(20)]
    # four equal stretches: the belief stays split over (at least) four cells
    assert all(max(max(b) for b in run.beliefs) <= 0.25 + 1e-9 for run in runs)
