import pytest

from introai.logic.rules import (
    DIAGNOSES,
    Rule,
    final_conclusions,
    observations,
    parse_rule,
    read_rules,
    robot_diagnostics,
)


def test_parse_rule():
    assert parse_rule("a & b => c") == Rule(("a", "b"), "c")
    assert parse_rule("  power_fault=>call_service  ") == Rule(("power_fault",), "call_service")
    assert str(Rule(("a", "b"), "c")) == "a & b => c"


@pytest.mark.parametrize(
    "line", ["a & b", "=> c", "a & => c", "a & a => c", "a => b => c", "a b => c"]
)
def test_bad_rules_are_rejected(line):
    with pytest.raises(ValueError, match="rule"):
        parse_rule(line)


def test_read_rules_skips_comments_and_blank_lines(tmp_path):
    path = tmp_path / "rules.txt"
    path.write_text("# a comment\n\na & b => c  # why\nc => d\n")
    assert read_rules(path) == [Rule(("a", "b"), "c"), Rule(("c",), "d")]


def test_observations_are_the_symbols_no_rule_concludes():
    rules = [Rule(("a", "b"), "c"), Rule(("c", "e"), "d")]
    assert observations(rules) == ["a", "b", "e"]


def test_final_conclusions_are_the_conclusions_no_rule_uses_in_file_order():
    rules = [Rule(("a",), "c"), Rule(("c",), "z"), Rule(("b",), "c"), Rule(("c", "b"), "y")]
    assert final_conclusions(rules) == ["z", "y"]
    assert final_conclusions(robot_diagnostics()) == DIAGNOSES


def test_robot_diagnostics():
    rules = robot_diagnostics()
    assert len(rules) == 22
    assert len(observations(rules)) == 17
    concluded = {r.conclusion for r in rules}
    assert set(DIAGNOSES) <= concluded
    assert len(DIAGNOSES) == 10
    assert DIAGNOSES[0] == "replace_battery"
    # every diagnosis is concluded by exactly one rule from one fault
    for goal in DIAGNOSES:
        assert [len(r.premises) for r in rules if r.conclusion == goal] == [1]
