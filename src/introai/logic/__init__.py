"""Knowledge, logic and inference (module 5).

Formulas, the flooded hall, rules, CNF, and first-order terms and rules.
"""

from introai.logic.cnf import cnf_steps, negate, show_clause, to_cnf
from introai.logic.fol import (
    WAREHOUSE,
    Compound,
    Const,
    FolRule,
    Var,
    fol_forward_chain,
    parse_fol_rule,
    parse_term,
    read_fol_rules,
    subst,
)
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
    "WAREHOUSE",
    "Compound",
    "Const",
    "FolRule",
    "Var",
    "cnf_steps",
    "fol_forward_chain",
    "negate",
    "parse_fol_rule",
    "parse_term",
    "read_fol_rules",
    "show_clause",
    "subst",
    "to_cnf",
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
