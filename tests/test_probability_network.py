import random

import pytest

from introai.probability.network import (
    NETWORKS_DIR,
    BayesNet,
    Node,
    parse_network,
    perturbed,
    random_network,
    read_network,
    robot_diagnostics,
)

SMALL = """\
# a comment
rain
    0.2

sprinkler | rain   # a comment after the header
    T 0.01
    F 0.4

wet | sprinkler rain
    T T 0.99
    T F 0.9
    F T 0.8
    F F 0.0
"""


def test_parse_network_reads_nodes_in_file_order():
    net = parse_network(SMALL)
    assert net.variables == ["rain", "sprinkler", "wet"]
    assert net["rain"] == Node("rain", (), {(): 0.2})
    assert net["sprinkler"].parents == ("rain",)
    assert net["sprinkler"].cpt == {(True,): 0.01, (False,): 0.4}
    assert net["wet"].parents == ("sprinkler", "rain")
    assert net["wet"].cpt[(False, True)] == 0.8
    assert len(net) == 3 and "wet" in net and "snow" not in net


def test_rows_may_come_in_any_order():
    text = "a\n  0.5\nb | a\n  F 0.3\n  T 0.6\n"
    assert parse_network(text)["b"].cpt == {(True,): 0.6, (False,): 0.3}


@pytest.mark.parametrize(
    "text, line, message",
    [
        ("a\n  0.5\nb | c\n  T 0.1\n  F 0.2\n", 3, "unknown parent 'c'"),
        ("b | a\n  T 0.1\n  F 0.2\na\n  0.5\n", 1, "'a' must come before 'b'"),
        ("a\n  0.5\nb | a\n  T 0.1\n", 3, "missing row F"),
        ("a\n  0.5\nb | a\n  T 0.1\n  T 0.2\n  F 0.3\n", 5, "repeated row T"),
        ("a\n  1.5\n", 2, r"outside \[0, 1\]"),
        ("a\n  -0.1\n", 2, r"outside \[0, 1\]"),
        ("a\n  x\n", 2, "probability"),
        ("a\n  0.5\nb | a\n  X 0.1\n  F 0.2\n", 4, "T or F"),
        ("a\n  0.5\nb | a\n  T F 0.1\n  F 0.2\n", 4, "1 value"),
        ("a\n  0.5\na\n  0.4\n", 3, "'a' is defined twice"),
        ("  0.5\n", 1, "row before"),
        ("a\n", 1, "missing row"),
        ("a\n  0.5\n  0.6\n", 3, "repeated row"),
        ("a | a\n  T 0.1\n  F 0.2\n", 1, "own parent"),
        ("a\n  0.5\nb | a a\n  T T 0.1\n  F F 0.2\n", 3, "twice"),
        ("a b\n  0.5\n", 1, "header"),
        ("a |\n  0.5\n", 1, "header"),
        ("", None, "no nodes"),
    ],
)
def test_bad_networks_are_rejected_with_a_line_number(text, line, message):
    with pytest.raises(ValueError, match=message) as error:
        parse_network(text)
    if line is not None:
        assert str(error.value).startswith(f"line {line}:")


def test_bayes_net_checks_nodes_built_in_code():
    a = Node("a", (), {(): 0.5})
    with pytest.raises(ValueError, match="before"):
        BayesNet([Node("b", ("a",), {(True,): 0.1, (False,): 0.2}), a])
    with pytest.raises(ValueError, match="rows"):
        BayesNet([a, Node("b", ("a",), {(True,): 0.1})])
    with pytest.raises(ValueError, match="twice"):
        BayesNet([a, a])
    with pytest.raises(ValueError, match=r"\[0, 1\]"):
        BayesNet([Node("a", (), {(): 2.0})])


def test_read_network_and_the_diagnostics_network(tmp_path):
    path = tmp_path / "net.txt"
    path.write_text(SMALL)
    assert read_network(path).variables == ["rain", "sprinkler", "wet"]
    net = robot_diagnostics()
    assert (NETWORKS_DIR / "robot_diagnostics.txt").is_file()
    assert net.variables == [
        "battery_worn",
        "charger_fault",
        "motor_overload",
        "power_fault",
        "battery_light_red",
        "charging_slow",
        "robot_slow",
        "motor_hot",
    ]
    assert net["battery_worn"].cpt == {(): 0.05}
    assert net["robot_slow"].parents == ("power_fault", "motor_overload")
    assert net["robot_slow"].cpt == {
        (True, True): 0.95,
        (True, False): 0.70,
        (False, True): 0.80,
        (False, False): 0.05,
    }
    assert net["charging_slow"].cpt[(False, True)] == 0.90
    assert net["power_fault"].cpt[(False, False)] == 0.01
    assert net["motor_hot"].cpt == {(True,): 0.70, (False,): 0.05}


def test_random_networks_are_topological_but_not_alphabetical():
    rng = random.Random(0)
    for n in (5, 10, 14):
        net = random_network(n, 3, rng)
        assert len(net.variables) == n
        assert net.variables != sorted(net.variables)
        seen = set()
        for name in net.variables:
            node = net[name]
            assert set(node.parents) <= seen and len(node.parents) <= 3
            assert len(node.cpt) == 2 ** len(node.parents)
            assert all(0 < p < 1 for p in node.cpt.values())
            seen.add(name)
    assert random_network(8, 2, random.Random(3)).variables == (
        random_network(8, 2, random.Random(3)).variables
    )


def test_some_random_parents_are_not_in_topological_order():
    rng = random.Random(1)
    nets = [random_network(10, 3, rng) for _ in range(5)]
    position = [{v: i for i, v in enumerate(net.variables)} for net in nets]
    assert any(
        [pos[p] for p in net[v].parents] != sorted(pos[p] for p in net[v].parents)
        for net, pos in zip(nets, position)
        for v in net.variables
    )


def test_perturbed_changes_tables_within_the_spread_and_keeps_the_structure():
    net = robot_diagnostics()
    other = perturbed(net, 0.2, random.Random(0))
    assert other.variables == net.variables
    changed = 0
    for name in net.variables:
        assert other[name].parents == net[name].parents
        for row, p in net[name].cpt.items():
            q = other[name].cpt[row]
            assert 0 <= q <= 1
            assert abs(q - p) <= 0.2 * p + 1e-12
            changed += q != p
    assert changed > 10
    assert net["battery_worn"].cpt == {(): 0.05}  # the original is unchanged
