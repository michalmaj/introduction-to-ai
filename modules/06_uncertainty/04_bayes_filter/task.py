"""Lesson 6.4: robot localization with a Bayes filter.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: three steps of the filter by hand on a five-cell corridor.
Part B: implement predict and update.

Check your work from the repository root:

    uv run pytest modules/06_uncertainty/04_bayes_filter
"""

# ---------------------------------------------------------------------------------------
# Part A: the corridor in "Your turn". Each belief is a list of five probabilities, for
# cells 0, 1, 2, 3 and 4, rounded to three decimal places, e.g.
# [0.125, 0.5, 0.125, 0.125, 0.125].
# ---------------------------------------------------------------------------------------

AFTER_READING: list[float] | None = None  # after the first reading, "station"
AFTER_MOVE: list[float] | None = None  # after the move
AFTER_SECOND_READING: list[float] | None = None  # after the second reading, "no station"
MOST_LIKELY_CELL: int | None = None  # the most likely cell at the end, e.g. 0


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - the corridor is a loop of n cells numbered 0 … n − 1: after cell n − 1 comes cell 0;
#   - a belief is a list of n probabilities: belief[i] = P(the robot is in cell i);
#   - a motion model is a dict {step: probability}, e.g. {0: 0.1, 1: 0.8, 2: 0.1}: with
#     that probability the robot moves `step` cells forward (a step may be 0, or larger
#     than n, which goes around the loop more than once);
#   - a likelihood is a list of n numbers: likelihood[i] = P(the reading | robot in cell i).
# ---------------------------------------------------------------------------------------


def predict(belief: list[float], motion: dict[int, float]) -> list[float]:
    """The motion step: a new belief after one move.

    The probability belief[i] goes to cell (i + step) % n with probability motion[step].
    When several cells move into the same cell, add their shares. Do not change the
    belief you are given.
    """
    raise NotImplementedError(
        "TODO: implement predict in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def update(belief: list[float], likelihood: list[float]) -> list[float]:
    """The sensor step: Bayes' rule over the cells.

    Multiply belief[i] by likelihood[i] for every cell, then divide each product by the
    sum of the products. When every product is 0 the reading is impossible: raise an
    error (a ValueError, or the ZeroDivisionError of a plain division). Do not change the
    lists you are given.
    """
    raise NotImplementedError(
        "TODO: implement update in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
