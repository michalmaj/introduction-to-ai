"""Helpers for testing CSP code: comparing domains without caring about value order."""

from __future__ import annotations

from collections.abc import Iterable, Mapping


def domains_as_sets(domains: Mapping[object, Iterable]) -> dict[object, set]:
    """The same domains with each one as a set, so that order does not matter."""
    return {var: set(values) for var, values in domains.items()}


def describe_domain_difference(expected: Mapping, got: Mapping) -> str:
    """One concrete difference between two sets of domains, or ``""`` when they agree.

    The message names a variable and one value that is missing or should not be there.
    """
    expected, got = domains_as_sets(expected), domains_as_sets(got)
    for var in expected:
        if var not in got:
            return f"there is no domain for {var!r}"
    for var in got:
        if var not in expected:
            return f"{var!r} should not be a variable"
    for var, values in expected.items():
        missing = [v for v in values if v not in got[var]]
        if missing:
            return f"the domain of {var!r} is missing {_first(missing)!r}"
        extra = [v for v in got[var] if v not in values]
        if extra:
            return f"the domain of {var!r} contains {_first(extra)!r}, which should not be there"
    return ""


def _first(values: list):
    try:
        return sorted(values)[0]
    except TypeError:
        return values[0]


def canonical(csp, variables=None):
    """The same CSP with its variables in the given order and every domain sorted.

    Two correct models of one problem then lead a deterministic search the same
    way, whatever order their author chose. Variables of ``csp`` that are not in
    ``variables`` keep their place after the listed ones; a domain whose values
    cannot be compared keeps its order.
    """
    from introai.csp import CSP

    order = [v for v in (variables or ()) if v in csp.domains]
    order += [v for v in csp.variables if v not in order]
    domains = {}
    for var in order:
        try:
            domains[var] = sorted(csp.domains[var])
        except TypeError:
            domains[var] = list(csp.domains[var])
    return CSP(order, domains, csp.constraints)
