"""Lesson 8.2: MDPs and Q-learning.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: a return, one Q-learning update and a greedy policy, by hand.
Part B: implement greedy_action, q_update and q_learning.

Check your work from the repository root:

    uv run pytest modules/08_reinforcement_learning/02_q_learning
"""

import random

# ---------------------------------------------------------------------------------------
# Part A: the exercises in "Your turn". Numbers rounded to three decimal places, e.g.
# -12.345; the policy as a dict {(row, col): action}, e.g. {(5, 2): "W", (6, 2): "N"}.
# ---------------------------------------------------------------------------------------

RETURN_1: float | None = None  # the return of the episode with γ = 1
RETURN_09: float | None = None  # the return of the same episode with γ = 0.9

TARGET: float | None = None  # the target of the ordinary move
NEW_Q: float | None = None  # Q(s, E) after the ordinary move
TARGET_SPLASH: float | None = None  # the target of the slide into the puddle
NEW_Q_SPLASH: float | None = None  # Q(s, E) after the slide, starting again from the table

POLICY: dict | None = None  # the greedy action in each of the four cells of the table


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a Q-table is a dict {(state, action): value}; a missing entry counts as 0.0;
#   - an environment has env.actions (a tuple), env.reset() -> state and
#     env.step(action, rng) -> (next_state, reward, done);
#   - all randomness comes from the rng you are given;
#   - no function changes a table it is given.
# ---------------------------------------------------------------------------------------


def greedy_action(q: dict, state, actions: tuple) -> str:
    """The action with the highest Q(state, action); a tie goes to the first in actions."""
    raise NotImplementedError(
        "TODO: implement greedy_action in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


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
    """The new Q(state, action) after one step; it does not store it.

    The target is reward when done, else reward + gamma · max over actions of
    Q(next_state, ·). The new value is Q(state, action) + alpha · (target − Q(state, action)).
    """
    raise NotImplementedError(
        "TODO: implement q_update in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def q_learning(
    env,
    episodes: int,
    alpha: float,
    gamma: float,
    epsilon: float,
    rng: random.Random,
    max_steps: int,
) -> tuple:
    """(q, totals): Q-learning with ε-greedy choice.

    Each episode starts with env.reset() and takes up to max_steps steps. A step: if
    rng.random() < epsilon, the action is rng.choice(env.actions), else greedy_action;
    env.step(action, rng); q[(state, action)] = q_update(...); the next state becomes the
    current one. The episode ends when done is True. totals[i] is the plain sum of the
    rewards of episode i (no discounting).
    """
    raise NotImplementedError(
        "TODO: implement q_learning in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
