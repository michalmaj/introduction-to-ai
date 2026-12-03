"""The open hall where the robots drive (lesson 4.6).

All geometry goes through the hall, as all costs go through ``problem.cost`` in the
optimization lessons. By default the hall is a loop: a robot that leaves through one
wall comes back through the opposite one, and the distance between two robots is
measured the short way, possibly across a wall. Most swarm simulations use such a
loop, so that the walls do not disturb the rules being studied. ``Hall(loop=False)``
has real walls instead: a robot bounces off them like a billiard ball.
"""

from __future__ import annotations

import math

from introai.swarm.fleet import Robot, Vector


class Hall:
    """A rectangle ``width`` × ``height`` in metres, a loop unless ``loop=False``."""

    def __init__(self, width: float = 20.0, height: float = 12.0, loop: bool = True) -> None:
        self.width = float(width)
        self.height = float(height)
        self.loop = loop

    def __repr__(self) -> str:
        kind = "loop" if self.loop else "walls"
        return f"Hall({self.width:g} × {self.height:g}, {kind})"

    def offset(self, p: Vector, q: Vector) -> Vector:
        """The shortest displacement from ``p`` to ``q``.

        On the loop each component goes the short way round: it is shifted by the
        hall's width (height) when it is longer than half of it. Exactly half stays
        as it is. With walls it is simply ``q − p``.
        """
        dx, dy = q[0] - p[0], q[1] - p[1]
        if self.loop:
            w, h = self.width, self.height
            if dx > w / 2:
                dx -= w
            elif dx < -w / 2:
                dx += w
            if dy > h / 2:
                dy -= h
            elif dy < -h / 2:
                dy += h
        return dx, dy

    def distance(self, p: Vector, q: Vector) -> float:
        """The length of :meth:`offset`."""
        return math.hypot(*self.offset(p, q))

    def move(self, position: Vector, velocity: Vector) -> Robot:
        """The robot after one step: ``position + velocity``, kept on the hall.

        On the loop the position wraps around. With walls it is mirrored at the wall
        it crossed, and that component of the velocity changes its sign.
        """
        (x, y), (vx, vy) = position, velocity
        x, y = x + vx, y + vy
        if self.loop:
            return Robot((_wrap(x, self.width), _wrap(y, self.height)), (vx, vy))
        x, vx = _bounce(x, vx, self.width)
        y, vy = _bounce(y, vy, self.height)
        return Robot((x, y), (vx, vy))


def _wrap(value: float, size: float) -> float:
    value %= size
    return 0.0 if value >= size else value  # -1e-17 % 20 gives 20.0


def _bounce(value: float, speed: float, size: float) -> tuple[float, float]:
    if value < 0:
        value, speed = -value, -speed
    elif value > size:
        value, speed = 2 * size - value, -speed
    return min(size, max(0.0, value)), speed
