"""Mutant: compares the times of a forklift's deliveries only when they share a ramp.

Violated requirement: two deliveries with the same forklift never overlap, whatever their ramps.
Common mistake in the lesson: "A forklift checked at one ramp only".
"""

from introai.csp import CSP, Constraint
from introai.csp.schedule import DeliveryDay

CAUGHT_BY = ("test_rejects_a_forklift_in_two_places",)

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
    domains = {}
    for d in day.deliveries:
        domains[d.name] = [
            (ramp.name, start)
            for ramp in day.ramps
            if ramp.refrigerated or not d.refrigerated  # rule 2: cold
            for start in range(day.opens, day.closes - d.duration + 1)  # rule 1: hours
        ]

    def apart(da, db):
        """The hours [x, x + da) and [y, y + db) do not overlap (touching is fine)."""
        return lambda x, y: x[1] + da <= y[1] or y[1] + db <= x[1]

    constraints = []
    deliveries = list(day.deliveries)
    for i, a in enumerate(deliveries):
        for b in deliveries[i + 1 :]:
            not_overlapping = apart(a.duration, b.duration)
            constraints.append(  # rule 3: one truck at a time at a ramp
                Constraint(
                    (a.name, b.name),
                    lambda x, y, f=not_overlapping: x[0] != y[0] or f(x, y),
                    "ramp",
                )
            )
            if a.forklift is not None and a.forklift == b.forklift:  # rule 5: forklifts
                constraints.append(
                    Constraint(
                        (a.name, b.name),
                        lambda x, y, f=not_overlapping: x[0] != y[0] or f(x, y),
                        "forklift",
                    )
                )
    for first, second in day.precedence:  # rule 4: order
        duration = day.delivery(first).duration
        constraints.append(
            Constraint((first, second), lambda x, y, d=duration: x[1] + d <= y[1], "order")
        )
    return CSP([d.name for d in deliveries], domains, constraints)
