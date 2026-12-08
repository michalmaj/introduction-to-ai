import random
from statistics import mean

import pytest

from introai.learning.robots import (
    FEATURES,
    LABELS,
    MEASUREMENTS_DIR,
    UNITS,
    measure,
    measurements_test,
    measurements_train,
    read_measurements,
    sample_measurements,
    write_measurements,
)
from introai.probability.decision import FAULTS
from introai.probability.network import robot_diagnostics
from introai.probability.reference import prior_sample
from introai.probability.robots import repair_label

HEADER = "voltage,charge_minutes,speed,motor_temp,repair"


def test_features_units_and_labels():
    assert FEATURES == ("voltage", "charge_minutes", "speed", "motor_temp")
    assert set(UNITS) == set(FEATURES)
    assert LABELS == ["wait", "replace_battery", "repair_charger", "reduce_load", "full_service"]


def test_measure_rounds_like_the_log():
    rng = random.Random(3)
    network = robot_diagnostics()
    for _ in range(200):
        voltage, minutes, speed, temp = measure(prior_sample(network, rng), rng)
        assert voltage == round(voltage, 2)
        assert minutes == round(minutes) and isinstance(minutes, float)
        assert speed == round(speed, 2)
        assert temp == round(temp, 1)


def test_sample_measurements_draws_faults_from_the_network():
    rows = sample_measurements(300, random.Random(5))
    assert rows == sample_measurements(300, random.Random(5))
    # the same rng sequence: the network sample comes first, then the measurements
    rng = random.Random(5)
    network = robot_diagnostics()
    for features, label in rows[:20]:
        sample = prior_sample(network, rng)
        assert features == measure(sample, rng)
        assert label == repair_label(sample)
    assert all(len(f) == 4 and label in LABELS for f, label in rows)


def test_measurements_move_with_the_faults():
    rows = sample_measurements(3000, random.Random(7))

    def avg(label, i):
        return mean(f[i] for f, lab in rows if lab == label)

    assert avg("replace_battery", 0) < avg("wait", 0) - 0.5  # lower voltage
    assert avg("repair_charger", 1) > avg("wait", 1) + 20  # longer charging
    assert avg("reduce_load", 2) < avg("wait", 2) - 0.1  # slower
    assert avg("reduce_load", 3) > avg("wait", 3) + 10  # hotter motor
    assert FAULTS == ["battery_worn", "charger_fault", "motor_overload"]


def test_the_files_are_reproduced_by_their_seeds(tmp_path):
    train = measurements_train()
    test = measurements_test()
    assert len(train) == 2000 and len(test) == 1000
    assert sample_measurements(2000, random.Random(71)) == train
    assert sample_measurements(1000, random.Random(72)) == test
    for name, rows in [("measurements_train.csv", train), ("measurements_test.csv", test)]:
        path = tmp_path / name
        write_measurements(path, rows)
        expected = (MEASUREMENTS_DIR / name).read_text(encoding="utf-8")
        assert path.read_text(encoding="utf-8") == expected


def test_label_counts_of_the_files():
    def counts(rows):
        return [sum(1 for _, label in rows if label == lab) for lab in LABELS]

    assert counts(measurements_train()) == [1668, 87, 25, 203, 17]
    assert counts(measurements_test()) == [838, 39, 15, 102, 6]


def test_write_and_read_measurements(tmp_path):
    rows = sample_measurements(50, random.Random(2))
    path = tmp_path / "rows.csv"
    write_measurements(path, rows)
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == HEADER
    assert len(lines) == 51
    assert read_measurements(path) == rows
    assert all(isinstance(x, float) for f, _ in read_measurements(path) for x in f)


@pytest.mark.parametrize(
    "text, message",
    [
        ("", "line 1"),
        ("a,b,repair\n", "line 1"),
        (f"{HEADER}\n25.1,60,1.5,wait\n", "line 2"),
        (f"{HEADER}\n25.1,60,1.5,45.0,40,wait\n", "line 2"),
        (f"{HEADER}\n25.1,60,1.5,45.0,wait\n25.1,sixty,1.5,45.0,wait\n", "line 3"),
        (f"{HEADER}\n25.1,60,1.5,45.0,fix\n", "line 2"),
    ],
)
def test_read_measurements_errors(tmp_path, text, message):
    path = tmp_path / "bad.csv"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        read_measurements(path)


def test_read_measurements_skips_blank_lines(tmp_path):
    path = tmp_path / "ok.csv"
    path.write_text(f"{HEADER}\n25.1,60,1.5,45.0,wait\n\n", encoding="utf-8")
    assert read_measurements(path) == [((25.1, 60.0, 1.5, 45.0), "wait")]
