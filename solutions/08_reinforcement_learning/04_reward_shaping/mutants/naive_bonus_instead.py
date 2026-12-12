"""Mutant: potential_shaping pays +1 for a move to a higher potential, and nothing back.

Violated requirement: shaping must be γ · Φ(next_state) − Φ(state), which keeps the best
policy; a one-sided bonus makes loops pay.
Common mistake in the lesson: "A bonus without a refund".
"""

CAUGHT_BY = ("test_potential_shaping_examples", "test_potential_shaping_keeps_the_best_policy")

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
        # Worse than any route: a route visits each cell at most once, at most 3 per cell.
        return -3.0 * len(hall.states) - 1.0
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
    return 1.0 if after > potential(state) else 0.0
