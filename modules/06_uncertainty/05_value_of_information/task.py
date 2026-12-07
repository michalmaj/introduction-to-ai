"""Lesson 6.5: the value of information.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: the value of checking a ramp, by hand.
Part B: implement value_of_information and best_test.

Check your work from the repository root:

    uv run pytest modules/06_uncertainty/05_value_of_information
"""

# ---------------------------------------------------------------------------------------
# Part A: the ramp in "Your turn". Expected utilities are minus minutes, so they are
# negative; write them, and the VPI, rounded to one decimal place, e.g. -7.5 or 1.5.
# ---------------------------------------------------------------------------------------

EU_WITHOUT: float | None = None  # the best expected utility without checking the floor
BEST_WITHOUT: str | None = None  # the best action without checking: "ramp" or "lift"
EU_WITH: float | None = None  # the expected utility with perfect information
VPI: float | None = None  # the value of perfect information about the floor
CHECK_WORTH_6_MIN: bool | None = None  # does a check that takes 6 minutes pay off?


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - network: a Bayesian network of lesson 6.2 with binary variables;
#   - evidence: a dict {variable: True or False} of what is known;
#   - ask(network, variable, evidence) returns {True: p, False: 1 - p}, the distribution
#     of the variable given the evidence (like enumeration_ask in lesson 6.2);
#   - decide(evidence) returns (the best action, its expected utility) given the
#     evidence (like best_action in lesson 6.3);
#   - tests: a dict {test name: (the variable it reveals, its cost in minutes)}.
# ---------------------------------------------------------------------------------------


def value_of_information(network, evidence: dict, variable: str, ask, decide) -> float:
    """The value of perfect information about `variable` (VPI), in units of utility.

    For each value x of the variable, take P(variable = x | evidence) times the expected
    utility of the best decision when x is known as well. Sum these, then subtract the
    expected utility of the best decision now. The variable is not in the evidence. Do
    not change the evidence you are given.
    """
    raise NotImplementedError(
        "TODO: implement value_of_information in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def best_test(network, evidence: dict, tests: dict, ask, decide) -> tuple[str, float] | None:
    """The test worth running next: (its name, its VPI minus its cost), or None.

    Consider only the tests whose variable is not in the evidence. Return the test with
    the largest VPI − cost if that is above 0; on a tie, the test that comes first in
    `tests`. If no test is worth its cost, return None. Do not change the evidence.
    """
    raise NotImplementedError(
        "TODO: implement best_test in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
