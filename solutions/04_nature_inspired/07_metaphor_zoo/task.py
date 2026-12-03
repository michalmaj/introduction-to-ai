"""Lesson 4.7: a critical look at the metaphor zoo.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: no free lunch counted by hand, and the "new" forklift herd algorithm rewritten
in the notation of particle swarm optimization.
This lesson has no Part B: the notebook does the full-size versions of both.

Check your work from the repository root:

    uv run pytest modules/04_nature_inspired/07_metaphor_zoo
"""

# ---------------------------------------------------------------------------------------
# Part A, exercise 1: no free lunch on three points.
# The functions and the two algorithms are in the lesson, section "Your turn".
# List the functions in the lesson's order: f(1) f(2) f(3) = 000, 001, 010, …, 111.
# ---------------------------------------------------------------------------------------

# The best (lowest) value "1, then 2" has seen after two evaluations, for each function.
BEST_LEFT: list[int | None] = [0, 0, 0, 0, 0, 0, 1, 1]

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
