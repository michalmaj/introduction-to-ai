"""Alternative: q_learning keeps a nested table state → {action: value} inside and
flattens it on return.

It uses its own lookups instead of greedy_action and q_update, with the same rules.
"""

import random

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
    nested = {}

    def row(state):
        return nested.setdefault(state, {a: 0.0 for a in env.actions})

    totals = []
    for _ in range(episodes):
        state = env.reset()
        total = 0.0
        for _ in range(max_steps):
            values = row(state)
            if rng.random() < epsilon:
                action = rng.choice(env.actions)
            else:
                action = max(env.actions, key=values.__getitem__)
            next_state, reward, done = env.step(action, rng)
            target = reward if done else reward + gamma * max(row(next_state).values())
            values[action] += alpha * (target - values[action])
            total += reward
            state = next_state
            if done:
                break
        totals.append(total)
    return {(s, a): v for s, values in nested.items() for a, v in values.items()}, totals
