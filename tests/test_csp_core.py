import pytest

from introai.csp import CSP, Constraint
from introai.trace import record


def lt(a, b):
    return a < b


def small():
    return CSP(
        ["X", "Y", "Z"],
        {"X": [1, 2, 3], "Y": (1, 2, 3), "Z": (3, 2, 1)},
        [Constraint(("X", "Y"), lt, "X < Y"), Constraint(("Y", "Z"), lt, "Y < Z")],
    )


def test_csp_keeps_variables_domains_and_constraints_in_order():
    csp = small()
    assert csp.variables == ("X", "Y", "Z")
    assert csp.domains["X"] == (1, 2, 3) and csp.domains["Z"] == (3, 2, 1)
    assert [c.name for c in csp.constraints] == ["X < Y", "Y < Z"]
    assert csp.neighbours("Y") == ("X", "Z") and csp.neighbours("X") == ("Y",)


def test_domains_are_read_only_with_a_hint():
    csp = small()
    with pytest.raises(TypeError, match=r"read-only: copy it with dict\(csp.domains\)"):
        csp.domains["X"] = (1,)
    with pytest.raises(TypeError, match="read-only"):
        del csp.domains["X"]
    copy = dict(csp.domains)
    copy["X"] = (1,)
    assert csp.domains["X"] == (1, 2, 3)


def test_duplicate_variable_is_rejected():
    with pytest.raises(ValueError, match="more than once"):
        CSP(["X", "X"], {"X": (1,)}, [])


def test_missing_or_extra_domain_is_rejected():
    with pytest.raises(ValueError, match="no domain"):
        CSP(["X", "Y"], {"X": (1,)}, [])
    with pytest.raises(ValueError, match="not a variable"):
        CSP(["X"], {"X": (1,), "Q": (1,)}, [])


@pytest.mark.parametrize("scope", [("X",), ("X", "X"), ("X", "W"), ("X", "Y", "Z")])
def test_scope_must_be_two_distinct_known_variables(scope):
    with pytest.raises(ValueError, match="narrow"):
        CSP(["X", "Y", "Z"], {v: (1, 2) for v in "XYZ"}, [Constraint(scope, lt)])


def test_unhashable_values_are_rejected_with_a_hint():
    with pytest.raises(TypeError, match=r"use tuples such as \('R1', 6\)"):
        CSP(["A"], {"A": [["R1", 6], ["R1", 7]]}, [])


def test_set_domains_are_accepted():
    csp = CSP(["A"], {"A": {("R1", 6), ("R2", 6)}}, [])
    assert set(csp.domains["A"]) == {("R1", 6), ("R2", 6)}


def test_constraints_must_be_constraint_objects():
    with pytest.raises(TypeError, match="Constraint"):
        CSP(["X", "Y"], {"X": (1,), "Y": (1,)}, [("X", "Y", lt)])


def test_satisfies_works_in_both_scope_orders():
    csp = small()
    assert csp.satisfies("X", 1, "Y", 2) and not csp.satisfies("X", 2, "Y", 1)
    assert csp.satisfies("Y", 2, "X", 1) and not csp.satisfies("Y", 1, "X", 2)


def test_satisfies_checks_every_constraint_on_a_pair():
    csp = CSP(
        ["X", "Y"],
        {"X": (1, 2, 3), "Y": (1, 2, 3)},
        [Constraint(("X", "Y"), lt), Constraint(("Y", "X"), lambda y, x: y != x + 1)],
    )
    assert csp.satisfies("X", 1, "Y", 3)
    assert not csp.satisfies("X", 1, "Y", 2)  # second constraint
    assert not csp.satisfies("Y", 2, "X", 1)
    assert csp.neighbours("X") == ("Y",)


def test_satisfies_without_a_constraint_is_true_and_counts_one_check():
    csp = small()
    with record() as trace:
        assert csp.satisfies("X", 3, "Z", 1)
    assert [e.kind for e in trace.events] == ["check"] and trace.events[0].data == {}


def test_consistent_stops_at_the_first_failure():
    csp = small()
    with record(keep=False) as trace:
        assert not csp.consistent("Y", 3, {"X": 3, "Z": 1})
    assert trace.count("check") == 1
    with record(keep=False) as trace:
        assert csp.consistent("Y", 2, {"X": 1, "Z": 3})
        assert csp.consistent("Y", 2, {})
    assert trace.count("check") == 2


def test_violated_and_is_solution_emit_no_events():
    csp = small()
    with record() as trace:
        assert [c.name for c in csp.violated({"X": 2, "Y": 1})] == ["X < Y"]
        assert csp.violated({"X": 2}) == []
        assert csp.is_solution({"X": 1, "Y": 2, "Z": 3})
        assert not csp.is_solution({"X": 1, "Y": 2})
        assert not csp.is_solution({"X": 1, "Y": 2, "Z": 4})  # not in the domain
        assert not csp.is_solution({"X": 1, "Y": 3, "Z": 3})
        assert not csp.is_solution({"X": 1, "Y": 2, "Z": 3, "W": 0})
    assert trace.events == []


def test_constraint_is_frozen():
    constraint = Constraint(("X", "Y"), lt, "X < Y")
    with pytest.raises(AttributeError):
        constraint.name = "other"


def test_domains_copy_gives_a_plain_dict():
    csp = small()
    copy = csp.domains.copy()
    assert type(copy) is dict and copy == dict(csp.domains)
    copy["X"] = (1,)
    assert csp.domains["X"] == (1, 2, 3)
