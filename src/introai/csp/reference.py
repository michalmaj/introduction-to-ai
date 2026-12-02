"""Reference CSP algorithms: backtracking, its heuristics, forward checking and AC-3.

These are the course's own versions of what students write in lessons 3.4–3.6.
They follow AIMA (4th ed., chapter 6):

- :func:`backtracking_search` is Fig. 6.5. It picks a variable with ``select``,
  tries its values in the order given by ``order``, checks each value against the
  assigned neighbours and then calls ``inference``, which returns the new current
  domains, or ``None`` when some domain became empty;
- the heuristics are :func:`first_unassigned` and :func:`mrv` (variables) and
  :func:`domain_order` and :func:`lcv` (values);
- the inferences are :func:`no_inference`, :func:`forward_check` and :func:`mac`;
- :func:`ac3` is Fig. 6.3, with a FIFO queue that never holds the same arc twice.

Current domains are a ``dict`` from variable to a tuple of values. Every
function returns new domains and leaves the ones it was given unchanged, except
:func:`revise`, which narrows ``domains[x]`` in place as in the book.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Callable, Iterable, Mapping

from introai.csp.core import CSP
from introai.trace import emit, wants

Domains = dict
Assignment = dict


# --- choosing a variable ---------------------------------------------------------------


def first_unassigned(csp: CSP, assignment: Assignment, domains: Domains):
    """The first unassigned variable in ``csp.variables`` order."""
    return next(var for var in csp.variables if var not in assignment)


def mrv(csp: CSP, assignment: Assignment, domains: Domains):
    """The unassigned variable with the fewest values left (minimum remaining values).

    Ties go to the variable with more unassigned neighbours (the degree heuristic),
    and remaining ties to the one that comes first in ``csp.variables``.
    """
    best, best_key = None, None
    for i, var in enumerate(csp.variables):
        if var in assignment:
            continue
        degree = sum(1 for other in csp.neighbours(var) if other not in assignment)
        key = (len(domains[var]), -degree, i)
        if best_key is None or key < best_key:
            best, best_key = var, key
    return best


# --- ordering values -------------------------------------------------------------------


def domain_order(csp: CSP, var, assignment: Assignment, domains: Domains) -> list:
    """The values of ``var`` in the order of its current domain."""
    return list(domains[var])


def lcv(csp: CSP, var, assignment: Assignment, domains: Domains) -> list:
    """The values of ``var``, the least constraining first.

    A value's cost is how many values it would remove from the current domains of
    the unassigned neighbours. Values with equal cost keep the domain order.
    """

    def ruled_out(value) -> int:
        return sum(
            1
            for other in csp.neighbours(var)
            if other not in assignment
            for y in domains[other]
            if not csp.satisfies(var, value, other, y)
        )

    return sorted(domains[var], key=ruled_out)


# --- inference -------------------------------------------------------------------------


def no_inference(csp: CSP, var, value, assignment: Assignment, domains: Domains) -> Domains:
    """No inference: the current domains stay as they are."""
    return domains


def forward_check(csp: CSP, var, value, assignment: Assignment, domains: Domains):
    """Remove the values of unassigned neighbours that conflict with ``var = value``.

    Returns new domains, in which ``var`` keeps only ``value``, or ``None`` as soon as
    a neighbour has no value left (a wipeout).
    """
    new = dict(domains)
    new[var] = (value,)
    for other in csp.neighbours(var):
        if other in assignment:
            continue
        kept = tuple(y for y in domains[other] if csp.satisfies(var, value, other, y))
        if not kept:
            return None
        new[other] = kept
    return new


def revise(csp: CSP, domains: Domains, x, y) -> bool:
    """Remove the values of ``x`` that no value of ``y`` supports; True if any were removed."""
    kept = tuple(vx for vx in domains[x] if any(csp.satisfies(x, vx, y, vy) for vy in domains[y]))
    if len(kept) < len(domains[x]):
        domains[x] = kept
        return True
    return False


def ac3(csp: CSP, domains: Mapping | None = None, arcs: Iterable[tuple] | None = None):
    """Make every arc consistent; return the narrowed domains, or ``None`` on a wipeout.

    It starts from ``domains`` (by default ``csp.domains``) and from the queue
    ``arcs`` (by default every arc (x, y) in both directions). It works on a copy,
    so its argument is unchanged. When a ``"revise"`` event is wanted, every arc it
    takes from the queue is reported with the values removed from ``x``, the new
    domain of ``x`` and the arcs added to the queue.
    """
    domains = dict(csp.domains if domains is None else domains)
    if arcs is None:
        arcs = [(x, y) for x in csp.variables for y in csp.neighbours(x)]
    queue = deque()
    queued = set()
    for arc in arcs:
        if arc not in queued:
            queue.append(arc)
            queued.add(arc)
    while queue:
        x, y = queue.popleft()
        queued.discard((x, y))
        before = domains[x]
        changed = revise(csp, domains, x, y)
        added = []
        if changed and domains[x]:
            for z in csp.neighbours(x):
                if z != y and (z, x) not in queued:
                    queue.append((z, x))
                    queued.add((z, x))
                    added.append((z, x))
        if wants("revise"):
            removed = tuple(v for v in before if v not in domains[x])
            emit("revise", arc=(x, y), removed=removed, domain=domains[x], added=added)
        if changed and not domains[x]:
            return None
    return domains


def mac(csp: CSP, var, value, assignment: Assignment, domains: Domains):
    """Maintaining arc consistency: ``var`` keeps only ``value``, then AC-3 from its arcs.

    The queue starts with the arcs (n, var) for every unassigned neighbour n.
    """
    new = dict(domains)
    new[var] = (value,)
    arcs = [(other, var) for other in csp.neighbours(var) if other not in assignment]
    return ac3(csp, new, arcs)


# --- search ----------------------------------------------------------------------------

Select = Callable[[CSP, Assignment, Domains], object]
Order = Callable[[CSP, object, Assignment, Domains], list]
Inference = Callable[[CSP, object, object, Assignment, Domains], Domains | None]


def backtracking_search(
    csp: CSP,
    select: Select = first_unassigned,
    order: Order = domain_order,
    inference: Inference = no_inference,
):
    """A complete, consistent assignment, or ``None`` when there is none (AIMA Fig. 6.5).

    Each value that passes ``csp.consistent`` is assigned and reported as an
    ``"assign"`` event (``var``, ``value``), even if inference then rejects it.
    """

    def backtrack(assignment: Assignment, domains: Domains):
        if len(assignment) == len(csp.variables):
            return dict(assignment)
        var = select(csp, assignment, domains)
        for value in order(csp, var, assignment, domains):
            if not csp.consistent(var, value, assignment):
                continue
            emit("assign", var=var, value=value)
            assignment[var] = value
            new = inference(csp, var, value, assignment, domains)
            if new is not None:
                result = backtrack(assignment, new)
                if result is not None:
                    return result
            del assignment[var]
        return None

    return backtrack({}, dict(csp.domains))


def count_solutions(csp: CSP, cap: int | None = None) -> int:
    """How many solutions ``csp`` has, counting with MRV and forward checking.

    With ``cap`` it stops as soon as it has found that many.
    """
    found = 0

    def backtrack(assignment: Assignment, domains: Domains) -> bool:
        nonlocal found
        if len(assignment) == len(csp.variables):
            found += 1
            return cap is not None and found >= cap
        var = mrv(csp, assignment, domains)
        for value in domains[var]:
            if not csp.consistent(var, value, assignment):
                continue
            assignment[var] = value
            new = forward_check(csp, var, value, assignment, domains)
            if new is not None and backtrack(assignment, new):
                return True
            del assignment[var]
        return False

    backtrack({}, dict(csp.domains))
    return found


# --- the warehouse delivery day ---------------------------------------------------------


def _apart(da: int, db: int) -> Callable[[tuple, tuple], bool]:
    """Two placements (ramp, start) whose hours [start, start + duration) do not overlap."""

    def apart(x, y):
        return x[1] + da <= y[1] or y[1] + db <= x[1]

    return apart


def delivery_csp(day) -> CSP:
    """The delivery day as a CSP (the model of lesson 3.4).

    One variable per delivery, in file order; its value is ``(ramp name, start)``.
    The hours, cooling and arrival rules narrow the domains (ramps in file order, then
    start hours ascending). The ramp, order and forklift rules are binary constraints
    named ``"ramp"``, ``"order"`` and ``"forklift"``.
    """
    from introai.csp.core import Constraint

    domains = {
        d.name: [
            (ramp.name, start)
            for ramp in day.ramps
            if ramp.refrigerated or not d.refrigerated
            for start in range(day.arrival(d), day.closes - d.duration + 1)
        ]
        for d in day.deliveries
    }
    constraints = []
    deliveries = list(day.deliveries)
    for i, a in enumerate(deliveries):
        for b in deliveries[i + 1 :]:
            apart = _apart(a.duration, b.duration)

            def same_ramp_apart(x, y, apart=apart):
                return x[0] != y[0] or apart(x, y)

            constraints.append(Constraint((a.name, b.name), same_ramp_apart, "ramp"))
            if a.forklift is not None and a.forklift == b.forklift:
                constraints.append(Constraint((a.name, b.name), apart, "forklift"))
    for first, second in day.precedence:
        duration = day.delivery(first).duration

        def before(x, y, duration=duration):
            return x[1] + duration <= y[1]

        constraints.append(Constraint((first, second), before, "order"))
    return CSP([d.name for d in deliveries], domains, constraints)


def schedule_violations(day, schedule: Mapping) -> list[tuple[str, tuple[str, ...]]]:
    """Every broken rule of ``schedule`` as ``(rule, names)``, independent of any model.

    The rules are ``"hours"``, ``"arrival"``, ``"cold"``, ``"ramp"``, ``"order"`` and
    ``"forklift"``;
    a delivery with no place is ``"missing"`` and one at a ramp the day does not
    have is ``"unknown ramp"``. An empty list means the schedule is valid.
    """
    problems: list[tuple[str, tuple[str, ...]]] = []
    ramps = {ramp.name: ramp for ramp in day.ramps}
    placed = []
    for d in day.deliveries:
        if d.name not in schedule:
            problems.append(("missing", (d.name,)))
            continue
        ramp, start = schedule[d.name]
        if ramp not in ramps:
            problems.append(("unknown ramp", (d.name,)))
            continue
        if start < day.opens or start + d.duration > day.closes:
            problems.append(("hours", (d.name,)))
        elif start < day.arrival(d):
            problems.append(("arrival", (d.name,)))
        if d.refrigerated and not ramps[ramp].refrigerated:
            problems.append(("cold", (d.name,)))
        placed.append((d, ramp, start))

    def overlap(p, q) -> bool:
        return p[2] < q[2] + q[0].duration and q[2] < p[2] + p[0].duration

    for i, p in enumerate(placed):
        for q in placed[i + 1 :]:
            if p[1] == q[1] and overlap(p, q):
                problems.append(("ramp", (p[0].name, q[0].name)))
            if p[0].forklift is not None and p[0].forklift == q[0].forklift and overlap(p, q):
                problems.append(("forklift", (p[0].name, q[0].name)))
    where = {p[0].name: p for p in placed}
    for first, second in day.precedence:
        if first in where and second in where:
            if where[first][2] + where[first][0].duration > where[second][2]:
                problems.append(("order", (first, second)))
    return problems
