"""Knowledge, logic and inference (module 5): formulas, the flooded hall and rules."""

from introai.logic.formula import (
    And,
    Iff,
    Implies,
    Not,
    Or,
    Symbol,
    conjoin,
    equivalent,
    parse,
    show,
    symbols,
)
from introai.logic.hall import HALLS_DIR, FloodedHall, damp, water
from introai.logic.proof import Proof
from introai.logic.rules import (
    DIAGNOSES,
    RULES_DIR,
    Rule,
    final_conclusions,
    observations,
    parse_rule,
    read_rules,
    robot_diagnostics,
)

__all__ = [
    "DIAGNOSES",
    "HALLS_DIR",
    "RULES_DIR",
    "And",
    "FloodedHall",
    "Iff",
    "Implies",
    "Not",
    "Or",
    "Proof",
    "Rule",
    "Symbol",
    "conjoin",
    "damp",
    "equivalent",
    "final_conclusions",
    "observations",
    "parse",
    "parse_rule",
    "read_rules",
    "robot_diagnostics",
    "show",
    "symbols",
    "water",
]
