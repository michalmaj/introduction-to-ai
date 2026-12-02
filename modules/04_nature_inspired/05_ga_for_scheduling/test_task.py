"""Self-check for lesson 4.5: a genetic algorithm for scheduling.

Run from the repository root:

    uv run pytest modules/04_nature_inspired/05_ga_for_scheduling

Placements, waiting, conflicts and cost are checked exactly. Crossover and mutation are
random, so they are checked by their properties over many seeds. The genetic
algorithm in task.py is ready; it is run with your functions on the rush day, and in
at least 8 of 10 seeds it must find a valid schedule with a total waiting of at most
13 hours (the course's version: all 10, at most 12).
"""

import numbers
import random

import pytest

from introai.csp import reference as csp_reference
from introai.csp.schedule import DAYS_DIR, DeliveryDay
from introai.optimize.examples import OPTIMIZE_EXAMPLES
from introai.optimize.reference import conflicts as reference_conflicts
from introai.optimize.reference import placements as reference_placements
from introai.optimize.reference import random_schedule as reference_random_schedule
from introai.optimize.reference import waiting as reference_waiting
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget
from introai.testing.optimize import results_under_global_seeds

STEP_BUDGET = 5_000_000  # lines executed in task.py during one call
GOOD_WAITING = 13


def day(name):
    return DeliveryDay.from_file(DAYS_DIR / f"{name}.toml")


RUSH, SMALL = day("rush"), day("small")


def call(impl, name, *args, budget=STEP_BUDGET):
    """Call impl.<name>(*args); turn a missing function or an endless loop into a hint."""
    failure = None
    try:
        with step_budget(impl.__file__, budget):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except RecursionError:
        failure = f"{name} recursed too deeply — does it stop?"
    except StepBudgetExceeded:
        failure = f"{name} ran for too long — is there a loop that never ends?"
    except KeyError as error:
        failure = (
            f"{name} raised KeyError: {error}. A schedule has one entry per delivery, keyed by "
            "the delivery's name."
        )
    except TypeError as error:
        failure = (
            f"{name} raised TypeError: {error}. If something is None: a delivery without an "
            "arrival hour has arrives = None (use day.arrival(delivery)), and a delivery that "
            "needs no forklift has forklift = None."
        )
    pytest.fail(failure, pytrace=False)


def schedule_of(name, got, d):
    """``got`` as a schedule of day ``d``, or a failure with a hint."""
    names = [delivery.name for delivery in d.deliveries]
    if not isinstance(got, dict) or sorted(got) != sorted(names):
        pytest.fail(
            f"{name} returned {got!r}: a schedule is a dict with one (ramp, start) pair for "
            f"each delivery {names}",
            pytrace=False,
        )
    return {k: tuple(v) for k, v in got.items()}


def number_of(name, got):
    if not isinstance(got, numbers.Real) or isinstance(got, bool):
        pytest.fail(f"{name} returned {got!r}, not a number", pytrace=False)
    return got


# --- Part A: a schedule and a child by hand ----------------------------------------------


def test_part_a_schedule(impl):
    # pytrace=False: no traceback, so pytest cannot print `expected`. Never reveal it.
    ex = OPTIMIZE_EXAMPLES["schedule_exercise"]()
    expected = {
        "CONFLICTS": reference_conflicts(ex.day, ex.schedule),
        "WAITING": reference_waiting(ex.day, ex.schedule),
    }
    expected["COST"] = ex.weight * expected["CONFLICTS"] + expected["WAITING"]
    given = {name: getattr(impl, name) for name in expected}
    missing = [name for name, value in given.items() if value is None]
    if missing:
        pytest.fail(f"Part A: fill in {', '.join(missing)} in task.py", pytrace=False)
    if not all(isinstance(v, numbers.Real) and not isinstance(v, bool) for v in given.values()):
        pytest.fail("Part A: CONFLICTS, WAITING and COST must be numbers", pytrace=False)
    wrong = sum(given[name] != expected[name] for name in expected)
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of CONFLICTS, WAITING and COST are not right yet. A conflict is "
            "one pair that breaks the ramp, forklift or order rule; a delivery on [s, s + d) "
            "and one starting at s + d do not overlap. Waiting is start minus arrival, summed.",
            pytrace=False,
        )


def test_part_a_child(impl):
    ex = OPTIMIZE_EXAMPLES["crossover_exercise"]()
    draws = iter(ex.draws)
    child = {name: (ex.p[name] if next(draws) < 0.5 else ex.q[name]) for name in ex.p}
    child_cost = ex.weight * reference_conflicts(ex.day, child) + reference_waiting(ex.day, child)
    given, given_cost = impl.CHILD, impl.CHILD_COST
    if given is None or given_cost is None:
        pytest.fail("Part A: fill in CHILD and CHILD_COST in task.py", pytrace=False)
    if not isinstance(given, dict) or sorted(given) != sorted(child):
        pytest.fail(
            'Part A: CHILD must be a dict with A, B and C, like {"A": ("R1", 8), ...}',
            pytrace=False,
        )
    if not all(isinstance(given[name], list | tuple) and len(given[name]) == 2 for name in child):
        pytest.fail(
            'Part A: every gene of CHILD is a pair (ramp, start), like ("R1", 8)', pytrace=False
        )
    wrong = sum(tuple(given[name]) != child[name] for name in child)
    wrong += given_cost != child_cost
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 4 answers (three genes of CHILD and CHILD_COST) are not "
            "right yet. A gene comes from P when its draw is below 0.5, otherwise from Q.",
            pytrace=False,
        )


# --- Part B: placements and random schedules ---------------------------------------------


PLACEMENT_CASES = [
    ("rush", "D1"),
    ("rush", "D3"),
    ("rush", "D7"),
    ("rush", "D9"),
    ("small", "D5"),
    ("small", "D8"),
]


@pytest.mark.parametrize("day_name, delivery", PLACEMENT_CASES)
def test_placements_examples(impl, day_name, delivery):
    d = RUSH if day_name == "rush" else SMALL
    target = d.delivery(delivery)
    got = call(impl, "placements", d, target)
    if not isinstance(got, list | tuple):
        pytest.fail(f"placements returned {got!r}: return a list of (ramp, start)", pytrace=False)
    got = [tuple(item) for item in got]
    expected = reference_placements(d, target)
    if len(got) != len(set(got)) or set(got) != set(expected):
        extra = sorted(set(got) - set(expected))[:3]
        missing = sorted(set(expected) - set(got))[:3]
        pytest.fail(
            f"placements for {delivery} of the {day_name} day: "
            f"{f'should not include {extra}; ' if extra else ''}"
            f"{f'is missing {missing}; ' if missing else ''}"
            f"{'lists a pair twice; ' if len(got) != len(set(got)) else ''}"
            "a placement keeps the hours (start ≥ opens, end ≤ closes), the cold rule "
            "(refrigerated deliveries only at refrigerated ramps) and the arrival "
            "(start ≥ day.arrival(delivery)).",
            pytrace=False,
        )


def test_random_schedule_varies_with_the_seed(impl):
    seen = {d.name: set() for d in RUSH.deliveries}
    for seed in range(100):
        schedule = schedule_of(
            "random_schedule", call(impl, "random_schedule", RUSH, random.Random(seed)), RUSH
        )
        for name, gene in schedule.items():
            seen[name].add(gene)
    fixed = [name for name, genes in seen.items() if len(genes) < 3]
    if fixed:
        pytest.fail(
            f"over 100 seeds random_schedule gave {fixed[0]} only {sorted(seen[fixed[0]])}: choose "
            "each delivery's placement at random with rng.choice",
            pytrace=False,
        )


def test_random_schedule_uses_only_placements(impl):
    allowed = {d.name: set(reference_placements(RUSH, d)) for d in RUSH.deliveries}
    for seed in range(100):
        schedule = schedule_of(
            "random_schedule", call(impl, "random_schedule", RUSH, random.Random(seed)), RUSH
        )
        bad = [name for name, gene in schedule.items() if gene not in allowed[name]]
        if bad:
            pytest.fail(
                f"random_schedule put {bad[0]} at {schedule[bad[0]]}, which is not one of its "
                "placements",
                pytrace=False,
            )


# --- Part B: waiting, conflicts and cost --------------------------------------------------


def waiting_cases():
    worked = OPTIMIZE_EXAMPLES["schedule_worked"]()
    first = csp_reference.backtracking_search(
        csp_reference.delivery_csp(RUSH), csp_reference.mrv, inference=csp_reference.forward_check
    )
    cases = [(worked.day, worked.schedule), (RUSH, first)]
    cases += [(RUSH, reference_random_schedule(RUSH, random.Random(s))) for s in range(5)]
    cases += [(SMALL, reference_random_schedule(SMALL, random.Random(s))) for s in range(3)]
    return cases


def test_waiting_examples(impl):
    for d, schedule in waiting_cases():
        got = number_of("waiting", call(impl, "waiting", d, dict(schedule)))
        expected = reference_waiting(d, schedule)
        if got != expected:
            pytest.fail(
                f"waiting returned {got} for {schedule}, expected {expected}: add up start − "
                "arrival over all deliveries, with day.arrival(delivery) as the arrival (for a "
                "day without arrival hours it is the opening hour)",
                pytrace=False,
            )


def conflict_cases():
    mini = OPTIMIZE_EXAMPLES["schedule_worked"]().day
    cases = [
        (mini, {"A": ("R1", 8), "B": ("R2", 9), "C": ("R2", 9)}, "ramp, forklift and order"),
        (mini, {"A": ("R1", 8), "B": ("R2", 9), "C": ("R2", 10)}, "touching on a ramp"),
        (mini, {"A": ("R1", 8), "B": ("R1", 10), "C": ("R2", 10)}, "a forklift on two ramps"),
        (mini, {"A": ("R1", 9), "B": ("R2", 8), "C": ("R2", 10)}, "the order rule alone"),
    ]
    valid = csp_reference.backtracking_search(
        csp_reference.delivery_csp(RUSH), csp_reference.mrv, inference=csp_reference.forward_check
    )
    cases.append((RUSH, valid, "a valid schedule"))
    cases += [
        (RUSH, reference_random_schedule(RUSH, random.Random(s)), "random") for s in range(50)
    ]
    return cases


def test_conflicts_examples(impl):
    for d, schedule, label in conflict_cases():
        got = number_of("conflicts", call(impl, "conflicts", d, dict(schedule)))
        expected = reference_conflicts(d, schedule)
        if got != expected:
            pytest.fail(
                f"conflicts returned {got} for {schedule} ({label}), expected {expected}. Count "
                "each pair once per broken rule: same ramp and overlapping, same forklift and "
                "overlapping (on any ramps), and each precedence pair whose first delivery ends "
                "after the second starts. [s, s + d) and [s + d, …) do not overlap.",
                pytrace=False,
            )


def test_conflicts_ignore_deliveries_without_a_forklift(impl):
    valid = csp_reference.backtracking_search(
        csp_reference.delivery_csp(RUSH), csp_reference.mrv, inference=csp_reference.forward_check
    )
    got = number_of("conflicts", call(impl, "conflicts", RUSH, dict(valid)))
    if got != 0:
        pytest.fail(
            f"conflicts returned {got} for a valid schedule of the rush day, expected 0. Several "
            "deliveries in it need no forklift (forklift is None) and overlap at different ramps; "
            "None == None is True in Python, but deliveries without a forklift share none. "
            "Check `a.forklift is not None` before comparing.",
            pytrace=False,
        )


def test_cost_uses_the_weight(impl):
    ex = OPTIMIZE_EXAMPLES["schedule_worked"]()
    for weight, expected in ((0, 1), (1, 4), (10, 31), (1000, 3001)):
        got = number_of("cost", call(impl, "cost", ex.day, dict(ex.schedule), weight))
        if got != expected:
            pytest.fail(
                f"cost with weight {weight} returned {got} for a schedule with 3 conflicts and "
                f"waiting 1, expected {expected} = {weight} · 3 + 1",
                pytrace=False,
            )


# --- Part B: crossover and mutation ------------------------------------------------------


def two_parents(seed):
    a = reference_random_schedule(RUSH, random.Random(seed))
    b = dict(a)
    rng = random.Random(seed + 1000)
    for d in RUSH.deliveries:  # make every gene differ
        options = [p for p in reference_placements(RUSH, d) if p != a[d.name]]
        b[d.name] = rng.choice(options)
    return a, b


def test_crossover_takes_each_gene_from_a_parent(impl):
    for seed in range(20):
        a, b = two_parents(seed)
        child = schedule_of("crossover", call(impl, "crossover", a, b, random.Random(seed)), RUSH)
        bad = [n for n in child if child[n] not in (a[n], b[n])]
        if bad:
            pytest.fail(
                f"crossover gave {bad[0]} the gene {child[bad[0]]}, which neither parent has",
                pytrace=False,
            )


def test_crossover_mixes_the_parents(impl):
    from_a = dict.fromkeys((d.name for d in RUSH.deliveries), 0)
    for seed in range(200):
        a, b = two_parents(seed % 20)
        child = schedule_of("crossover", call(impl, "crossover", a, b, random.Random(seed)), RUSH)
        for n in child:
            from_a[n] += child[n] == a[n]
    for name, count in from_a.items():
        share = count / 200
        if not 0.35 <= share <= 0.65:
            pytest.fail(
                f"over 200 crossovers the gene of {name} came from the first parent in {share:.0%} "
                "of them; each gene, on its own, should come from either parent with probability "
                "½ (one draw per delivery, not one cut point for the whole schedule)",
                pytrace=False,
            )


def test_crossover_does_not_change_the_parents(impl):
    a, b = two_parents(0)
    a0, b0 = dict(a), dict(b)
    call(impl, "crossover", a, b, random.Random(0))
    if a != a0 or b != b0:
        pytest.fail(
            "crossover changed a parent. Build the child in a new dict: the parents stay in the "
            "population (one of them may be the elite).",
            pytrace=False,
        )


def test_mutate_respects_the_rate(impl):
    for seed in range(20):
        a = reference_random_schedule(RUSH, random.Random(seed))
        same = schedule_of(
            "mutate", call(impl, "mutate", RUSH, dict(a), random.Random(seed), 0.0), RUSH
        )
        if same != a:
            pytest.fail("mutate with rate 0 must leave every gene as it was", pytrace=False)
    changed_genes = 0
    for seed in range(20):
        a = reference_random_schedule(RUSH, random.Random(seed))
        new = schedule_of(
            "mutate", call(impl, "mutate", RUSH, dict(a), random.Random(seed), 1.0), RUSH
        )
        bad = [d.name for d in RUSH.deliveries if new[d.name] not in reference_placements(RUSH, d)]
        if bad:
            pytest.fail(
                f"mutate put {bad[0]} at {new[bad[0]]}, which is not one of its placements",
                pytrace=False,
            )
        changed_genes += sum(new[n] != a[n] for n in a)
    if changed_genes < 0.7 * 20 * len(RUSH.deliveries):
        pytest.fail(
            "with rate 1 mutate should draw a new placement for every delivery, but most genes "
            "stayed the same",
            pytrace=False,
        )
    low = 0
    for seed in range(200):
        a = reference_random_schedule(RUSH, random.Random(seed % 20))
        new = call(impl, "mutate", RUSH, dict(a), random.Random(seed), 0.1)
        low += sum(new[n] != a[n] for n in a)
    if low > 0.2 * 200 * len(RUSH.deliveries):
        pytest.fail(
            "with rate 0.1 mutate changed far too many genes: each delivery gets a new placement "
            "only with probability rate",
            pytrace=False,
        )


def test_mutate_does_not_change_its_input(impl):
    a = reference_random_schedule(RUSH, random.Random(5))
    a0 = dict(a)
    call(impl, "mutate", RUSH, a, random.Random(5), 1.0)
    if a != a0:
        pytest.fail(
            "mutate changed the schedule it was given. Return a new dict. In the given loop mutate "
            "only gets the child that crossover has just built, but a function that changes its "
            "argument breaks the population as soon as it is called on one of its members.",
            pytrace=False,
        )


def test_random_functions_use_only_the_given_rng(impl):
    a, b = two_parents(3)

    def everything():
        return (
            call(impl, "random_schedule", RUSH, random.Random(7)),
            call(impl, "crossover", a, b, random.Random(7)),
            call(impl, "mutate", RUSH, dict(a), random.Random(7), 0.5),
        )

    first, second = results_under_global_seeds(everything)
    if first != second:
        pytest.fail(
            "with the same rng random_schedule, crossover or mutate gave different results after "
            "random.seed changed: one of them uses the random module. Use rng.choice and "
            "rng.random.",
            pytrace=False,
        )


# --- Part B: the whole algorithm (the loop in task.py is ready) ---------------------------


def test_genetic_algorithm_schedules_the_rush_day(impl):
    # A short run under the step budget first, so an endless loop fails quickly; the full
    # runs below are not traced, because tracing every line would take minutes.
    call(impl, "genetic_algorithm", RUSH, random.Random(0), 10, 3, budget=20_000_000)
    results = []
    for seed in range(10):
        plan, _ = impl.genetic_algorithm(RUSH, random.Random(seed))
        plan = schedule_of("genetic_algorithm", plan, RUSH)
        results.append((reference_conflicts(RUSH, plan), reference_waiting(RUSH, plan)))
    good = sum(c == 0 and w <= GOOD_WAITING for c, w in results)
    if good < 8:
        pytest.fail(
            f"with your functions the genetic algorithm found a valid schedule with waiting at "
            f"most {GOOD_WAITING} in {good} of 10 seeds (conflicts, waiting: {sorted(results)}); "
            "the course's version does in all 10. Is the penalty weight used in cost, and do "
            "crossover and mutate keep every gene among the placements?",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
