"""Lesson 8.4: Reward shaping and unintended behaviour.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: the return of a loop with a naive bonus and with a potential, and four reward
designs, by hand.
Part B: implement reward and potential_shaping.

Check your work from the repository root:

    uv run pytest modules/08_reinforcement_learning/04_reward_shaping
"""

# ---------------------------------------------------------------------------------------
# Part A: the exercises in "Your turn". Numbers rounded to three decimal places, e.g.
# -12.345; designs as letters, e.g. "A", and several designs as a tuple, e.g. ("A", "D").
# ---------------------------------------------------------------------------------------

LOOP_NAIVE: float | None = None  # the return of the loop with the naive bonus
LOOP_POTENTIAL: float | None = None  # the return of the loop with potential shaping

INTO_PUDDLE: str | None = None  # the design whose robot drives into the puddle
NEVER_ARRIVES: tuple | None = None  # the designs whose robot never reaches the dock


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a hall has hall.map.puddles and hall.map.slow (sets of cells), hall.dock (a cell)
#     and hall.states (a list of the cells the robot may stand on); a cell is (row, col);
#   - in reward, next_state == state means a bump into a wall.
# ---------------------------------------------------------------------------------------


def reward(hall, state, next_state) -> float:
    """The reward for the move from state to next_state.

    Design it so that on any hall, without slip and with γ = 1, the best policy for this
    reward:
      - reaches the dock from every cell;
      - never drives into a puddle;
      - arrives in the shortest time: a move or a bump takes 1, entering a slow zone 3.
    """
    raise NotImplementedError(
        "TODO: implement reward in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def potential_shaping(potential, state, next_state, done: bool, gamma: float) -> float:
    """F = gamma · potential(next_state) − potential(state).

    When done is True, potential(next_state) counts as 0: nothing follows the end.
    """
    raise NotImplementedError(
        "TODO: implement potential_shaping in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
