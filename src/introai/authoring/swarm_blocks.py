"""Generated blocks for lesson 4.6: one robot's steering, rule by rule, and polarization.

- ``boids-table example=NAME lang=pl|en [show=inputs]``:
  - for a boids example: the robots (position, velocity, offset from M, distance, whether
    M sees them and whether they are inside M's personal space), then the three rules,
    the steered velocity and the speed limit;
  - for the polarization exercise: each robot's velocity, speed and heading, and the
    polarization.

For Part A exercises (``SWARM_EXERCISES``) lesson pages may show only the inputs.
"""

from __future__ import annotations

import math

from introai.swarm import reference
from introai.swarm.examples import SWARM_EXAMPLES, SWARM_EXERCISES, BoidsExample


class SwarmBlockError(ValueError):
    """A lesson 4.6 block that cannot be rendered."""


_TEXT = {
    "pl": {
        "loop": "Hala {w} × {h} m zamknięta w pętlę.",
        "walls": "Hala {w} × {h} m ze ścianami.",
        "rules": "Robot widzi na {radius} m, przestrzeń osobista ma {space} m. "
        "Wagi: separacja {s}, wyrównanie {a}, spójność {c}. "
        "Prędkość od {lo} do {hi} m na krok.",
        "header": "| Robot | Położenie | Prędkość |",
        "header_more": " Przesunięcie od M | Odległość | M go widzi? | W przestrzeni osobistej? |",
        "yes": "tak",
        "no": "nie",
        "separation": "- Separacja: {terms}. Razem {total}.",
        "separation_none": "- Separacja: nikt nie jest w przestrzeni osobistej M, więc {zero}.",
        "alignment": "- Wyrównanie: średnia prędkość widzianych robotów {mean} minus prędkość M "
        "{own} = {result}.",
        "cohesion": "- Spójność: średnie przesunięcie do widzianych robotów = {result}.",
        "nobody": "- M nie widzi żadnego robota, więc wszystkie trzy reguły dają {zero}.",
        "steered": "- Po sterowaniu: {own} + {s} · separacja + {a} · wyrównanie + {c} · spójność "
        "= {result}, prędkość {speed}.",
        "within": "- Prędkość mieści się w granicach, więc nowa prędkość M to {v}.",
        "above": "- Prędkość {speed} przekracza {limit}, więc skracamy wektor do tej długości: "
        "nowa prędkość M to {v}.",
        "below": "- Prędkość {speed} jest mniejsza niż {limit}, więc wydłużamy wektor do tej "
        "długości: nowa prędkość M to {v}.",
        "cancelled": "- Sterowanie znosi prędkość do zera, więc M zachowuje starą prędkość {v}.",
        "pol_header": "| Robot | Prędkość |",
        "pol_more": " Szybkość | Kierunek |",
        "pol_sum": "Suma kierunków {total}, jej długość {length}, polaryzacja {length} / {n} "
        "= {phi}.",
    },
    "en": {
        "loop": "A {w} × {h} m hall closed into a loop.",
        "walls": "A {w} × {h} m hall with walls.",
        "rules": "A robot sees {radius} m far, the personal space is {space} m. "
        "Weights: separation {s}, alignment {a}, cohesion {c}. "
        "Speed from {lo} to {hi} m per step.",
        "header": "| Robot | Position | Velocity |",
        "header_more": " Offset from M | Distance | Seen by M? | Inside the personal space? |",
        "yes": "yes",
        "no": "no",
        "separation": "- Separation: {terms}. Total {total}.",
        "separation_none": "- Separation: nobody is inside M's personal space, so {zero}.",
        "alignment": "- Alignment: the mean velocity of the robots M sees {mean} minus M's "
        "velocity {own} = {result}.",
        "cohesion": "- Cohesion: the mean offset to the robots M sees = {result}.",
        "nobody": "- M sees no robot, so all three rules give {zero}.",
        "steered": "- After steering: {own} + {s} · separation + {a} · alignment + {c} · cohesion "
        "= {result}, speed {speed}.",
        "within": "- The speed is within the limits, so M's new velocity is {v}.",
        "above": "- The speed {speed} is above {limit}, so the vector is shortened to that "
        "length: M's new velocity is {v}.",
        "below": "- The speed {speed} is below {limit}, so the vector is lengthened to that "
        "length: M's new velocity is {v}.",
        "cancelled": "- The steering cancels the velocity, so M keeps its old velocity {v}.",
        "pol_header": "| Robot | Velocity |",
        "pol_more": " Speed | Heading |",
        "pol_sum": "The headings add up to {total}, of length {length}, so the polarization is "
        "{length} / {n} = {phi}.",
    },
}


def reveals_answers(kind: str, params: dict[str, str]) -> bool:
    """Whether a block would show the answer of a Part A exercise."""
    return (
        kind == "boids-table"
        and params.get("example") in SWARM_EXERCISES
        and params.get("show") != "inputs"
    )


def _num(value: float, params: dict[str, str], digits: int = 4) -> str:
    value = round(value, digits)
    if value == 0:
        value = 0.0
    text = f"{value:g}".replace("-", "−")
    return text.replace(".", ",") if params.get("lang") == "pl" else text


def _vec(v, params: dict[str, str], digits: int = 4) -> str:
    sep = "; " if params.get("lang") == "pl" else ", "
    return "(" + sep.join(_num(x, params, digits) for x in v) + ")"


def _setup(params: dict[str, str]):
    name = params.get("example")
    if name not in SWARM_EXAMPLES:
        raise SwarmBlockError(f"unknown example {name!r}")
    lang = params.get("lang")
    if lang not in _TEXT:
        raise SwarmBlockError(f"lang must be pl or en, got {lang!r}")
    show = params.get("show", "all")
    if show not in {"inputs", "all"}:
        raise SwarmBlockError(f"show must be inputs or all, got {show!r}")
    return SWARM_EXAMPLES[name](), _TEXT[lang], show == "inputs"


def render_boids_table(params: dict[str, str]) -> str:
    example, text, inputs = _setup(params)
    if isinstance(example, BoidsExample):
        return _boids(example, text, inputs, params)
    return _polarization(example, text, inputs, params)


def _boids(ex: BoidsExample, text: dict, inputs: bool, params: dict) -> str:
    hall, fleet, rules = ex.hall, ex.fleet, ex.rules
    n = lambda value: _num(value, params)  # noqa: E731
    intro = text["loop" if hall.loop else "walls"].format(w=n(hall.width), h=n(hall.height))
    intro += " " + text["rules"].format(
        radius=n(rules.radius), space=n(rules.personal_space), s=n(rules.separation),
        a=n(rules.alignment), c=n(rules.cohesion), lo=n(rules.min_speed), hi=n(rules.max_speed),
    )  # fmt: skip
    header = text["header"] + ("" if inputs else text["header_more"])
    columns = header.count("|") - 1
    lines = [header, "|" + "---|" * columns]
    me = fleet[0]
    seen = reference.neighbours(hall, fleet, 0, rules.radius)
    for j, (name, robot) in enumerate(zip(ex.names, fleet, strict=True)):
        cells = [name, _vec(robot.position, params), _vec(robot.velocity, params)]
        if not inputs:
            if j == 0:
                cells += ["", "", "", ""]
            else:
                offset = hall.offset(me.position, robot.position)
                distance = math.hypot(*offset)
                inside = 0 < distance < rules.personal_space
                cells += [
                    _vec(offset, params),
                    _num(distance, params, 3),
                    text["yes"] if j in seen else text["no"],
                    text["yes"] if j in seen and inside else text["no"],
                ]
        lines.append("|" + "|".join(f" {c} " if c else " " for c in cells) + "|")
    table = "\n".join(lines)
    if inputs:
        return intro + "\n\n" + table
    return intro + "\n\n" + table + "\n\n" + "\n".join(_steps(ex, seen, text, params))


def _steps(ex: BoidsExample, seen: list[int], text: dict, params: dict) -> list[str]:
    hall, fleet, rules = ex.hall, ex.fleet, ex.rules
    me = fleet[0]
    others = [fleet[j] for j in seen]
    zero = _vec((0.0, 0.0), params)
    lines = []
    if not others:
        lines.append(text["nobody"].format(zero=zero))
    else:
        terms = []
        for j in seen:
            dx, dy = hall.offset(me.position, fleet[j].position)
            d2 = dx * dx + dy * dy
            if 0 < d2 < rules.personal_space**2:
                push = (-dx / d2, -dy / d2)
                terms.append(
                    f"{ex.names[j]}: −{_vec((dx, dy), params)} / {_num(d2, params)} "
                    f"= {_vec(push, params)}"
                )
        separation = reference.separation(hall, me, others, rules.personal_space)
        if terms:
            lines.append(
                text["separation"].format(terms="; ".join(terms), total=_vec(separation, params))
            )
        else:
            lines.append(text["separation_none"].format(zero=zero))
        mean = (
            sum(o.velocity[0] for o in others) / len(others),
            sum(o.velocity[1] for o in others) / len(others),
        )
        lines.append(
            text["alignment"].format(
                mean=_vec(mean, params),
                own=_vec(me.velocity, params),
                result=_vec(reference.alignment(me, others), params),
            )
        )
        lines.append(
            text["cohesion"].format(result=_vec(reference.cohesion(hall, me, others), params))
        )
    s = reference.separation(hall, me, others, rules.personal_space)
    a = reference.alignment(me, others)
    c = reference.cohesion(hall, me, others)
    steered = tuple(
        me.velocity[k] + rules.separation * s[k] + rules.alignment * a[k] + rules.cohesion * c[k]
        for k in range(2)
    )
    speed = math.hypot(*steered)
    lines.append(
        text["steered"].format(
            own=_vec(me.velocity, params), s=_num(rules.separation, params),
            a=_num(rules.alignment, params), c=_num(rules.cohesion, params),
            result=_vec(steered, params), speed=_num(speed, params, 3),
        )
    )  # fmt: skip
    final = _vec(reference.new_velocity(hall, fleet, 0, rules), params)
    if speed == 0:
        lines.append(text["cancelled"].format(v=final))
    elif speed > rules.max_speed:
        lines.append(
            text["above"].format(
                speed=_num(speed, params, 3), limit=_num(rules.max_speed, params), v=final
            )
        )
    elif speed < rules.min_speed:
        lines.append(
            text["below"].format(
                speed=_num(speed, params, 3), limit=_num(rules.min_speed, params), v=final
            )
        )
    else:
        lines.append(text["within"].format(v=final))
    return lines


def _polarization(fleet, text: dict, inputs: bool, params: dict) -> str:
    header = text["pol_header"] + ("" if inputs else text["pol_more"])
    columns = header.count("|") - 1
    lines = [header, "|" + "---|" * columns]
    sx = sy = 0.0
    for k, robot in enumerate(fleet, start=1):
        cells = [str(k), _vec(robot.velocity, params)]
        if not inputs:
            speed = math.hypot(*robot.velocity)
            heading = (robot.velocity[0] / speed, robot.velocity[1] / speed)
            sx, sy = sx + heading[0], sy + heading[1]
            cells += [_num(speed, params), _vec(heading, params)]
        lines.append("| " + " | ".join(cells) + " |")
    table = "\n".join(lines)
    if inputs:
        return table
    length = math.hypot(sx, sy)
    summary = text["pol_sum"].format(
        total=_vec((sx, sy), params),
        length=_num(length, params),
        n=len(fleet),
        phi=_num(reference.polarization(fleet), params),
    )
    return table + "\n\n" + summary


RENDERERS = {"boids-table": render_boids_table}
