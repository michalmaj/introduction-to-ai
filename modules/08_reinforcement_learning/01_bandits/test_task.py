"""Self-check for lesson 8.1: multi-armed bandits.

Run from the repository root:

    uv run pytest modules/08_reinforcement_learning/01_bandits

Part A answers are compared with the course's numbers: station numbers exactly, the other
numbers within ±0.002. Part B is compared with the course's numbers where the result is
fixed (the estimates, UCB1, the bookkeeping of run_bandit with scripted stations) and
checked for properties every correct implementation has where it is random: how often
epsilon_greedy chooses each station, that only the given generator is used, that UCB1
through run_bandit finds the best station, and that no function changes its arguments.
"""

import math
import random

import pytest

from introai.reinforcement.bandits import stations
from introai.reinforcement.examples import (
    epsilon_exercise,
    estimate_exercise,
    regret_exercise,
    ucb_exercise,
)
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 3_000_000  # lines executed in task.py during one call


def guarded(impl, name, thunk):
    """Run thunk() (which calls impl.<name>). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return thunk()
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except ZeroDivisionError:
        unvisited = "A station that has not been visited yet (count 0) is chosen first."
        step = "Without alpha the step is 1 / count, and count is at least 1."
        hint = {"ucb1": unvisited, "update_estimate": step}.get(name, f"{unvisited} {step}")
        failure = f"{name} divided by zero. {hint}"
    except (IndexError, KeyError, TypeError, ValueError, AttributeError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}) on an ordinary case. Estimates "
            "and counts are lists with one entry per station; stations are numbered from 0; "
            "a strategy is called as choose(estimates, counts, rng)."
        )
        # math.log(0): Python 3.12 says "math domain error", 3.14 "expected a positive input".
        if any(text in str(error) for text in ("math domain error", "expected a positive input")):
            failure = (
                f"{name} raised ValueError ({error}): ln t needs t ≥ 1, so while a station "
                "has count 0, ucb1 returns that station before it uses the formula."
            )
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). Is "
            "there a loop that never ends?"
        )
    pytest.fail(failure, pytrace=False)


def run(impl, name, *args):
    return guarded(impl, name, lambda: getattr(impl, name)(*args))


def raises_value_error(impl, name, *args):
    """True when impl.<name>(*args) raises ValueError; a hint otherwise."""
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            got = getattr(impl, name)(*args)
    except ValueError:
        return True
    except NotImplementedError as error:
        failure = str(error)
    except Exception as error:  # noqa: BLE001 — any other crash becomes the hint
        failure = f"{name} raised {type(error).__name__} ({error}): raise a ValueError"
    else:
        return got
    pytest.fail(failure, pytrace=False)


def station(impl, name, got, k):
    """A station number from 0 to k − 1, or a hint."""
    if isinstance(got, bool) or not isinstance(got, int) or not 0 <= got < k:
        pytest.fail(f"{name} returned {got!r}: return a station number from 0 to {k - 1}",
                    pytrace=False)  # fmt: skip
    return got


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    est, eps, ucb, reg = estimate_exercise(), epsilon_exercise(), ucb_exercise(), regret_exercise()
    numbers = {
        "MEAN_AFTER_5": est.means()[-1],
        "CONSTANT_STEP_AFTER_5": est.constant_step()[-1],
        "P_GREEDY": eps.probabilities()[eps.greedy()],
        "P_OTHER": eps.epsilon / len(eps.estimates),
        "UCB_STATION_2": ucb.scores(math.sqrt(2))[2],
        "REGRET": reg.cumulative()[-1],
    }
    stations_ = {
        "GREEDY_STATION": eps.greedy(),
        "CHOICE_SQRT2": ucb.choice(math.sqrt(2)),
        "CHOICE_HALF": ucb.choice(0.5),
    }
    wrong = 0
    for name, expected in numbers.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int | float):
            pytest.fail(f"Part A: {name} is a number such as 0.123", pytrace=False)
        wrong += abs(value - expected) > 0.002
    for name, expected in stations_.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int):
            pytest.fail(f"Part A: {name} is a station number such as 4", pytrace=False)
        wrong += value != expected
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 9 answers are not right yet. The mean divides by the "
            "number of rewards; the constant step starts from 0; the random draw of "
            "ε-greedy includes the greedy station; t is the number of charges so far; regret "
            "adds up the best chance minus the chance of the station chosen.",
            pytrace=False,
        )


# --- Part B: update_estimate --------------------------------------------------------------


def check_update(impl, args, expected, hint):
    got = run(impl, "update_estimate", *args)
    if isinstance(got, bool) or not isinstance(got, int | float):
        pytest.fail(f"update_estimate{args} returned {got!r}: return a number", pytrace=False)
    if abs(got - expected) > 1e-9:
        pytest.fail(f"update_estimate{args} returned {got!r}, expected {expected!r}. {hint}",
                    pytrace=False)  # fmt: skip


MEAN_HINT = (
    "Without alpha the step is 1 / count, so after count rewards the estimate is their mean."
)
ALPHA_HINT = "With alpha the step is alpha: estimate + alpha · (reward − estimate)."


def test_update_estimate_examples(impl):
    check_update(impl, (0.0, 1, 1), 1.0, MEAN_HINT)
    check_update(impl, (0.3, 1, 0), 0.0, MEAN_HINT)
    estimate = 0.0
    for count, reward in enumerate([0, 1, 0, 0, 1, 1], 1):
        mean = sum([0, 1, 0, 0, 1, 1][:count]) / count
        check_update(impl, (estimate, count, reward), mean, MEAN_HINT)
        estimate = mean
    check_update(impl, (0.0, 1, 1, 0.5), 0.5, ALPHA_HINT)
    check_update(impl, (0.4, 7, 1, 0.1), 0.46, ALPHA_HINT)
    check_update(impl, (0.8, 2, 0, 0.5), 0.4, ALPHA_HINT)


def test_update_estimate_rejects_a_count_below_one(impl):
    for args in ((0.0, 0, 1), (0.5, -1, 0), (0.0, 0, 1, 0.1)):
        got = raises_value_error(impl, "update_estimate", *args)
        if got is not True:
            pytest.fail(
                f"update_estimate{args} returned {got!r}: a count below 1 raises a "
                "ValueError (count includes the reward being added)",
                pytrace=False,
            )


# --- Part B: epsilon_greedy ---------------------------------------------------------------


def test_epsilon_greedy_examples(impl):
    cases = [
        ([0.9, 0.0, 0.0], [3, 0, 0], 1.0, 1, "the first unvisited station comes first, even "
         "with ε = 1"),
        ([0.0, 0.0], [0, 0], 0.0, 0, "the first unvisited station comes first"),
        ([0.2, 0.9, 0.4], [2, 1, 3], 0.0, 1, "with ε = 0 the highest estimate wins"),
        ([0.6, 0.1, 0.4], [5, 5, 5], 0.0, 0, "with ε = 0 the highest estimate wins"),
    ]  # fmt: skip
    for seed in range(5):
        for estimates, counts, epsilon, expected, why in cases:
            got = run(impl, "epsilon_greedy", estimates, counts, epsilon, random.Random(seed))
            if station(impl, "epsilon_greedy", got, len(estimates)) != expected:
                pytest.fail(
                    f"epsilon_greedy({estimates}, {counts}, {epsilon}, rng) returned {got}, "
                    f"expected {expected}: {why}",
                    pytrace=False,
                )


def test_epsilon_greedy_breaks_ties_by_number(impl):
    for estimates, expected in (([0.3, 0.6, 0.6, 0.1], 1), ([0.7, 0.2, 0.7], 0)):
        got = run(impl, "epsilon_greedy", estimates, [1] * len(estimates), 0.0, random.Random(0))
        if station(impl, "epsilon_greedy", got, len(estimates)) != expected:
            pytest.fail(
                f"epsilon_greedy({estimates}, …, 0.0, rng) returned {got}, expected "
                f"{expected}: a tie goes to the lowest station number",
                pytrace=False,
            )


def shares(impl, estimates, epsilon, seed, n=20_000):
    rng = random.Random(seed)
    counts = [3] * len(estimates)

    def draw():
        return [impl.epsilon_greedy(estimates, counts, epsilon, rng) for _ in range(n)]

    picks = guarded(impl, "epsilon_greedy", draw)
    for p in set(picks):
        station(impl, "epsilon_greedy", p, len(estimates))
    return [picks.count(i) / n for i in range(len(estimates))]


def test_epsilon_greedy_frequencies(impl):
    estimates = [0.50, 0.30, 0.80, 0.45, 0.65]
    got = shares(impl, estimates, 0.3, seed=1)
    expected = [0.06, 0.06, 0.76, 0.06, 0.06]
    if any(abs(g - e) > (0.02 if e > 0.5 else 0.01) for g, e in zip(got, expected)):
        pytest.fail(
            f"with ε = 0.3 and five stations, epsilon_greedy chose them in the shares "
            f"{[round(g, 3) for g in got]}; expected about {expected}. With probability ε it "
            "draws any of the five stations (the best one too), otherwise it takes the best.",
            pytrace=False,
        )
    got = shares(impl, estimates, 1.0, seed=2)
    if any(abs(g - 0.2) > 0.02 for g in got):
        pytest.fail(
            f"with ε = 1 epsilon_greedy chose the stations in the shares "
            f"{[round(g, 3) for g in got]}; expected about 0.2 each",
            pytrace=False,
        )


def test_epsilon_greedy_uses_only_the_given_rng(impl):
    estimates, counts = [0.5, 0.3, 0.8], [2, 2, 2]

    def sequence(seed):
        rng = random.Random(seed)
        return guarded(impl, "epsilon_greedy", lambda: [
            impl.epsilon_greedy(estimates, counts, 0.5, rng) for _ in range(200)
        ])  # fmt: skip

    random.seed(11)
    before = random.getstate()
    first = sequence(3)
    if random.getstate() != before:
        pytest.fail("epsilon_greedy used Python's global random module: use only the rng you "
                    "are given", pytrace=False)  # fmt: skip
    if sequence(3) != first:
        pytest.fail("epsilon_greedy gave different choices for the same seed", pytrace=False)
    if sequence(4) == first:
        pytest.fail("epsilon_greedy gave the same choices for different seeds: draw with the "
                    "rng", pytrace=False)  # fmt: skip


# --- Part B: ucb1 -------------------------------------------------------------------------


UCB_HINT = (
    "UCB1 is estimate + c · √(ln t / count), where t = sum(counts) is the number of charges "
    "so far and count is the station's own count."
)


def check_ucb(impl, estimates, counts, c, expected, why=UCB_HINT):
    args = (estimates, counts) if c is None else (estimates, counts, c)
    got = run(impl, "ucb1", *args)
    if station(impl, "ucb1", got, len(estimates)) != expected:
        shown = "" if c is None else f", {c}"
        pytest.fail(f"ucb1({estimates}, {counts}{shown}) returned {got}, expected {expected}. "
                    f"{why}", pytrace=False)  # fmt: skip


def test_ucb1_examples(impl):
    check_ucb(impl, [0.6, 2 / 3, 0.5], [5, 3, 2], None, 2,
              UCB_HINT + " The default c is √2.")  # fmt: skip
    check_ucb(impl, [0.6, 2 / 3, 0.5], [5, 3, 2], 0.5, 1)
    check_ucb(impl, [0.2, 0.8, 0.5], [9, 1, 1], 0.0, 1, "with c = 0 UCB1 is greedy")
    check_ucb(impl, [0.9, 0.1], [1000, 1], 10.0, 1,
              "with a large c the bonus of a rarely visited station wins")  # fmt: skip
    check_ucb(impl, [0.86, 0.13], [3, 1], math.sqrt(2), 0,
              UCB_HINT + " Here ln 4 is right; ln 5 would choose station 1.")  # fmt: skip
    check_ucb(impl, [0.83, 0.25], [6, 2], None, 1,
              UCB_HINT + " Here t = 6 + 2 = 8; the number of stations (2) or the largest "
              "count (6) would choose station 0.")  # fmt: skip


def test_ucb1_tries_every_station_first(impl):
    check_ucb(impl, [0.9, 0.1, 0.5], [4, 0, 0], None, 1,
              "a station with count 0 is chosen first, the lowest number first")  # fmt: skip
    check_ucb(impl, [0.0, 0.0, 0.0], [0, 0, 0], 0.5, 0,
              "a station with count 0 is chosen first, the lowest number first")  # fmt: skip


def test_ucb1_breaks_ties_by_number(impl):
    tie = "Two stations tie for the largest value here, and a tie goes to the lowest number. "
    check_ucb(impl, [0.5, 0.6, 0.5], [2, 4, 2], None, 0, tie + UCB_HINT)
    check_ucb(impl, [0.1, 0.5, 0.2, 0.5], [3, 3, 3, 3], 1.0, 1, tie + UCB_HINT)


# --- Part B: run_bandit -------------------------------------------------------------------


class ScriptedStations:
    """Each station returns its own fixed outcomes, in order; it ignores the rng."""

    def __init__(self, outcomes):
        self.outcomes = [list(o) for o in outcomes]
        self.calls = []

    def __len__(self):
        return len(self.outcomes)

    def charge(self, station, rng):
        self.calls.append((station, rng))
        if not self.outcomes[station]:
            raise IndexError(f"station {station} was charged more often than the script allows")
        return self.outcomes[station].pop(0)


def spy(choices, seen):
    script = iter(choices)

    def choose(estimates, counts, rng):
        seen.append((list(estimates), list(counts), rng))
        for choice in script:
            return choice
        pytest.fail(
            f"run_bandit called the strategy {len(seen)} times, more than the number of steps "
            f"({len(seen) - 1}): make exactly `steps` charges",
            pytrace=False,
        )

    return choose


def test_run_bandit_bookkeeping(impl):
    test_update_estimate_examples(impl)
    rng = random.Random(0)
    seen = []
    script = [0, 1, 0, 0, 1]
    s = ScriptedStations([[1, 0, 1], [0, 1]])
    got = run(impl, "run_bandit", s, spy(script, seen), 5, rng)
    if not isinstance(got, tuple | list) or len(got) != 2:
        pytest.fail(f"run_bandit returned {got!r}: return (choices, rewards), two lists",
                    pytrace=False)  # fmt: skip
    choices, rewards = got
    if list(choices) != script or list(rewards) != [1, 0, 0, 1, 1]:
        pytest.fail(f"run_bandit returned choices {choices!r} and rewards {rewards!r}; "
                    f"expected {script} and [1, 0, 0, 1, 1]: record each chosen station and "
                    "the reward stations.charge returned", pytrace=False)  # fmt: skip
    counts = [c for _, c, _ in seen]
    if counts != [[0, 0], [1, 0], [1, 1], [2, 1], [3, 1]]:
        pytest.fail(f"the strategy saw the counts {counts}; expected [[0, 0], [1, 0], [1, 1], "
                    "[2, 1], [3, 1]]: after each charge add 1 to the count of the station "
                    "chosen", pytrace=False)  # fmt: skip
    estimates = [e for e, _, _ in seen]
    expected = [[0, 0], [1, 0], [1, 0], [0.5, 0], [2 / 3, 0]]
    if any(abs(a - b) > 1e-9 for row, exp in zip(estimates, expected) for a, b in zip(row, exp)):
        pytest.fail(f"the strategy saw the estimates {estimates}; expected the means of the "
                    f"rewards so far, {expected}: start from 0.0 and update the chosen "
                    "station with update_estimate", pytrace=False)  # fmt: skip
    if any(r is not rng for _, _, r in seen) or any(r is not rng for _, r in s.calls):
        pytest.fail("run_bandit must pass its own rng to the strategy and to stations.charge",
                    pytrace=False)  # fmt: skip
    seen = []
    run(impl, "run_bandit", ScriptedStations([[1, 1, 0]]), spy([0, 0, 0], seen), 3, rng, 0.5)
    got = [e[0] for e, _, _ in seen]
    if any(abs(a - b) > 1e-9 for a, b in zip(got, [0.0, 0.5, 0.75])):
        pytest.fail(f"with alpha = 0.5 the strategy saw the estimates {got}; expected [0.0, "
                    "0.5, 0.75]: pass alpha on to update_estimate", pytrace=False)  # fmt: skip
    got = run(impl, "run_bandit", ScriptedStations([[1]]), spy([], []), 0, rng)
    if not isinstance(got, tuple | list) or [list(x) for x in got] != [[], []]:
        pytest.fail(f"run_bandit with 0 steps returned {got!r}, expected ([], [])", pytrace=False)


def test_run_bandit_finds_the_best_station(impl):
    test_update_estimate_examples(impl)
    test_ucb1_tries_every_station_first(impl)
    test_ucb1_examples(impl)
    found = 0
    for seed in range(20):
        strategy = lambda e, n, r: impl.ucb1(e, n, 0.5)  # noqa: E731
        got = run(impl, "run_bandit", stations(), strategy, 1000, random.Random(seed))
        if not isinstance(got, tuple | list) or len(got) != 2:
            pytest.fail(f"run_bandit returned {got!r:.80}: return (choices, rewards), two lists",
                        pytrace=False)  # fmt: skip
        choices = got[0]
        last = list(choices[-200:])
        found += max(range(5), key=last.count) == 2
    if found < 16:
        pytest.fail(
            f"with ucb1 (c = 0.5) and run_bandit, the robot charged mostly at the best station "
            f"in the last 200 of 1000 charges in only {found} of 20 runs (expected at least "
            "16). Check that run_bandit updates the estimate of the station it charged at.",
            pytrace=False,
        )


def test_inputs_unchanged(impl):
    estimates, counts = [0.4, 0.9, 0.9], [2, 0, 3]
    run(impl, "epsilon_greedy", estimates, counts, 0.5, random.Random(0))
    run(impl, "ucb1", estimates, counts, 1.0)
    counts[1] = 1
    run(impl, "epsilon_greedy", estimates, counts, 0.5, random.Random(0))
    run(impl, "ucb1", estimates, counts, 1.0)
    if estimates != [0.4, 0.9, 0.9] or counts != [2, 1, 3]:
        pytest.fail("a function changed the list it was given: read estimates and counts, "
                    "do not sort or modify them", pytrace=False)  # fmt: skip


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
