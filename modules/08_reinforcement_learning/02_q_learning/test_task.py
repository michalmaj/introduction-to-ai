"""Self-check for lesson 8.2: MDPs and Q-learning.

Run from the repository root:

    uv run pytest modules/08_reinforcement_learning/02_q_learning

Part A answers are compared with the course's numbers: the policy exactly, the numbers
within ±0.002. Part B is compared with the course's numbers where the result is fixed
(the greedy action, one update, and Q-learning with ε = 0, which does not depend on the
draws) and checked for properties every correct implementation has where it is random:
episodes end at `done` or at the step limit, exploration follows ε, only the given
generator is used, the robot learns the A* route without slip and keeps away from the
puddles with slip, and no function changes the table it is given.
"""

import random

import pytest

from introai.reinforcement.examples import policy_exercise, q_update_exercise, return_exercise
from introai.reinforcement.hall import ACTIONS, load_hall
from introai.reinforcement.planning import policy_values, replanning_policy
from introai.reinforcement.reference import greedy_action as course_greedy_action
from introai.reinforcement.reference import q_learning as course_q_learning
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 30_000_000  # lines executed in task.py during one call


def guarded(impl, name, thunk):
    """Run thunk() (which calls impl.<name>). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return thunk()
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except (IndexError, KeyError, TypeError, ValueError, AttributeError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}) on an ordinary case. A Q-table "
            "is a dict {(state, action): value} and a missing entry counts as 0.0 (use "
            "q.get((state, action), 0.0)); an environment has actions, reset() and "
            "step(action, rng)."
        )
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). "
            "Does every episode stop when done is True or after max_steps steps?"
        )
    pytest.fail(failure, pytrace=False)


def run(impl, name, *args):
    return guarded(impl, name, lambda: getattr(impl, name)(*args))


def table(impl, got, call):
    """A (q, totals) pair from q_learning, or a hint."""
    if not isinstance(got, tuple | list) or len(got) != 2 or not isinstance(got[0], dict):
        pytest.fail(
            f"{call} returned {got!r:.80}: return (q, totals), a dict and a list", pytrace=False
        )
    return got


# --- Part A -----------------------------------------------------------------------------


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    ret, upd = return_exercise(), q_update_exercise()
    numbers = {
        "RETURN_1": ret.total(1.0),
        "RETURN_09": ret.total(0.9),
        "TARGET": upd.target(0),
        "NEW_Q": upd.new_value(0),
        "TARGET_SPLASH": upd.target(1),
        "NEW_Q_SPLASH": upd.new_value(1),
    }
    wrong = 0
    for name, expected in numbers.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if isinstance(value, bool) or not isinstance(value, int | float):
            pytest.fail(f"Part A: {name} is a number such as -1.234", pytrace=False)
        wrong += abs(value - expected) > 0.002
    policy = impl.POLICY
    if policy is None:
        pytest.fail("Part A: fill in POLICY", pytrace=False)
    expected = policy_exercise().greedy()
    if (
        not isinstance(policy, dict)
        or set(policy) != set(expected)
        or any(a not in ACTIONS for a in policy.values())
    ):
        pytest.fail(
            "Part A: POLICY maps each of the four cells (row, col) of the table to one of "
            '"N", "E", "S", "W", e.g. {(5, 2): "W", …}',
            pytrace=False,
        )
    wrong += policy != expected
    if wrong:
        pytest.fail(
            f"Part A: {wrong} of the 7 answers are not right yet. The return adds up γ^t · "
            "reward from t = 0; the target is the reward plus γ times the best value of the "
            "next state, or the reward alone when the episode ends; the greedy action has the "
            "highest Q, not the largest number in absolute value, and a tie goes to the first "
            "in the order N, E, S, W.",
            pytrace=False,
        )


# --- Part B: greedy_action ----------------------------------------------------------------


def check_greedy(impl, q, state, actions, expected, why):
    got = run(impl, "greedy_action", q, state, actions)
    if got != expected:
        pytest.fail(
            f"greedy_action({q}, {state!r}, {actions}) returned {got!r}, expected "
            f"{expected!r}: {why}",
            pytrace=False,
        )


def test_greedy_action_examples(impl):
    check_greedy(
        impl,
        {("s", "N"): -2.0, ("s", "E"): -1.0, ("s", "S"): -3.0, ("s", "W"): -4.0},
        "s",
        ACTIONS,
        "E",
        "the highest Q wins (the least negative)",
    )
    check_greedy(
        impl,
        {("s", "N"): -2.0, ("s", "E"): -1.0, ("s", "S"): -1.5},
        "s",
        ACTIONS,
        "W",
        "a missing entry counts as 0.0, more than every negative value",
    )
    check_greedy(
        impl, {("t", "N"): 5.0}, "s", ACTIONS, "N", "only the entries of the given state count"
    )
    check_greedy(
        impl,
        {((2, 3), "S"): -1.0, ((2, 3), "E"): -7.0},
        (2, 3),
        ACTIONS,
        "N",
        "states can be cells (row, col)",
    )


def test_greedy_action_breaks_ties_by_order(impl):
    q = {("s", "N"): -1.0, ("s", "E"): -0.5, ("s", "S"): -0.5, ("s", "W"): -3.0}
    why = "a tie goes to the first of the tied actions in the order of actions"
    check_greedy(impl, q, "s", ("N", "E", "S", "W"), "E", why)
    check_greedy(impl, q, "s", ("S", "W", "N", "E"), "S", why)
    check_greedy(impl, {}, "s", ("W", "S", "E", "N"), "W", why)


# --- Part B: q_update ---------------------------------------------------------------------


def check_update(impl, q, args, expected, why):
    got = run(impl, "q_update", q, *args)
    if isinstance(got, bool) or not isinstance(got, int | float):
        pytest.fail(f"q_update returned {got!r}: return the new value, a number", pytrace=False)
    if abs(got - expected) > 1e-9:
        pytest.fail(
            f"q_update(q, {', '.join(repr(a) for a in args)}) returned {got!r}, "
            f"expected {expected!r}: {why}",
            pytrace=False,
        )


def test_q_update_examples(impl):
    nxt = {("b", "N"): -3.0, ("b", "E"): -2.5, ("b", "S"): -5.0, ("b", "W"): -4.0}
    q = {("a", "N"): -4.0, **nxt}
    rule = "new = Q(s, a) + α · (target − Q(s, a))"
    check_update(
        impl,
        q,
        ("a", "N", -1, "b", False, 0.5, 1.0, ACTIONS),
        -3.75,
        f"the target is −1 + 1 · max Q(b, ·) = −1 + (−2.5) = −3.5 (the best action of "
        f"the next state, not the action taken); {rule}",
    )
    check_update(
        impl,
        q,
        ("a", "N", -50, "b", True, 0.5, 1.0, ACTIONS),
        -27.0,
        f"when the episode ends the target is the reward alone, −50; {rule}",
    )
    check_update(
        impl,
        q,
        ("a", "N", -1, "b", False, 0.25, 0.9, ACTIONS),
        -4.0 + 0.25 * (-1 + 0.9 * -2.5 + 4.0),
        f"γ multiplies max Q(b, ·); {rule}",
    )
    check_update(
        impl,
        {},
        ("a", "E", -1, "b", False, 0.5, 1.0, ACTIONS),
        -0.5,
        f"missing entries count as 0.0; {rule}",
    )
    check_update(
        impl,
        q,
        ("a", "N", -1, "b", False, 1.0, 1.0, ACTIONS),
        -3.5,
        "with α = 1 the new value is the target",
    )
    check_update(
        impl,
        {("b", "S"): -10.0},
        ("a", "E", -1, "b", False, 1.0, 0.9, ("S",)),
        -10.0,
        "the maximum runs over the given actions only",
    )


# --- Part B: q_learning -------------------------------------------------------------------


def q_equal(got, expected):
    keys = set(got) | set(expected)
    return all(abs(got.get(k, 0.0) - expected.get(k, 0.0)) < 1e-9 for k in keys)


def test_q_learning_without_exploration_matches_the_course(impl):
    test_greedy_action_examples(impl)
    test_q_update_examples(impl)
    hall = load_hall("small")
    for gamma in (1.0, 0.9):
        for episodes in (1, 3, 10):
            call = f"q_learning(small map, {episodes}, 1.0, {gamma}, 0.0, rng, 2000)"
            got = run(impl, "q_learning", hall, episodes, 1.0, gamma, 0.0, random.Random(0), 2000)
            q, totals = table(impl, got, call)
            expected_q, expected_totals = course_q_learning(
                hall, episodes, 1.0, gamma, 0.0, random.Random(0), 2000
            )
            if [round(t, 9) for t in totals] != [round(t, 9) for t in expected_totals]:
                pytest.fail(
                    f"{call} gave the sums of rewards per episode {list(totals)}, expected "
                    f"{expected_totals}. With ε = 0 the run does not depend on the draws. Add "
                    "up the rewards of each episode without discounting, and end the episode "
                    "when done is True.",
                    pytrace=False,
                )
            if not q_equal(q, expected_q):
                pytest.fail(
                    f"{call} gave a different Q-table than the course's version. With ε = 0 "
                    "the run does not depend on the draws: choose with greedy_action, step, "
                    "then store q[(state, action)] = q_update(...) after every step.",
                    pytrace=False,
                )


def course_run(env, episodes, alpha, gamma, max_steps, cut_is_done):
    """The course's Q-learning with ε = 0; optionally treating a cut episode as done."""
    q, totals = {}, []
    for _ in range(episodes):
        state, total = env.reset(), 0.0
        for step in range(max_steps):
            action = course_greedy_action(q, state, env.actions)
            next_state, reward, done = env.step(action, random.Random(0))
            ended = done or (cut_is_done and step == max_steps - 1)
            old = q.get((state, action), 0.0)
            best = max(q.get((next_state, a), 0.0) for a in env.actions)
            q[(state, action)] = old + alpha * ((reward if ended else reward + gamma * best) - old)
            total += reward
            state = next_state
            if done:
                break
        totals.append(total)
    return q, totals


def test_q_learning_cut_episodes_still_bootstrap(impl):
    test_greedy_action_examples(impl)
    test_q_update_examples(impl)
    hall = load_hall("small")
    call = "q_learning(small map, 3, 0.5, 1.0, 0.0, rng, max_steps=8)"
    got = run(impl, "q_learning", hall, 3, 0.5, 1.0, 0.0, random.Random(0), 8)
    q, totals = table(impl, got, call)
    expected_q, expected_totals = course_run(hall, 3, 0.5, 1.0, 8, cut_is_done=False)
    if q_equal(q, expected_q) and [round(x, 9) for x in totals] == [
        round(x, 9) for x in expected_totals
    ]:
        return
    if q_equal(q, course_run(hall, 3, 0.5, 1.0, 8, cut_is_done=True)[0]):
        why = (
            "An episode cut off after max_steps steps did not end in the dock or a puddle: "
            "pass the step's own done to q_update, so the last update still adds γ · max "
            "Q(next_state, ·)."
        )
    else:
        why = (
            "With ε = 0 the run does not depend on the draws. Store q[(state, action)] = "
            "q_update(...) with the given alpha after every step, also in an episode that "
            "stops at max_steps."
        )
    pytest.fail(f"{call} gave a different Q-table than the course's version. {why}",
                pytrace=False)  # fmt: skip


class NamedEnv:
    """One state, never done; actions with other names than N, E, S, W."""

    actions = ("left", "right", "stay")

    def __init__(self):
        self.taken = []

    def reset(self):
        return "s"

    def step(self, action, rng):
        self.taken.append(action)
        return "s", -1.0, False


def test_q_learning_uses_the_environment_actions(impl):
    for epsilon in (1.0, 0.0):
        env = NamedEnv()
        run(impl, "q_learning", env, 10, 0.5, 1.0, epsilon, random.Random(5), 300)
        unknown = sorted(set(env.taken) - set(env.actions))
        if unknown:
            pytest.fail(
                f"with ε = {epsilon} in a world whose actions are {env.actions}, q_learning "
                f"chose {unknown}: draw from env.actions and pass env.actions to greedy_action "
                "and q_update (the parcel world has PICK and WAIT too)",
                pytrace=False,
            )
    env = NamedEnv()
    run(impl, "q_learning", env, 10, 0.5, 1.0, 1.0, random.Random(6), 2000)
    shares = [env.taken.count(a) / len(env.taken) for a in NamedEnv.actions]
    if any(abs(s - 1 / 3) > 0.02 for s in shares):
        pytest.fail(
            f"with ε = 1 and three actions q_learning chose them in the shares "
            f"{[round(s, 3) for s in shares]}; expected about 1/3 each",
            pytrace=False,
        )


class EndlessEnv:
    """One state; the action "E" gives 0, every other action −1; never done."""

    actions = ("N", "E", "S", "W")

    def __init__(self):
        self.resets = 0
        self.lengths = []
        self.taken = []

    def reset(self):
        self.resets += 1
        self.lengths.append(0)
        return "s"

    def step(self, action, rng):
        self.lengths[-1] += 1
        self.taken.append(action)
        return "s", (0.0 if action == "E" else -1.0), False


def test_q_learning_stops_at_max_steps(impl):
    env = EndlessEnv()
    got = run(impl, "q_learning", env, 4, 0.5, 1.0, 0.1, random.Random(0), 7)
    _, totals = table(impl, got, "q_learning(endless env, 4 episodes, max_steps=7)")
    if env.resets != 4 or env.lengths != [7, 7, 7, 7]:
        pytest.fail(
            f"with 4 episodes and max_steps = 7 in a world that never ends, "
            f"q_learning called reset {env.resets} times and made {env.lengths} steps "
            "in the episodes; expected 4 resets and [7, 7, 7, 7]",
            pytrace=False,
        )
    if len(totals) != 4:
        pytest.fail(f"q_learning returned {len(totals)} sums for 4 episodes", pytrace=False)


class TwoStepEnv:
    """Done after two steps; records a step taken after done without a reset."""

    actions = ("N", "E", "S", "W")

    def __init__(self):
        self.steps = 0
        self.done = False
        self.stepped_after_done = False

    def reset(self):
        self.steps, self.done = 0, False
        return 0

    def step(self, action, rng):
        if self.done:
            self.stepped_after_done = True
        self.steps += 1
        self.done = self.steps >= 2
        return self.steps, -1.0, self.done


def test_q_learning_ends_the_episode_when_done(impl):
    env = TwoStepEnv()
    got = run(impl, "q_learning", env, 5, 0.5, 1.0, 0.3, random.Random(1), 50)
    _, totals = table(impl, got, "q_learning(two-step env, 5 episodes)")
    if env.stepped_after_done:
        pytest.fail(
            "q_learning kept stepping after done was True: end the episode there (the "
            "next episode starts with env.reset())",
            pytrace=False,
        )
    if list(totals) != [-2.0] * 5:
        pytest.fail(
            f"in a world that ends after two steps with reward −1 each, q_learning "
            f"returned the sums {list(totals)}; expected [-2.0] * 5",
            pytrace=False,
        )


def shares(impl, epsilon, seed):
    env = EndlessEnv()
    run(impl, "q_learning", env, 20, 1.0, 0.0, epsilon, random.Random(seed), 1000)
    return {a: env.taken.count(a) / len(env.taken) for a in ACTIONS}


def test_q_learning_explores(impl):
    test_greedy_action_examples(impl)
    test_q_update_examples(impl)
    got = shares(impl, 1.0, seed=2)
    if any(abs(got[a] - 0.25) > 0.02 for a in ACTIONS):
        pytest.fail(
            f"with ε = 1 q_learning chose the actions in the shares "
            f"{ {a: round(v, 3) for a, v in got.items()} }; expected about 0.25 each: "
            "with probability ε choose rng.choice(env.actions)",
            pytrace=False,
        )
    got = shares(impl, 0.2, seed=3)
    if abs(got["E"] - 0.85) > 0.02:
        pytest.fail(
            f"with ε = 0.2 q_learning chose the best action in {got['E']:.3f} of the "
            "steps; expected about 0.85 = 1 − ε + ε/4: with probability ε draw any "
            "action, otherwise take greedy_action",
            pytrace=False,
        )


def test_q_learning_uses_only_the_given_rng(impl):
    hall = load_hall("strip", slip=0.1)

    def learn(seed):
        got = run(impl, "q_learning", hall, 30, 0.5, 1.0, 0.2, random.Random(seed), 500)
        return table(impl, got, "q_learning(strip, 30 episodes)")

    random.seed(11)
    before = random.getstate()
    first = learn(3)
    if random.getstate() != before:
        pytest.fail(
            "q_learning used Python's global random module: use only the rng you are "
            "given (and pass it to env.step)",
            pytrace=False,
        )
    if list(learn(3)[1]) != list(first[1]):
        pytest.fail("q_learning gave different results for the same seed", pytrace=False)
    if list(learn(4)[1]) == list(first[1]):
        pytest.fail(
            "q_learning gave the same results for different seeds: draw with the rng "
            "and pass it to env.step",
            pytrace=False,
        )


def test_q_learning_learns_the_route(impl):
    test_greedy_action_examples(impl)
    test_q_update_examples(impl)
    hall = load_hall("small")
    for seed in range(5):
        got = run(impl, "q_learning", hall, 400, 1.0, 1.0, 0.1, random.Random(seed), 2000)
        q, _ = table(impl, got, "q_learning(small map, 400 episodes)")
        state, cost, rng, done = hall.reset(), 0, random.Random(0), False
        for _ in range(50):
            state, reward, done = hall.step(course_greedy_action(q, state, ACTIONS), rng)
            cost -= reward
            if done:
                break
        if not done or cost != 6:
            pytest.fail(
                f"after 400 episodes on the small map (α = 1, ε = 0.1, seed {seed}) the greedy "
                f"policy from R {'costs ' + str(cost) if done else 'does not reach the dock'}; "
                "A* finds a route of cost 6. Check that each step updates q[(state, action)] "
                "and that the next step starts from the new state.",
                pytrace=False,
            )


def test_q_learning_avoids_the_puddles(impl):
    test_greedy_action_examples(impl)
    test_q_update_examples(impl)
    hall = load_hall("strip", slip=0.1)
    a_star_robot = -policy_values(hall, replanning_policy(hall))[hall.start]
    costs = []
    for seed in range(3):
        got = run(impl, "q_learning", hall, 1000, 0.1, 1.0, 0.1, random.Random(seed), 2000)
        q, _ = table(impl, got, "q_learning(strip, 1000 episodes)")
        policy = {s: course_greedy_action(q, s, ACTIONS) for s in hall.states}
        costs.append(-policy_values(hall, policy)[hall.start])
    # One unlucky run in a few hundred ends above 20 for a correct implementation, so two of
    # the three runs must pass.
    if sum(cost <= 20 for cost in costs) < 2:
        pytest.fail(
            f"after 1000 episodes in the slippery hall (slip 0.1, α = 0.1, ε = 0.1, seeds 0–2) "
            f"the greedy policies cost {', '.join(f'{c:.2f}' for c in costs)} on average from "
            f"R; at least two should cost at most 20 (the robot that plans with A* costs "
            f"{a_star_robot:.2f}).",
            pytrace=False,
        )


def test_inputs_unchanged(impl):
    q = {("a", "N"): -4.0, ("b", "E"): -2.5}
    run(impl, "greedy_action", q, "a", ACTIONS)
    run(impl, "greedy_action", q, "c", ACTIONS)
    run(impl, "q_update", q, "a", "E", -1, "c", False, 0.5, 1.0, ACTIONS)
    run(impl, "q_update", q, "c", "S", -1, "b", False, 0.5, 1.0, ACTIONS)
    if q != {("a", "N"): -4.0, ("b", "E"): -2.5}:
        pytest.fail(
            f"a function changed the Q-table it was given (now {q}): read it with "
            "q.get((state, action), 0.0), do not add or change entries",
            pytrace=False,
        )


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
