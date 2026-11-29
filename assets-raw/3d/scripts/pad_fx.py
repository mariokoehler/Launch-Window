"""What a fuelled rocket on the pad does, shared by the pad clips (preparations, countdown):
cold vapour rolling off the frosted oxygen tank, and the tank's vent pluming.

`skin_vapour(...)` and `vent(...)` emit puffs frame by frame; how much (0..1) at each frame comes
from a function of time, so a clip ramps them, stops them, or makes them heavier.
"""
import math
import random

from mathutils import Vector

import juno1
import puffs

WIND = Vector((0.7, 0.25, 0.0))
VENT_AT = Vector((-0.88, -0.25, 8.0))        # in the rocket's space: near the oxygen tank's top
VENT_DIR = Vector((-1.0, -0.3, 0.0))
TURN = math.radians(-21)                     # the rocket's turn on the stand (style_tests)


def vapour_material():
    return puffs.material("puff-vapour", density=1.6, noise_scale=1.8)


def skin_vapour(rest, col, mat, n, level, toward, fps=30, seed=21, name="skin"):
    """Vapour rolling off the frosted skin and sinking, on the side facing `toward` (a world
    point: the camera), up to `level(t)` metres (the frost line; None for none)."""
    rnd = random.Random(seed)
    bottom, top = juno1.LOX_TANK
    look = toward - rest.translation
    facing = math.atan2(look.y, look.x) - TURN
    for f in range(n + 1):
        lvl = level(f / fps)
        if lvl is None or lvl - bottom < 0.4:
            continue
        a = facing + rnd.uniform(-1.9, 1.9)
        z = rnd.uniform(bottom, min(lvl, top))
        at = rest @ Vector((math.cos(a) * juno1.BODY_R * 1.02, math.sin(a) * juno1.BODY_R * 1.02, z))
        out = at - rest.translation
        out.z = 0
        out.normalize()
        puffs.emit(col, mat, f"{name}-{f:03d}", f, range(f, n + 1),
                   lambda age, at=at, out=out: at + out * (0.25 * age + 0.1) + Vector((0, 0, -0.7 * age)) + WIND * 0.2 * age,
                   lambda age: 0.18 + 0.55 * math.sqrt(min(age, 1.6) / 1.6),
                   lambda age: min(1.0, age / 0.15) * max(0.0, 0.4 * (1 - age / 1.6)))


def vent(rest, col, mat, n, strength, fps=30, name="vent"):
    """The vent's plume out of the tank's side, drooping as it cools the air; `strength(t)` (0..1,
    above 1 for heavier venting, 0 for none)."""
    at = rest @ VENT_AT
    d = (rest.to_3x3() @ VENT_DIR).normalized()
    for f in range(n + 1):
        s = strength(f / fps)
        if s <= 0:
            continue
        reach = 2.4 * (0.8 + 0.2 * s)
        grow = 1.0 * (0.85 + 0.15 * s)
        puffs.emit(col, mat, f"{name}-{f:03d}", f, range(f, n + 1),
                   lambda age, r=reach: at + d * (r * (1 - math.exp(-age / 0.35))) + Vector((0, 0, -0.45 * age * age)) + WIND * 0.5 * age,
                   lambda age, g=grow: 0.18 + g * math.sqrt(min(age, 2.5) / 2.5),
                   lambda age, s=min(s, 1.4): s * min(1.0, age / 0.08) * max(0.0, 0.8 * (1 - age / 2.2)))
