"""Lesson 5.3: backward chaining and an expert system.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: trace backward chaining by hand.
Part B: implement backward_chain and explain. Then talk to your expert system:

    uv run python modules/05_knowledge_and_logic/03_backward_chaining/consult.py

Check your work from the repository root:

    uv run pytest modules/05_knowledge_and_logic/03_backward_chaining
"""

from collections.abc import Callable

from introai.logic.proof import Proof
from introai.logic.rules import Rule

# ---------------------------------------------------------------------------------------
# Part A: the rules, goal and answers of "Your turn" in the lesson.
# ---------------------------------------------------------------------------------------

# The observations the system asks about, in the order it asks.
QUESTIONS: list[str] | None = None

# The chain of goals passed to ask when the system asks about c.
WHY: list[str] | None = None

# The lines of explain(proof) for the proof of g.
HOW: list[str] | None = None


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   - a rule has rule.premises (a tuple of names) and rule.conclusion (a name);
#   - an observation is a symbol that no rule concludes;
#   - ask(observation, chain) returns True or False; chain lists the goals from the top
#     goal down to the one whose rule needs the observation;
#   - Proof(fact, rule, premises): rule=None (and no premises) for an observation.
# ---------------------------------------------------------------------------------------


def backward_chain(rules: list[Rule], goal: str, ask: Callable) -> Proof | None:
    """Prove goal from the rules; return its proof, or None if it cannot be proved.

    An observation is asked about with ask(observation, chain), at most once: remember
    the answers. A derived goal tries the rules that conclude it in order, proving their
    premises from left to right and stopping at the first premise that fails. A goal that
    is already being proved higher up the chain fails (this stops cycles).
    """
    raise NotImplementedError(
        "TODO: implement backward_chain in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )


def explain(proof: Proof) -> list[str]:
    """How the proof's fact was established, one line per fact, depth first.

    "{fact}: from {p1} and {p2}" for a derived fact (the premises of its rule), then
    the lines of the premises' proofs; "{fact}: observed" for an observation. Each level
    deeper adds two spaces in front.
    """
    raise NotImplementedError(
        "TODO: implement explain in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
