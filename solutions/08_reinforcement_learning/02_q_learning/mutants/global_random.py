"""Mutant: q_learning explores with Python's global random module, not with rng.

Violated requirement: all randomness comes from the rng you are given.
Common mistake in the lesson: "Randomness from the random module".
"""

import random

CAUGHT_BY = ("test_q_learning_uses_only_the_given_rng",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

RETURN_1: float | None = -56.0
RETURN_09: float | None = -38.044

TARGET: float | None = -5.5
NEW_Q: float | None = -5.75
TARGET_SPLASH: float | None = -50.0
NEW_Q_SPLASH: float | None = -28.0

POLICY: dict | None = {(1, 1): "E", (1, 2): "E", (1, 3): "S", (2, 1): "N"}


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def greedy_action(q: dict, state, actions: tuple) -> str:
    """The action with the highest Q(state, action); a tie goes to the first in actions."""
    best = actions[0]
    for action in actions[1:]:
        if q.get((state, action), 0.0) > q.get((state, best), 0.0):
            best = action
    return best


def q_update(
    q: dict,
    state,
    action: str,
    reward: float,
    next_state,
    done: bool,
    alpha: float,
    gamma: float,
    actions: tuple,
) -> float:
    """The new Q(state, action) after one step; it does not store it."""
    old = q.get((state, action), 0.0)
    if done:
        target = reward
    else:
        target = reward + gamma * max(q.get((next_state, a), 0.0) for a in actions)
    return old + alpha * (target - old)


def q_learning(
    env,
    episodes: int,
    alpha: float,
    gamma: float,
    epsilon: float,
    rng: random.Random,
    max_steps: int,
) -> tuple:
    """(q, totals): Q-learning with ε-greedy choice."""
    q = {}
    totals = []
    for _ in range(episodes):
        state = env.reset()
        total = 0.0
        for _ in range(max_steps):
            if random.random() < epsilon:
                action = random.choice(env.actions)
            else:
                action = greedy_action(q, state, env.actions)
            next_state, reward, done = env.step(action, rng)
            q[(state, action)] = q_update(
                q, state, action, reward, next_state, done, alpha, gamma, env.actions
            )
            total += reward
            state = next_state
            if done:
                break
        totals.append(total)
    return q, totals
