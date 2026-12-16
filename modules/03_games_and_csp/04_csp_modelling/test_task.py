"""Self-check for lesson 3.4: modelling constraint satisfaction problems.

Run from the repository root:

    uv run pytest modules/03_games_and_csp/04_csp_modelling

Your model is checked by what it allows and what it forbids: the domains must
keep exactly the starts that fit the hours and the cooling rule, valid schedules
must pass every constraint, and a schedule that breaks one rule must fail one.
At the end the course's solver runs on your model.
"""

import itertools

import pytest

from introai.csp import CSP
from introai.csp import reference as ref
from introai.csp.schedule import DAYS_DIR, DeliveryDay
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget
from introai.testing.csp import canonical
from introai.trace import TraceLimitExceeded, record

LIMIT = 300_000  # constraint checks during one search
STEP_BUDGET = 30_000_000  # lines executed in task.py during one call
RULES = ("none", "hours", "cold", "ramp", "order", "forklift")

# Valid schedules of the `small` day, each with a pair that only just fits.
SMALL_SCHEDULES = {
    "touching_on_a_ramp": {
        "D1": ("R1", 7), "D2": ("R1", 9), "D3": ("R1", 12), "D4": ("R2", 7),
        "D5": ("R2", 10), "D6": ("R2", 13), "D7": ("R3", 6), "D8": ("R3", 8),
    },
    "forklift_back_to_back": {
        "D1": ("R1", 6), "D2": ("R1", 8), "D3": ("R1", 12), "D4": ("R3", 6),
        "D5": ("R3", 9), "D6": ("R3", 11), "D7": ("R2", 12), "D8": ("R2", 8),
    },
    "order_touching": {
        "D1": ("R1", 6), "D2": ("R1", 9), "D3": ("R1", 12), "D4": ("R2", 10),
        "D5": ("R2", 8), "D6": ("R3", 13), "D7": ("R3", 11), "D8": ("R3", 6),
    },
}  # fmt: skip


def load(name: str) -> DeliveryDay:
    return DeliveryDay.from_file(DAYS_DIR / f"{name}.toml")


def build(impl, name: str) -> CSP:
    """Call impl.delivery_csp on a day and turn crashes into hints."""
    day = load(name)
    failure = None
    # pytest.fail is called after the except blocks, so the output shows only the hint
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            csp = impl.delivery_csp(day)
    except NotImplementedError:
        failure = "delivery_csp is not written yet"
    except StepBudgetExceeded:
        failure = "delivery_csp ran for too long — is there a loop that never ends?"
    except (TypeError, ValueError) as error:
        failure = f"delivery_csp({name!r} day) could not build the CSP: {error}"
    except Exception as error:  # the student's code may fail in any way
        failure = f"delivery_csp({name!r} day) raised {type(error).__name__}: {error}"
    if failure:
        pytest.fail(failure, pytrace=False)
    if not isinstance(csp, CSP):
        pytest.fail(
            f"delivery_csp must return a CSP(variables, domains, constraints), got {csp!r}",
            pytrace=False,
        )
    return csp


def guarded(impl, what: str, function, *args):
    """Run a check that calls the student's relations, with a step budget and hints."""
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return function(*args)
    except StepBudgetExceeded:
        failure = f"{what} ran for too long — does a relation loop forever?"
    except Exception as error:  # a relation may fail in any way
        failure = (
            f"{what} raised {type(error).__name__}: {error}. A relation gets two values such "
            "as ('R1', 6) and ('R2', 9)."
        )
    pytest.fail(failure, pytrace=False)


def describe(schedule: dict) -> str:
    return ", ".join(f"{name} = {value}" for name, value in schedule.items())


def broken_constraints(impl, csp: CSP, schedule: dict) -> list[str]:
    """The constraints of the student's model that reject ``schedule``, as readable text."""
    violated = guarded(impl, "checking a schedule against your constraints", csp.violated, schedule)
    return [
        f"{c.name or 'unnamed'} between {c.scope[0]} {schedule[c.scope[0]]} and "
        f"{c.scope[1]} {schedule[c.scope[1]]}"
        for c in violated
    ]


def solve(impl, name: str):
    """The reference MRV + forward checking on the student's model, made canonical."""
    day = load(name)
    csp = canonical(build(impl, name), [d.name for d in day.deliveries])
    try:
        with (
            record(LIMIT, {"check"}, keep=False),
            step_budget(impl.__file__, STEP_BUDGET),
        ):
            return ref.backtracking_search(csp, select=ref.mrv, inference=ref.forward_check)
    except TraceLimitExceeded:
        failure = (
            f"the course's solver made more than {LIMIT} constraint checks on your model of "
            f"the {name!r} day; with the reference model it needs a few thousand. Are some "
            "domains too large (rules 1–2 belong in the domains) or a constraint missing?"
        )
    except StepBudgetExceeded:
        failure = "your relations ran for too long during the search"
    except Exception as error:  # a relation may fail in any way
        failure = f"the search on your model raised {type(error).__name__}: {error}"
    pytest.fail(failure, pytrace=False)


# --- Part A: counting and checking by hand ---------------------------------------------


def test_part_a_domain_sizes(impl):
    # pytrace=False: no traceback, so pytest cannot print `expected`. Never reveal it.
    sizes = impl.DOMAIN_SIZES
    expected = {v: len(d) for v, d in ref.delivery_csp(load("mini")).domains.items()}
    if not isinstance(sizes, dict) or set(sizes) != set(expected):
        pytest.fail(
            "Part A: DOMAIN_SIZES must be a dict with the keys 'A', 'B' and 'C'", pytrace=False
        )
    if any(v is None for v in sizes.values()):
        pytest.fail("Part A: fill in DOMAIN_SIZES in task.py", pytrace=False)
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in sizes.values()):
        pytest.fail("Part A: each domain size must be a whole number", pytrace=False)
    wrong = sum(sizes[v] != expected[v] for v in expected)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 3 domain sizes are not right yet. A value is a pair "
            "(ramp, start): count the ramps a delivery may use, times the starts at which "
            "it still ends by closing time.",
            pytrace=False,
        )


def test_part_a_violations(impl):
    answers = impl.VIOLATIONS
    if not isinstance(answers, list | tuple) or len(answers) != 6:
        pytest.fail("Part A: VIOLATIONS must be a list of 6 entries", pytrace=False)
    if any(a is None for a in answers):
        pytest.fail("Part A: fill in VIOLATIONS in task.py", pytrace=False)
    if any(a not in RULES for a in answers):
        pytest.fail(f"Part A: each entry of VIOLATIONS must be one of {RULES}", pytrace=False)
    candidates = [
        {"A": ("R1", 8), "B": ("R1", 9), "C": ("R2", 10)},
        {"A": ("R1", 8), "B": ("R2", 9), "C": ("R2", 10)},
        {"A": ("R1", 8), "B": ("R2", 9), "C": ("R2", 11)},
        {"A": ("R1", 9), "B": ("R2", 8), "C": ("R2", 10)},
        {"A": ("R2", 8), "B": ("R1", 9), "C": ("R1", 10)},
        {"A": ("R1", 8), "B": ("R1", 10), "C": ("R2", 10)},
    ]
    mini = load("mini")
    expected = []
    for schedule in candidates:
        rules = [rule for rule, _ in ref.schedule_violations(mini, schedule)]
        expected.append(rules[0] if rules else "none")
    wrong = sum(a != e for a, e in zip(answers, expected))
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 6 entries in VIOLATIONS are not right yet. For each "
            "schedule check the five rules one by one; remember that a delivery ending at 10 "
            "and one starting at 10 do not overlap.",
            pytrace=False,
        )


# --- Part B: the model -----------------------------------------------------------------


@pytest.mark.parametrize("name", ["mini", "small", "peak"])
def test_variables_are_the_deliveries(impl, name):
    csp = build(impl, name)
    names = [d.name for d in load(name).deliveries]
    if set(csp.variables) != set(names):
        pytest.fail(
            f"for the {name!r} day the variables should be the delivery names {names}, got "
            f"{list(csp.variables)}",
            pytrace=False,
        )


def explain_value(day: DeliveryDay, name: str, value, present: bool) -> str:
    """Why a value should, or should not, be in a delivery's domain."""
    delivery = day.delivery(name)
    if not (isinstance(value, tuple) and len(value) == 2):
        return f"{value!r} is not a pair (ramp, start)"
    ramp_name, start = value
    ramps = {r.name: r for r in day.ramps}
    if ramp_name not in ramps:
        return f"{value!r}: the day has no ramp {ramp_name!r}"
    end = start + delivery.duration if isinstance(start, int) else None
    if present:
        if end is not None and start < day.opens:
            return f"{value!r}: {name} would start before the day opens at {day.opens} (hours)"
        if end is not None and end > day.closes:
            return (
                f"{value!r}: {name} takes {delivery.duration} h, so it would end at {end}, "
                f"after the day closes at {day.closes} (hours)"
            )
        if delivery.refrigerated and not ramps[ramp_name].refrigerated:
            return f"{value!r}: {name} is refrigerated and {ramp_name} is not (cold)"
        return f"{value!r} should not be in the domain of {name}"
    reason = f"{name} at {ramp_name} from {start} to {end} keeps the hours"
    if not ramps[ramp_name].refrigerated:
        reason += " and it is not refrigerated, so any ramp will do"
    return f"{value!r} is missing: {reason}"


@pytest.mark.parametrize("name", ["mini", "small", "peak"])
def test_domains_follow_hours_and_cooling(impl, name):
    csp = build(impl, name)
    day = load(name)
    expected = ref.delivery_csp(day).domains
    for delivery in day.deliveries:
        if delivery.name not in csp.domains:
            pytest.fail(f"there is no domain for {delivery.name}", pytrace=False)
        listed = list(csp.domains[delivery.name])
        if len(listed) != len(set(listed)):
            pytest.fail(
                f"in the {name!r} day, the domain of {delivery.name} repeats values: a domain "
                "lists each value once",
                pytrace=False,
            )
        got = set(listed)
        want = set(expected[delivery.name])
        extra = sorted(got - want, key=repr)
        missing = sorted(want - got, key=repr)
        if extra or missing:
            value, present = (extra[0], True) if extra else (missing[0], False)
            pytest.fail(
                f"in the {name!r} day, the domain of {delivery.name} is not right: "
                f"{explain_value(day, delivery.name, value, present)}. It has {len(got)} "
                f"values; it should have {len(want)}.",
                pytrace=False,
            )


def mini_solutions() -> list[dict]:
    """The 4 valid schedules of the mini day, by generate and test."""
    csp = ref.delivery_csp(load("mini"))
    schedules = (dict(zip(csp.variables, v)) for v in itertools.product(*csp.domains.values()))
    return [s for s in schedules if csp.is_solution(s)]


@pytest.mark.parametrize(
    "name, schedule",
    [("small", s) for s in SMALL_SCHEDULES.values()] + [("mini", s) for s in mini_solutions()],
    ids=[*SMALL_SCHEDULES, *(f"mini_{i}" for i in range(1, 5))],
)
def test_accepts_valid_schedules(impl, name, schedule):
    assert ref.schedule_violations(load(name), schedule) == []
    csp = build(impl, name)
    outside = [n for n, value in schedule.items() if value not in set(csp.domains.get(n, ()))]
    if outside:
        n = outside[0]
        pytest.fail(
            f"this valid schedule of the {name!r} day is rejected: {n} = {schedule[n]} is not "
            f"in its domain. Schedule: {describe(schedule)}",
            pytrace=False,
        )
    broken = broken_constraints(impl, csp, schedule)
    if broken:
        pytest.fail(
            f"this valid schedule of the {name!r} day is rejected by your constraint "
            f"{broken[0]}. Schedule: {describe(schedule)}. Two deliveries that touch (one ends "
            "at 10, the other starts at 10) do not overlap.",
            pytrace=False,
        )


def assert_rejected(impl, base: str, moved: str, value, rule: str, hint: str):
    """Move one delivery of a valid schedule so that exactly ``rule`` breaks."""
    schedule = dict(SMALL_SCHEDULES[base], **{moved: value})
    found = ref.schedule_violations(load("small"), schedule)
    assert [r for r, _ in found] == [rule], found  # the move breaks exactly this rule
    csp = build(impl, "small")
    if guarded(impl, "checking a schedule", csp.is_solution, schedule):
        a, b = found[0][1]
        pytest.fail(
            f"your model accepts a schedule of the 'small' day that breaks the {rule} rule "
            f"for {a} {schedule[a]} and {b} {schedule[b]}. {hint} "
            f"Schedule: {describe(schedule)}",
            pytrace=False,
        )


def test_rejects_two_deliveries_at_once_on_a_ramp(impl):
    assert_rejected(
        impl,
        "forklift_back_to_back",
        "D8",
        ("R2", 9),
        "ramp",
        "Two deliveries at the same ramp must not overlap in time.",
    )


@pytest.mark.parametrize(
    "moved, value",
    [("D1", ("R1", 7)), ("D4", ("R2", 11))],
    ids=["D1_before_D5", "D4_before_D6"],
)
def test_rejects_a_broken_order(impl, moved, value):
    # D1 (2 h) and D4 (3 h) differ in duration from each other and from D5 and D6, so a
    # rule that uses the wrong delivery's duration lets one of these moves through.
    assert_rejected(
        impl,
        "order_touching",
        moved,
        value,
        "order",
        "Starting first is not enough: the first delivery must END before the second "
        "starts, and its own duration decides when it ends. If the relation is a lambda "
        "built in a loop, pass the duration as a default argument (lambda x, y, d=d: ...).",
    )


def test_rejects_a_forklift_in_two_places(impl):
    assert_rejected(
        impl,
        "forklift_back_to_back",
        "D5",
        ("R3", 12),
        "forklift",
        "A forklift cannot work at two ramps at once: compare the times even when the "
        "ramps differ.",
    )


@pytest.mark.parametrize("name", ["small", "peak"])
def test_reference_solver_finds_a_valid_schedule(impl, name):
    found = solve(impl, name)
    if found is None:
        pytest.fail(
            f"the course's solver found no schedule for the {name!r} day with your model, but "
            "one exists: are some constraints too strict, or some domain values missing?",
            pytrace=False,
        )
    found = {d.name: found[d.name] for d in load(name).deliveries if d.name in found}
    problems = ref.schedule_violations(load(name), found)
    if problems:
        rule, names = problems[0]
        pytest.fail(
            f"the solver found a schedule your model allows, but it breaks the {rule} rule for "
            f"{' and '.join(names)}: {describe(found)}",
            pytrace=False,
        )


def test_no_schedule_on_an_overbooked_day(impl):
    found = solve(impl, "overbooked")
    if found is not None:
        found = {d.name: found[d.name] for d in load("overbooked").deliveries if d.name in found}
        problems = ref.schedule_violations(load("overbooked"), found)
        detail = f" It breaks the {problems[0][0]} rule." if problems else ""
        pytest.fail(
            "the 'overbooked' day has 9 hours of refrigerated deliveries and one refrigerated "
            f"ramp open for 8 hours, so no schedule exists, but your model allows "
            f"{describe(found)}.{detail}",
            pytrace=False,
        )


def test_task_does_not_import_reference_model(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: build the model yourself instead of importing the course's "
        "reference version"
    )
