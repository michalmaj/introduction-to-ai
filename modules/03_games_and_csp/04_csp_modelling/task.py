"""Lesson 3.4: modelling constraint satisfaction problems.

Read the lesson first: README.pl.md (Polish) or README.md (English) in this directory.

Part A: count the domains of the mini day and check six schedules by hand.
Part B: implement delivery_csp(), the delivery day as a CSP.

Check your work from the repository root:

    uv run pytest modules/03_games_and_csp/04_csp_modelling
"""

from introai.csp import CSP, Constraint  # noqa: F401  (you will need Constraint)
from introai.csp.schedule import DeliveryDay

# ---------------------------------------------------------------------------------------
# Part A: compute it by hand.
# The mini day and the six schedules are in the lesson, section "Your turn".
# ---------------------------------------------------------------------------------------

# How many values (ramp, start) each delivery of the mini day has left after the
# hours and cooling rules, for example {"A": 0, "B": 0, "C": 0}.
DOMAIN_SIZES: dict[str, int | None] = {"A": None, "B": None, "C": None}

# For each of the six schedules, in order, the rule it breaks: "hours", "cold", "ramp",
# "order" or "forklift", or "none" when the schedule is valid. Each breaks at most one rule.
VIOLATIONS: list[str | None] = [None, None, None, None, None, None]


# ---------------------------------------------------------------------------------------
# Part B: implementation.
#   delivery_csp(day) returns CSP(variables, domains, constraints) where
#   - the variables are the names of day.deliveries, in that order;
#   - the value of a delivery is a tuple (ramp name, start hour), e.g. ("R1", 6);
#   - the domains already keep the hours rule and the cooling rule;
#   - the constraints are binary: Constraint((name_a, name_b), relation, "ramp"), where
#     relation(value_a, value_b) is True when the pair is allowed. Write one for each
#     rule that involves two deliveries: the ramp rule, the order rule and the forklift
#     rule, and name them "ramp", "order" and "forklift".
#   Useful: day.opens, day.closes, day.ramps (name, refrigerated),
#   day.deliveries (name, duration, refrigerated, forklift), day.precedence (pairs of names).
# ---------------------------------------------------------------------------------------


def delivery_csp(day: DeliveryDay) -> CSP:
    """The delivery day as a CSP: one variable per delivery, values (ramp, start)."""
    raise NotImplementedError(
        "TODO: implement delivery_csp in task.py (or set IMPLEMENTATION = "
        '"reference" in the notebook\'s first cell)'
    )
