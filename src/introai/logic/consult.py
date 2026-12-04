"""A console dialog with a rule-based expert system (lesson 5.3).

``consult`` tries the goals (diagnoses) in order with backward chaining. Whenever the
rules need an observation it asks the user, who answers ``yes``, ``no`` or ``why``.
"why" shows the chain of goals the system is working on. When a goal is proved, the
system states the diagnosis and explains how it got there.

The dialog is written against ``read`` and ``write`` functions, so tests can play the
user; the lesson's ``consult.py`` passes ``input`` and ``print``.
"""

from __future__ import annotations

from collections.abc import Callable


def why_text(observation: str, chain: list[str]) -> str:
    """The answer to "why are you asking?": the chain of goals, innermost first."""
    if not chain:
        return f"You asked about {observation} directly."
    parts = [f"I am trying to establish {chain[-1]}"]
    parts += [f"which is needed for {goal}" for goal in reversed(chain[:-1])]
    return ", ".join(parts) + "."


class _Interrupted(Exception):
    pass


def consult(
    rules,
    goals: list[str],
    backward_chain: Callable,
    explain: Callable,
    read: Callable[[str], str] | None = None,
    write: Callable[[str], None] | None = None,
) -> str | None:
    """Run a consultation; return the diagnosis (the first goal proved) or None.

    ``read`` and ``write`` default to ``input`` and ``print`` (looked up when called).
    """
    read = read or input
    write = write or print
    answers: dict[str, bool] = {}

    def ask(observation: str, chain: list[str]) -> bool:
        if observation in answers:
            return answers[observation]
        while True:
            try:
                reply = read(f"Is it true that {observation}? [yes/no/why] ").strip().lower()
            except EOFError:
                raise _Interrupted from None
            if reply in ("y", "yes"):
                answers[observation] = True
                return True
            if reply in ("n", "no"):
                answers[observation] = False
                return False
            if reply in ("w", "why"):
                write(why_text(observation, list(chain)))
            else:
                write("Please answer yes, no or why.")

    try:
        for goal in goals:
            proof = backward_chain(rules, goal, ask)
            if proof is not None:
                write(f"Diagnosis: {goal}")
                write("How I know:")
                for line in explain(proof):
                    write("  " + line)
                return goal
    except _Interrupted:
        write("Consultation interrupted.")
        return None
    write("No diagnosis found.")
    return None
