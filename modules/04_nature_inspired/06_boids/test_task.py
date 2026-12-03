"""Self-check for lesson 4.6: boids and emergence.

Run from the repository root:

    uv run pytest modules/04_nature_inspired/06_boids

The rules get small fleets whose answers were worked out by hand, some of them across
the edge of the loop. One step of the fleet is compared with the course's version on
robots that see each other, so the order of updates matters. Finally the whole fleet
runs: with alignment it must order itself, without alignment it must not.
"""

import math
import numbers
import random

import pytest

from introai.swarm import Hall, Robot, Rules, random_fleet
from introai.swarm import reference as course
from introai.swarm.examples import SWARM_EXAMPLES
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 2_000_000  # lines executed in task.py during one call
PART_A_TOLERANCE = 0.005
TOLERANCE = 1e-9
HINTS = {
    "alignment": "with no robots in sight return (0.0, 0.0)",
    "cohesion": "with no robots in sight return (0.0, 0.0)",
    "separation": "skip a robot on the very same spot (|d| = 0)",
    "new_velocity": "when the steering cancels the velocity exactly, keep the old one; with no "
    "robots in sight every rule gives (0.0, 0.0)",
    "step": "with no robots in sight every rule gives (0.0, 0.0), and a velocity cancelled to "
    "(0, 0) keeps its old value",
    "polarization": "divide each velocity by its own length; every robot in the tests moves",
}


def run(impl, name, *args):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except ZeroDivisionError:
        failure = f"{name} divided by zero: {HINTS.get(name, 'check every division')}"
    except RecursionError:
        failure = f"{name} recursed too deeply — does it stop?"
    except StepBudgetExceeded:
        failure = f"{name} ran for too long — is there a loop that never ends?"
    pytest.fail(failure, pytrace=False)


def vector(name, got):
    """``got`` as a pair of floats, or a failure with a hint."""
    if not isinstance(got, tuple | list) or len(got) != 2:
        pytest.fail(f"{name} returned {got!r}: it must return a pair (x, y)", pytrace=False)
    if not all(isinstance(v, numbers.Real) and not isinstance(v, bool) for v in got):
        pytest.fail(f"{name} returned {got!r}: both elements must be numbers", pytrace=False)
    return float(got[0]), float(got[1])


def fleet_of(name, got, size):
    """``got`` as a list of Robots, or a failure with a hint."""
    if not isinstance(got, list) or len(got) != size:
        pytest.fail(
            f"{name} returned {got!r:.80}: it must return a new list of {size} robots",
            pytrace=False,
        )
    if not all(isinstance(r, Robot) for r in got):
        pytest.fail(
            f"{name} must return Robot objects; hall.move(position, velocity) makes one",
            pytrace=False,
        )
    return got


def close(a, b, tol=TOLERANCE):
    return all(abs(x - y) <= tol for x, y in zip(a, b, strict=True))


def show(v):
    return "(" + ", ".join(f"{x:.4g}" for x in v) + ")"


# --- Part A ------------------------------------------------------------------------------


def exercise_answers():
    ex = SWARM_EXAMPLES["boids_exercise"]()
    near = course.neighbours(ex.hall, ex.fleet, 0, ex.rules.radius)
    seen = [ex.fleet[j] for j in near]
    me = ex.fleet[0]
    return {
        "NEIGHBOURS": near,
        "SEPARATION": course.separation(ex.hall, me, seen, ex.rules.personal_space),
        "ALIGNMENT": course.alignment(me, seen),
        "COHESION": course.cohesion(ex.hall, me, seen),
        "NEW_VELOCITY": course.new_velocity(ex.hall, ex.fleet, 0, ex.rules),
        "POLARIZATION": course.polarization(SWARM_EXAMPLES["polarization_exercise"]()),
    }


PART_A_HINTS = {
    "SEPARATION": "Only robots M sees and closer than the personal space push; each pushes "
    "by −d / |d|².",
    "ALIGNMENT": "Average the velocities of the robots M sees, then subtract M's velocity.",
    "COHESION": "Average the offsets from M to the robots it sees, measured the short way "
    "round the loop.",
    "NEW_VELOCITY": "Add the weighted rules to M's velocity, then check its speed against "
    "the limits.",
}


def test_part_a_neighbours(impl):
    # pytrace=False: no traceback, so pytest cannot print the answer. Never reveal it.
    given = impl.NEIGHBOURS
    if given is None:
        pytest.fail("Part A: fill in NEIGHBOURS", pytrace=False)
    if not isinstance(given, list) or not all(isinstance(j, int) for j in given):
        pytest.fail("Part A: NEIGHBOURS must be a list of robot numbers", pytrace=False)
    if given != exercise_answers()["NEIGHBOURS"]:
        pytest.fail(
            "Part A: NEIGHBOURS is not right yet. Measure each distance the short way round "
            "the loop, compare it with the radius (strictly less), and list the numbers in "
            "increasing order.",
            pytrace=False,
        )


@pytest.mark.parametrize("which", ["SEPARATION", "ALIGNMENT", "COHESION", "NEW_VELOCITY"])
def test_part_a_vectors(impl, which):
    given = getattr(impl, which)
    if not isinstance(given, list | tuple) or len(given) != 2:
        pytest.fail(f"Part A: {which} must be a list of two numbers", pytrace=False)
    if any(g is None for g in given):
        pytest.fail(f"Part A: fill in both numbers of {which}", pytrace=False)
    if not all(isinstance(g, numbers.Real) and not isinstance(g, bool) for g in given):
        pytest.fail(f"Part A: {which} must hold numbers", pytrace=False)
    expected = exercise_answers()[which]
    wrong = sum(abs(g - e) > PART_A_TOLERANCE for g, e in zip(given, expected))
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 2 numbers in {which} are not right yet. {PART_A_HINTS[which]}",
            pytrace=False,
        )


def test_part_a_polarization(impl):
    given = impl.POLARIZATION
    if given is None:
        pytest.fail("Part A: fill in POLARIZATION", pytrace=False)
    if not isinstance(given, numbers.Real) or isinstance(given, bool):
        pytest.fail("Part A: POLARIZATION must be a number", pytrace=False)
    if abs(given - exercise_answers()["POLARIZATION"]) > PART_A_TOLERANCE:
        pytest.fail(
            "Part A: POLARIZATION is not right yet. Turn every velocity into a heading of "
            "length 1 first, add the headings, then divide the length of the sum by the "
            "number of robots.",
            pytrace=False,
        )


# --- Part B: the three rules -------------------------------------------------------------

WORKED = SWARM_EXAMPLES["boids_worked"]()


def test_neighbours_examples(impl):
    loop, walls = Hall(), Hall(loop=False)
    cases = [
        (loop, WORKED.fleet, 0, 3.0, "the worked example"),
        (
            loop,
            [Robot((5.0, 5.0), (0.1, 0)), Robot((8.0, 5.0), (0.1, 0)),
             Robot((7.9, 5.0), (0.1, 0)), Robot((5.0, 5.0), (0.1, 0))],
            0, 3.0, "a robot exactly 3 away and one on the same spot",
        ),
        (
            loop,
            [Robot((10.0, 6.0), (0.1, 0)), Robot((19.5, 6.0), (0.1, 0)),
             Robot((0.5, 6.0), (0.1, 0)), Robot((10.0, 11.8), (0.1, 0))],
            1, 2.0, "robots across the east and west walls of the loop",
        ),
        (
            loop,
            [Robot((10.0, 0.4), (0.1, 0)), Robot((10.0, 11.8), (0.1, 0)),
             Robot((10.0, 6.0), (0.1, 0))],
            0, 1.0, "robots across the south and north walls of the loop",
        ),
        (
            walls,
            [Robot((10.0, 6.0), (0.1, 0)), Robot((19.5, 6.0), (0.1, 0)),
             Robot((0.5, 6.0), (0.1, 0))],
            1, 2.0, "a hall with walls, where nothing wraps around",
        ),
    ]  # fmt: skip
    for hall, fleet, i, radius, label in cases:
        expected = course.neighbours(hall, fleet, i, radius)
        got = run(impl, "neighbours", hall, list(fleet), i, radius)
        if not isinstance(got, list):
            pytest.fail(
                f"neighbours returned {got!r}: it must return a list of indices", pytrace=False
            )
        if sorted(got) != expected:
            pytest.fail(
                f"neighbours for robot {i} ({label}, radius {radius}) returned {got!r}, expected "
                f"{expected}. Use hall.distance (it goes the short way round the loop), "
                "strictly less than the radius, and never the robot itself.",
                pytrace=False,
            )
        if got != expected:
            pytest.fail(
                f"neighbours returned {got}: list the indices in increasing order", pytrace=False
            )


def rule_cases():
    worked_me, worked_others = WORKED.fleet[0], WORKED.fleet[1:4]
    return [
        (Hall(), worked_me, worked_others, "the worked example"),
        (
            Hall(),
            Robot((19.8, 6.0), (0.2, 0.1)),
            [Robot((0.2, 6.3), (0.1, 0.3)), Robot((18.0, 5.0), (0.3, -0.1))],
            "robots across the east wall of the loop",
        ),
        (
            Hall(),
            Robot((0.5, 11.5), (0.0, 0.2)),
            [Robot((19.5, 0.5), (0.2, 0.2)), Robot((1.5, 11.0), (-0.1, 0.3)),
             Robot((0.6, 11.4), (0.1, 0.1))],
            "robots across a corner of the loop",
        ),
        (
            Hall(),
            Robot((5.0, 5.0), (0.3, 0.0)),
            [Robot((5.0, 5.0), (0.1, 0.1)), Robot((6.5, 5.0), (0.2, 0.0))],
            "a robot on the same spot and one outside the personal space",
        ),
        (
            Hall(),
            Robot((5.0, 5.0), (0.3, 0.0)),
            [Robot((6.0, 5.0), (0.2, 0.1)), Robot((5.0, 5.9), (0.1, 0.2))],
            "one robot exactly at the personal space (1 m) and one just inside it",
        ),
        (Hall(), Robot((5.0, 5.0), (0.3, 0.0)), [], "a robot that sees nobody"),
    ]  # fmt: skip


def check_rule(impl, name, compute, call_args, label):
    expected = compute()
    got = vector(name, run(impl, name, *call_args))
    if not close(got, expected):
        pytest.fail(
            f"{name} for {label} returned {show(got)}, expected {show(expected)}. "
            f"{RULE_HINTS[name]}",
            pytrace=False,
        )


RULE_HINTS = {
    "separation": "Push away from each robot closer than the personal space by −d / |d|², "
    "where d = hall.offset(me.position, other.position): a closer robot pushes harder.",
    "alignment": "Take the others' mean velocity and subtract me.velocity: the rule steers "
    "towards the others' velocity, it is not the velocity itself.",
    "cohesion": "Average hall.offset(me.position, other.position); the offset goes the short "
    "way round the loop, while the centre of the raw positions does not.",
}


def test_separation_examples(impl):
    for hall, me, others, label in rule_cases():
        check_rule(
            impl, "separation", lambda: course.separation(hall, me, others, 1.0),
            (hall, me, list(others), 1.0), label,
        )  # fmt: skip


def test_alignment_examples(impl):
    for _, me, others, label in rule_cases():
        check_rule(
            impl, "alignment", lambda: course.alignment(me, others), (me, list(others)), label
        )


def test_cohesion_examples(impl):
    for hall, me, others, label in rule_cases():
        check_rule(
            impl, "cohesion", lambda: course.cohesion(hall, me, others),
            (hall, me, list(others)), label,
        )  # fmt: skip


# --- Part B: the new velocity ------------------------------------------------------------


def velocity_cases():
    fleet = WORKED.fleet
    return [
        (Hall(), fleet, 0, Rules(), "the worked example"),
        (Hall(), fleet, 0, Rules(alignment=0, cohesion=0), "separation alone"),
        (Hall(), fleet, 0, Rules(separation=0, cohesion=0), "alignment alone"),
        (Hall(), fleet, 0, Rules(separation=0, alignment=0), "cohesion alone"),
        (
            Hall(), fleet, 0, Rules(separation=0.2, alignment=0.5, max_speed=0.3),
            "a speed above the limit, which must be scaled down",
        ),
        (
            Hall(), [Robot((5.0, 5.0), (0.03, 0.04))], 0, Rules(),
            "a slow robot that sees nobody, whose speed must be scaled up",
        ),
        (
            Hall(), [Robot((5.0, 5.0), (0.2, 0.0)), Robot((7.0, 5.0), (-0.2, 0.0))], 0,
            Rules(separation=0, alignment=0.5, cohesion=0),
            "two robots meeting head-on, where alignment cancels the velocity exactly",
        ),
        (
            Hall(),
            [Robot((19.8, 6.0), (0.2, 0.1)), Robot((0.2, 6.3), (0.1, 0.3)),
             Robot((18.0, 5.0), (0.3, -0.1))],
            0, Rules(), "robots across the east wall of the loop (whom does it see?)",
        ),
    ]  # fmt: skip


def test_new_velocity_examples(impl):
    for hall, fleet, i, rules, label in velocity_cases():
        expected = course.new_velocity(hall, fleet, i, rules)
        got = vector("new_velocity", run(impl, "new_velocity", hall, list(fleet), i, rules))
        if not close(got, expected):
            pytest.fail(
                f"new_velocity for {label} returned {show(got)}, expected {show(expected)}. "
                "Add rules.separation·S + rules.alignment·A + rules.cohesion·C to the robot's "
                "velocity, keep the speed between rules.min_speed and rules.max_speed (scale "
                "the vector, keep its direction), and keep the old velocity if the result is "
                "exactly (0, 0).",
                pytrace=False,
            )


# --- Part B: one step of the fleet -------------------------------------------------------


def three_robots():
    return [
        Robot((5.0, 5.0), (0.2, 0.0)),
        Robot((6.0, 5.0), (0.0, 0.2)),
        Robot((5.0, 7.0), (-0.2, 0.1)),
    ]


def test_step_is_synchronous(impl):
    hall = Hall()
    rules = Rules(separation=0.1, alignment=0.5, cohesion=0.2)
    cases = [
        (three_robots(), "three robots that all see each other"),
        (list(reversed(three_robots())), "the same three robots listed in reverse order"),
        (
            [Robot((19.9, 6.0), (0.3, 0.0)), Robot((0.4, 6.2), (0.1, 0.2)),
             Robot((19.0, 11.9), (0.0, 0.3))],
            "three robots near the walls of the loop",
        ),
    ]  # fmt: skip
    for fleet, label in cases:
        expected = course.step(hall, fleet, rules)
        got = fleet_of("step", run(impl, "step", hall, list(fleet), rules), len(fleet))
        for k, (g, e) in enumerate(zip(got, expected)):
            if close(g.velocity, e.velocity) and close(g.position, e.position):
                continue
            ended = (
                f"step for {label}: robot {k} ended at {show(g.position)} with velocity "
                f"{show(g.velocity)}, expected {show(e.position)} and {show(e.velocity)}."
            )
            if not close(g.velocity, e.velocity):
                own = vector("new_velocity", run(impl, "new_velocity", hall, list(fleet), k, rules))
                if close(own, g.velocity):
                    pytest.fail(
                        f"{ended} Your step agrees with your new_velocity, so new_velocity is "
                        "wrong for this fleet: check whom each robot sees (hall.distance), "
                        "the personal space (strictly closer) and the speed limits.",
                        pytrace=False,
                    )
                pytest.fail(
                    f"{ended} Compute every new velocity from the fleet as it was before the "
                    "step: do not move a robot until all new velocities are known.",
                    pytrace=False,
                )
            pytest.fail(
                f"{ended} The velocity is right; move each robot with its new velocity, "
                "using hall.move(position, new velocity).",
                pytrace=False,
            )


def test_step_does_not_change_its_input(impl):
    hall = Hall()
    fleet = random_fleet(12, hall, random.Random(7))
    copy = list(fleet)
    run(impl, "step", hall, fleet, Rules())
    if fleet != copy:
        pytest.fail(
            "step changed the list it was given; build and return a new list of robots",
            pytrace=False,
        )


def test_step_keeps_speeds_and_positions_on_the_hall(impl):
    hall = Hall()
    rules = Rules(cohesion=0.2, alignment=0.5)
    fleet = random_fleet(20, hall, random.Random(8))
    for k in range(1, 21):
        fleet = fleet_of("step", run(impl, "step", hall, fleet, rules), 20)
        for robot in fleet:
            speed = math.hypot(*vector("a robot's velocity", robot.velocity))
            x, y = vector("a robot's position", robot.position)
            if not rules.min_speed - TOLERANCE <= speed <= rules.max_speed + TOLERANCE:
                pytest.fail(
                    f"after step {k} a robot moves at speed {speed:.3f}, outside "
                    f"[{rules.min_speed}, {rules.max_speed}]. Limit the speed in new_velocity.",
                    pytrace=False,
                )
            if not (0 <= x < hall.width and 0 <= y < hall.height):
                pytest.fail(
                    f"after step {k} a robot is at {show((x, y))}, off the hall. Move robots "
                    "only with hall.move.",
                    pytrace=False,
                )


# --- Part B: polarization ----------------------------------------------------------------


def test_polarization_examples(impl):
    cases = [
        ([Robot((1, 1), (0.2, 0.0)), Robot((5, 5), (0.2, 0.0))], "two robots heading east"),
        ([Robot((1, 1), (0.1, 0.1)), Robot((5, 5), (0.4, 0.4))],
         "two robots heading the same way at different speeds"),
        ([Robot((1, 1), (0.3, 0.0)), Robot((5, 5), (-0.1, 0.0))],
         "two robots heading in opposite directions"),
        ([Robot((1, 1), (0.1, 0.0)), Robot((3, 3), (0.0, 0.3)), Robot((5, 5), (-0.2, 0.0))],
         "three robots heading east, north and west"),
    ]  # fmt: skip
    for fleet, label in cases:
        expected = course.polarization(fleet)
        got = run(impl, "polarization", list(fleet))
        if not isinstance(got, numbers.Real) or abs(got - expected) > 1e-9:
            pytest.fail(
                f"polarization of {label} returned {got!r}, expected {expected:.4g}. Divide "
                "every velocity by its own length (only the heading counts), add the headings "
                "and divide the length of the sum by the number of robots.",
                pytrace=False,
            )


# --- The whole fleet ---------------------------------------------------------------------


def final_polarization(impl, alignment, seed, steps=300):
    hall = Hall()
    rules = Rules(alignment=alignment)
    fleet = random_fleet(40, hall, random.Random(seed))
    for _ in range(steps):
        fleet = impl.step(hall, fleet, rules)
    return impl.polarization(fleet)


def test_alignment_orders_the_fleet(impl):
    hall = Hall()
    first = fleet_of("step", run(impl, "step", hall, random_fleet(40, hall, random.Random(0)),
                                 Rules()), 40)  # fmt: skip
    run(impl, "polarization", first)
    # the long runs are not traced line by line: that would take minutes
    ordered = [final_polarization(impl, 0.3, seed) for seed in range(10)]
    disordered = [final_polarization(impl, 0.0, seed) for seed in range(10)]
    if sum(phi >= 0.9 for phi in ordered) < 8:
        pytest.fail(
            "with alignment 0.3, 40 robots reached a polarization of at least 0.9 after 300 "
            f"steps in {sum(phi >= 0.9 for phi in ordered)} of 10 seeds "
            f"({sorted(round(p, 2) for p in ordered)}); the course's version does in all 10",
            pytrace=False,
        )
    if sum(phi <= 0.5 for phi in disordered) < 8:
        pytest.fail(
            "without alignment the fleet still ordered itself "
            f"({sorted(round(p, 2) for p in disordered)}); the course's version stays at or "
            "below 0.5 in all 10 seeds. Does polarization use headings only, does "
            "new_velocity use rules.alignment as the weight of alignment, and does step "
            "compute all new velocities before it moves any robot?",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the rules yourself instead of importing the "
        "course's reference version"
    )
