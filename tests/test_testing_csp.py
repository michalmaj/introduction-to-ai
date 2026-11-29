from introai.testing.csp import describe_domain_difference, domains_as_sets


def test_domains_as_sets():
    assert domains_as_sets({"A": (1, 2), "B": [3]}) == {"A": {1, 2}, "B": {3}}


def test_difference_names_a_missing_value():
    message = describe_domain_difference({"A": {1, 2}, "B": {3}}, {"A": {1}, "B": {3}})
    assert "A" in message and "2" in message and "missing" in message


def test_difference_names_an_extra_value():
    message = describe_domain_difference({"A": {1}}, {"A": (1, ("R1", 6))})
    assert "A" in message and "('R1', 6)" in message and "should not" in message


def test_difference_names_missing_and_unexpected_variables():
    assert "B" in describe_domain_difference({"A": {1}, "B": {2}}, {"A": {1}})
    assert "Q" in describe_domain_difference({"A": {1}}, {"A": {1}, "Q": {2}})


def test_no_difference_is_an_empty_string():
    assert describe_domain_difference({"A": {1, 2}}, {"A": (2, 1)}) == ""
