"""Proofs found by backward chaining (lesson 5.3)."""

from __future__ import annotations

from dataclasses import dataclass

from introai.logic.rules import Rule


@dataclass(frozen=True)
class Proof:
    """Why ``fact`` holds.

    - ``rule`` is the rule that concluded ``fact`` and ``premises`` the proofs of its
      premises, in the rule's order;
    - ``rule=None`` (and no premises) means ``fact`` is an observation answered "yes".
    """

    fact: str
    rule: Rule | None = None
    premises: tuple[Proof, ...] = ()
