"""Alternative: one constraint per pair of deliveries that checks every rule for the pair.

The constraint graph is the same complete graph; each relation simply says yes or no
for the ramp, forklift and order rules together. The domains are built as before.
"""

from introai.csp import CSP, Constraint
from introai.csp.schedule import DeliveryDay

# ---------------------------------------------------------------------------------------
# Part A: answers.
# ---------------------------------------------------------------------------------------

DOMAIN_SIZES: dict[str, int | None] = {"A": 3, "B": 8, "C": 6}

VIOLATIONS: list[str | None] = ["ramp", "none", "hours", "order", "cold", "forklift"]


# ---------------------------------------------------------------------------------------
# Part B: implementation.
# ---------------------------------------------------------------------------------------


def delivery_csp(day: DeliveryDay) -> CSP:
    """The delivery day as a CSP: one variable per delivery, values (ramp, start)."""
    domains = {
        d.name: [
            (ramp.name, start)
            for ramp in day.ramps
            if ramp.refrigerated or not d.refrigerated
            for start in range(day.opens, day.closes - d.duration + 1)
        ]
        for d in day.deliveries
    }
    order = set(day.precedence)

    def pair_rule(a, b):
        def allowed(x, y):
            overlap = x[1] < y[1] + b.duration and y[1] < x[1] + a.duration
            if overlap and x[0] == y[0]:
                return False
            if overlap and a.forklift is not None and a.forklift == b.forklift:
                return False
            if (a.name, b.name) in order and x[1] + a.duration > y[1]:
                return False
            if (b.name, a.name) in order and y[1] + b.duration > x[1]:
                return False
            return True

        return allowed

    deliveries = list(day.deliveries)
    constraints = [
        Constraint((a.name, b.name), pair_rule(a, b), "ramp, forklift and order")
        for i, a in enumerate(deliveries)
        for b in deliveries[i + 1 :]
    ]
    return CSP([d.name for d in deliveries], domains, constraints)
