"""Mutant: "1, then 2" is scored with the value at point 3 instead of point 2.

Violated requirement: the best value comes from the two points the algorithm evaluated.
Common mistake in the lesson: "Counting a point that was never evaluated".
"""

CAUGHT_BY = ("test_part_a_best_left",)

# ---------------------------------------------------------------------------------------
# Part A, exercise 1: no free lunch on three points.
# The functions and the two algorithms are in the lesson, section "Your turn".
# List the functions in the lesson's order: f(1) f(2) f(3) = 000, 001, 010, …, 111.
# ---------------------------------------------------------------------------------------

# The best (lowest) value "1, then 2" has seen after two evaluations, for each function.
BEST_LEFT: list[int | None] = [0, 0, 0, 0, 0, 1, 0, 1]

# The same for "1, then 3".
BEST_JUMP: list[int | None] = [0, 0, 0, 0, 0, 1, 0, 1]

# The mean best value over all 8 functions: ["1, then 2", "1, then 3"].
MEANS_ALL: list[float | None] = [0.25, 0.25]

# The mean best value over the non-increasing functions: ["1, then 2", "1, then 3"].
MEANS_DECREASING: list[float | None] = [0.5, 0.25]


# ---------------------------------------------------------------------------------------
# Part A, exercise 2: forklift herd optimization (FHO) in the notation of PSO.
# For each FHO term write the PSO symbol it stands for, as a string, one of:
#     "x", "v", "p", "g", "w", "c1", "c2", "r1", "r2"
# ---------------------------------------------------------------------------------------

FHO_AS_PSO: dict[str, str | None] = {
    "location": "x",
    "momentum": "v",
    "favourite_spot": "p",
    "beacon": "g",
    "fatigue": "w",
    "first_mood": "r1",
    "second_mood": "r2",
}

# The value of c1 (and of c2) in FHO: the number that multiplies each mood.
TWO_KAPPA: float | None = 1.49618
