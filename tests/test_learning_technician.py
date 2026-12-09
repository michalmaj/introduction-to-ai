import pytest

from introai.learning.robots import MEASUREMENTS_DIR, measurements_test
from introai.learning.technician import (
    REPAIR_ORDER,
    Technician,
    Threshold,
    explain,
    observations_of,
    parse_technician,
    read_technician,
    technician,
    technician_label,
)
from introai.logic.rules import Rule

HEALTHY = (25.1, 60.0, 1.50, 45.0)


def test_the_technicians_file():
    tech = technician()
    assert tech == read_technician(MEASUREMENTS_DIR / "technician.txt")
    assert tech.thresholds == (
        Threshold("voltage_low", "voltage", "<", 24.3),
        Threshold("charging_long", "charge_minutes", ">", 85.0),
        Threshold("motor_hot", "motor_temp", ">", 56.0),
        Threshold("robot_slow", "speed", "<", 1.45),
    )
    assert tech.rules[2] == Rule(("motor_hot", "robot_slow"), "reduce_load")
    assert len(tech.rules) == 6
    assert REPAIR_ORDER == ("full_service", "replace_battery", "repair_charger", "reduce_load")


@pytest.mark.parametrize(
    "features, observed",
    [
        (HEALTHY, []),
        ((24.3, 85.0, 1.45, 56.0), []),  # exactly at every threshold: none holds
        ((24.29, 85.1, 1.44, 56.1), ["voltage_low", "charging_long", "motor_hot", "robot_slow"]),
        ((25.0, 60.0, 1.30, 50.0), ["robot_slow"]),
    ],
)
def test_observations_hold_strictly(features, observed):
    assert observations_of(technician(), features) == observed


@pytest.mark.parametrize(
    "features, label",
    [
        (HEALTHY, "wait"),
        ((24.0, 60.0, 1.30, 45.0), "replace_battery"),
        ((25.1, 100.0, 1.50, 45.0), "repair_charger"),
        ((25.1, 60.0, 1.30, 60.0), "reduce_load"),
        ((25.1, 60.0, 1.50, 60.0), "wait"),  # hot but not slow: rule 3 needs both
        ((24.0, 100.0, 1.50, 45.0), "full_service"),
        ((24.0, 60.0, 1.30, 60.0), "full_service"),
        ((25.1, 100.0, 1.30, 60.0), "full_service"),
    ],
)
def test_technician_label(features, label):
    assert technician_label(technician(), features) == label


def test_explain_lists_the_fired_rules_in_order():
    tech = technician()
    assert explain(tech, HEALTHY) == []
    assert explain(tech, (24.0, 60.0, 1.30, 60.0)) == [
        "voltage_low => replace_battery",
        "motor_hot & robot_slow => reduce_load",
        "replace_battery & reduce_load => full_service",
    ]


def test_technician_on_the_test_log():
    rows = measurements_test()
    tech = technician()
    labels = [technician_label(tech, f) for f, _ in rows]
    right = sum(p == t for p, (_, t) in zip(labels, rows))
    assert 0.85 < right / len(rows) < 0.92


def test_observations_with_or_equal():
    tech = parse_technician(
        "cool: motor_temp <= 56\nslow: speed >= 1.45\ncool & slow => wait_more\n"
    )
    assert tech.thresholds[0] == Threshold("cool", "motor_temp", "<=", 56.0)
    assert observations_of(tech, (25.0, 60.0, 1.45, 56.0)) == ["cool", "slow"]
    assert observations_of(tech, (25.0, 60.0, 1.44, 56.1)) == []
    assert str(tech.thresholds[1]) == "slow: speed >= 1.45"


def test_parse_technician_ignores_comments_and_blank_lines():
    text = "# a comment\n\nhot: motor_temp > 60  # very hot\n\nhot => reduce_load\n"
    tech = parse_technician(text)
    assert tech == Technician(
        (Threshold("hot", "motor_temp", ">", 60.0),), (Rule(("hot",), "reduce_load"),)
    )


@pytest.mark.parametrize(
    "text, message",
    [
        ("hot: temperature > 60\nhot => reduce_load\n", "line 1"),
        ("hot: motor_temp == 60\nhot => reduce_load\n", "line 1"),
        ("hot: motor_temp > sixty\nhot => reduce_load\n", "line 1"),
        ("hot: motor_temp > 60\nhot: speed < 1\nhot => reduce_load\n", "line 2"),
        ("hot: motor_temp > 60\n\nhot =>\n", "line 3"),
        ("hot: motor_temp > 60\ncold => wait\n", "line 2"),
        ("\n", "no rules"),
    ],
)
def test_parse_technician_errors(text, message):
    with pytest.raises(ValueError, match=message):
        parse_technician(text)
