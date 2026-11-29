"""Alternative: hours as sets, domains filtered from every (ramp, start) pair.

Two deliveries overlap when their sets of busy hours intersect. The domains are
built by generating every pair (ramp, hour of the day) and keeping those that
pass the hours and cooling rules; they are sets, so their order is arbitrary.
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
    every_pair = {(ramp, hour) for ramp in day.ramps for hour in range(day.opens, day.closes)}
    domains = {}
    for d in day.deliveries:
        domains[d.name] = {
            (ramp.name, start)
            for ramp, start in every_pair
            if start + d.duration <= day.closes and (ramp.refrigerated or not d.refrigerated)
        }

    def busy(value, duration):
        return set(range(value[1], value[1] + duration))

    def no_shared_hour(a, b, same_ramp_only):
        def allowed(x, y):
            if same_ramp_only and x[0] != y[0]:
                return True
            return not busy(x, a.duration) & busy(y, b.duration)

        return allowed

    constraints = []
    deliveries = list(day.deliveries)
    for i, a in enumerate(deliveries):
        for b in deliveries[i + 1 :]:
            constraints.append(Constraint((a.name, b.name), no_shared_hour(a, b, True), "ramp"))
            if a.forklift and a.forklift == b.forklift:
                constraints.append(
                    Constraint((a.name, b.name), no_shared_hour(a, b, False), "forklift")
                )
    for first, second in day.precedence:
        hours = day.delivery(first).duration
        constraints.append(
            Constraint((first, second), lambda x, y, h=hours: max(busy(x, h)) < y[1], "order")
        )
    return CSP([d.name for d in deliveries], domains, constraints)
