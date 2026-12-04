"""Rules (definite clauses) and rule files (lessons 5.2 and 5.3).

A rule ``a & b => c`` says: when all premises hold, the conclusion holds. Rule files
have one rule per line; ``#`` starts a comment and blank lines are skipped. The
symbols that no rule concludes are *observations*: facts the system can only be
told, for example by asking the user.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

RULES_DIR = Path(__file__).resolve().parents[3] / "data" / "rules"

DIAGNOSES = [
    "replace_battery",
    "repair_charger",
    "reduce_load",
    "repair_motor",
    "replace_bearing",
    "inflate_tyre",
    "clean_lidar",
    "replace_lidar",
    "improve_coverage",
    "replace_radio",
]
"""The recommendations of ``robot_diagnostics.txt``, in the order a consultation tries them."""

_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")


@dataclass(frozen=True)
class Rule:
    """``premises[0] & premises[1] & … => conclusion``."""

    premises: tuple[str, ...]
    conclusion: str

    def __str__(self) -> str:
        return " & ".join(self.premises) + " => " + self.conclusion


def parse_rule(line: str) -> Rule:
    """Read one rule, e.g. ``parse_rule("a & b => c")``."""
    parts = line.split("=>")
    if len(parts) != 2:
        raise ValueError(f"a rule has the form 'a & b => c', got {line.strip()!r}")
    premises = tuple(p.strip() for p in parts[0].split("&"))
    conclusion = parts[1].strip()
    names = (*premises, conclusion)
    if not all(_NAME.match(name) for name in names):
        raise ValueError(f"a rule has the form 'a & b => c' with names, got {line.strip()!r}")
    if len(set(premises)) != len(premises):
        raise ValueError(f"a rule lists a premise twice: {line.strip()!r}")
    return Rule(premises, conclusion)


def read_rules(path: str | Path) -> list[Rule]:
    """The rules of a rule file, in file order."""
    rules = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            rules.append(parse_rule(line))
    return rules


def observations(rules: list[Rule]) -> list[str]:
    """The symbols that appear in premises but that no rule concludes, sorted."""
    concluded = {rule.conclusion for rule in rules}
    return sorted({p for rule in rules for p in rule.premises} - concluded)


def final_conclusions(rules: list[Rule]) -> list[str]:
    """The conclusions that no rule uses as a premise, in file order.

    For the robot diagnostics these are the recommendations (``DIAGNOSES``): the goals
    a consultation tries.
    """
    used = {p for rule in rules for p in rule.premises}
    found: list[str] = []
    for rule in rules:
        if rule.conclusion not in used and rule.conclusion not in found:
            found.append(rule.conclusion)
    return found


def robot_diagnostics() -> list[Rule]:
    """The rules of ``data/rules/robot_diagnostics.txt``."""
    return read_rules(RULES_DIR / "robot_diagnostics.txt")
