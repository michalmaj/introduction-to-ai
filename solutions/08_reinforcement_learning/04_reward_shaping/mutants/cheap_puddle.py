"""Mutant: reward gives a puddle a fixed penalty of 50.

Violated requirement: the robot never drives into a puddle, on any hall.
Common mistake in the lesson: "A fixed penalty".
"""

CAUGHT_BY = ("test_reward_works_on_other_maps",)

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

LOOP_NAIVE: float | None = 1.1
LOOP_POTENTIAL: float | None = -0.19

INTO_PUDDLE: str | None = "A"
NEVER_ARRIVES: tuple | None = ("B", "C")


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
    if next_state in hall.map.puddles:
        return -50.0  # enough on depot_puddles, too cheap on a long corridor
    if next_state == state:
        return -1.0
    if next_state in hall.map.slow:
        return -3.0
    return -1.0


def potential_shaping(potential, state, next_state, done: bool, gamma: float) -> float:
    """F = gamma · potential(next_state) − potential(state).

    When done is True, potential(next_state) counts as 0: nothing follows the end.
    """
    after = 0.0 if done else potential(next_state)
    return gamma * after - potential(state)
