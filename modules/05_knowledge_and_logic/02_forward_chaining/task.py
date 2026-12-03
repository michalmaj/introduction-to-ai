"""Lesson 5.2: rules and forward chaining.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: trace forward chaining by hand.
Part B: implement forward_chain and fc_entails.

Check your work from the repository root:

    uv run pytest modules/05_knowledge_and_logic/02_forward_chaining
"""

from collections import deque  # noqa: F401

from introai.logic.rules import Rule

# ---------------------------------------------------------------------------------------
# Part A: the rules and facts of "Your turn" in the lesson.
# ---------------------------------------------------------------------------------------

# The facts in the order they are taken from the agenda for the first time.
ORDER: list[str] | None = None

# Each rule's count (premises not yet known) at the end, for rules 1–7.
COUNTS: list[int] | None = None


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a rule has rule.premises (a tuple of symbol names) and rule.conclusion (a name);
#   - facts are symbol names (strings);
#   - the agenda is a queue (first in, first out), e.g. collections.deque.
# ---------------------------------------------------------------------------------------


def forward_chain(rules: list[Rule], facts: list[str]) -> list[str]:
    """Every fact known at the end, in the order it is taken from the agenda for the first time.

    The agenda starts with facts in the given order. Take facts from its front; skip a
    fact that is already known. For a new fact, go through the rules in order and lower
    the count of each rule that has the fact among its premises; when a count reaches 0,
    put the rule's conclusion at the end of the agenda.
    """
    raise NotImplementedError(
        "TODO: implement forward_chain in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def fc_entails(rules: list[Rule], facts: list[str], query: str) -> bool:
    """Does forward chaining from facts reach query?"""
    raise NotImplementedError(
        "TODO: implement fc_entails in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
