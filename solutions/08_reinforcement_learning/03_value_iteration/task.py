"""Lesson 8.3: Value iteration.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: one Bellman backup and value iteration on a corridor, by hand.
Part B: implement action_value, value_iteration and extract_policy.

Check your work from the repository root:

    uv run pytest modules/08_reinforcement_learning/03_value_iteration
"""

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

Q_NORTH: float | None = -5.0
Q_EAST: float | None = -7.9
BEST_ACTION: str | None = "N"

AFTER_SWEEP_5: tuple | None = (-5.0, -5.0, -4.0, -1.0)
SWEEPS: int | None = 7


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
    total = 0.0
    for outcome in mdp.outcomes(state, action):
        future = 0.0 if outcome.done else gamma * values[outcome.next_state]
        total += outcome.probability * (outcome.reward + future)
    return total


def value_iteration(mdp, gamma: float = 1.0, tol: float = 1e-9) -> tuple:
    """(values, sweeps): the best value of every state, and the number of sweeps made.

    All states start at 0.0. One sweep gives every non-terminal state the largest
    action_value over mdp.actions, computed from the values of the previous sweep, and
    every terminal state 0.0. Stop after the first sweep whose largest change of a value
    is below tol.
    """
    values = {s: 0.0 for s in mdp.states}
    sweeps = 0
    while True:
        sweeps += 1
        new = {}
        for s in mdp.states:
            if mdp.is_terminal(s):
                new[s] = 0.0
            else:
                new[s] = max(action_value(mdp, values, s, a, gamma) for a in mdp.actions)
        change = max(abs(new[s] - values[s]) for s in mdp.states)
        values = new
        if change < tol:
            return values, sweeps


def extract_policy(mdp, values: dict, gamma: float = 1.0) -> dict:
    """{state: action} for every non-terminal state: the action with the largest action_value.

    Action values closer than TIE count as equal, and a tie goes to the first action in
    mdp.actions.
    """
    policy = {}
    for s in mdp.states:
        if mdp.is_terminal(s):
            continue
        best_action, best_value = None, None
        for a in mdp.actions:
            q = action_value(mdp, values, s, a, gamma)
            if best_value is None or q > best_value + TIE:
                best_action, best_value = a, q
        policy[s] = best_action
    return policy
