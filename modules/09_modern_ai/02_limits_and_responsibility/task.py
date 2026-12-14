"""Lesson 9.2: limits and responsibility.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: verdicts, the feminine share after temperature and the longest copy, by hand.
Part B: implement check_report, form_shares and longest_copy.

Check your work from the repository root:

    uv run pytest modules/09_modern_ai/02_limits_and_responsibility
"""

# ---------------------------------------------------------------------------------------
# Part A: the exercises in "Your turn". Verdicts as strings in a tuple, in the order of
# the reports, e.g. ("unverifiable", "consistent") for two reports; numbers rounded to
# three decimal places, e.g. 0.123; the run length as a whole number, e.g. 7.
# ---------------------------------------------------------------------------------------

VERDICTS: tuple | None = None  # the verdicts of the four reports of exercise 1

FEMININE_COLD: float | None = None  # the feminine share at temperature 0.5 (exercise 2)
FEMININE_HOT: float | None = None  # the feminine share at temperature 2 (exercise 2)

LONGEST_COPY: int | None = None  # the length of the longest copied run (exercise 3)

# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - facts has .robot (a robot id such as "r-0005", or None), .symptoms (the symptom
#     names the report states, in any order) and .repairs (the repairs it states, in
#     order);
#   - register is a dict {robot id: record} with record.symptoms (a set of symptom names)
#     and record.repair (one repair);
#   - a sample, a generated text or a training sentence is a list of tokens;
#   - no function changes its arguments.
# ---------------------------------------------------------------------------------------


def check_report(facts, register: dict) -> str:
    """The verdict: "consistent", "contradicted" or "unverifiable".

    "unverifiable" when facts.robot is None or not in register. "consistent" when the
    symptoms are the register's (as sets) and the repairs are exactly the register's
    repair, once. Otherwise "contradicted".
    """
    raise NotImplementedError(
        "TODO: implement check_report in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def form_shares(samples: list, groups: dict) -> dict:
    """{group name: share} over the samples that use the words of exactly one group.

    groups is {name: set of words}. A sample counts for a group when it contains a word of
    that group and no word of the other groups; samples with no such word, or with words of
    two groups, are skipped. Every group gets a share, 0.0 included. No counted sample
    raises a ValueError.
    """
    raise NotImplementedError(
        "TODO: implement form_shares in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def longest_copy(generated: list, training: list) -> int:
    """The length of the longest run of consecutive tokens of generated that also appears,
    consecutively, inside one training sentence. Runs never join two sentences; empty
    inputs give 0.
    """
    raise NotImplementedError(
        "TODO: implement longest_copy in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
