"""Lesson 8.3: Value iteration.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: one Bellman backup and value iteration on a corridor, by hand.
Part B: implement action_value, value_iteration and extract_policy.

Check your work from the repository root:

    uv run pytest modules/08_reinforcement_learning/03_value_iteration
"""

# ---------------------------------------------------------------------------------------
# Part A: the exercises in "Your turn". Numbers rounded to three decimal places, e.g.
# -12.345; an action as "N", "E", "S" or "W"; values of cells as a tuple, e.g.
# (-1.5, -2.5, -0.5, -3.5).
# ---------------------------------------------------------------------------------------

Q_NORTH: float | None = None  # Q(s, N) in exercise 1
Q_EAST: float | None = None  # Q(s, E) in exercise 1
BEST_ACTION: str | None = None  # the action with the largest Q in exercise 1

AFTER_SWEEP_5: tuple | None = None  # the values of the four cells after sweep 5, left to right
SWEEPS: int | None = None  # the number of sweeps value iteration makes in exercise 2


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - an MDP has mdp.states (a list, terminal states included), mdp.actions (a tuple),
#     mdp.outcomes(state, action) -> a list of outcomes with .probability, .next_state,
#     .reward and .done, and mdp.is_terminal(state);
#   - values is a dict {state: value} with an entry for every state in mdp.states; the
#     next state of an outcome with done = True may have no entry;
#   - no function changes the values it is given.
# ---------------------------------------------------------------------------------------

TIE = 1e-9  # action values closer than this count as equal


def action_value(mdp, values: dict, state, action: str, gamma: float) -> float:
    """Q(state, action): the sum over mdp.outcomes(state, action) of

    probability · (reward + gamma · values[next_state]),

    where an outcome with done = True contributes probability · reward only.
    """
    raise NotImplementedError(
        "TODO: implement action_value in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def value_iteration(mdp, gamma: float = 1.0, tol: float = 1e-9) -> tuple:
    """(values, sweeps): the best value of every state, and the number of sweeps made.

    All states start at 0.0. One sweep gives every non-terminal state the largest
    action_value over mdp.actions, computed from the values of the previous sweep, and
    every terminal state 0.0. Stop after the first sweep whose largest change of a value
    is below tol.
    """
    raise NotImplementedError(
        "TODO: implement value_iteration in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def extract_policy(mdp, values: dict, gamma: float = 1.0) -> dict:
    """{state: action} for every non-terminal state: the action with the largest action_value.

    Action values closer than TIE count as equal, and a tie goes to the first action in
    mdp.actions.
    """
    raise NotImplementedError(
        "TODO: implement extract_policy in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
