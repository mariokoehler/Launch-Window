"""What the Atlas-Agena does on LC-12, for its pad clips: the scene (pad, rocket with its payload, daylight,
fuelled), the flames (sustainer, boosters, verniers), the oxygen boil-off valve's vent near the tank's top,
vapour off the frosted oxygen tank, the pad cloud, and the break-up (wreck.py's).
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import atlas
import common
import exhaust
import craft_models
import lc12
import lc19
import puffs
import style_tests
import wreck

WIND = Vector((0.8, 0.35, 0.0))
PAD = lc19 if atlas.KIND == "gemini" and craft_models.LC19_ON else lc12
if atlas.KIND == "redstone":                    # the Mercury-Redstone: the user's LC-26 (lc26.py), 2026-12-06
    import lc26
    if lc26.MODEL:
        PAD = lc26     # (the Gemini-Titans: the user's LC-19, 2026-12-02)
if atlas.KIND == "titan":                       # the Titan III: the user's LC-41 (lc41.py), 2026-12-07
    import lc41
    if lc41.MODEL:
        PAD = lc41
GROUPS = (("boosters", ("atlas-boosters", "atlas-booster"), 6000),
          ("tail", ("atlas-core-body", "atlas-sustainer", "atlas-vernier", "atlas-core-seam"), 4000),
          ("adapter", ("atlas-adapter",), 300),
          ("agena", ("atlas-agena",), 1500), ("nose", ("atlas-shroud", "ranger", "mc-"), 600))


def scene(cam_at, cam_aim, lens, payload=None):
    """`payload(col, parent)`: builds the spacecraft on the Agena's mount (inside the shroud)."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    lift = PAD.build(common.collection(PAD.__name__))
    root = atlas.build(common.collection("atlas"))
    root.location.z = lift
    if payload:
        payload(common.collection("payload"), bpy.data.objects["atlas-payload"])
    style_tests.look_clean()
    old = bpy.data.objects.get("lox-vent")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    cam = style_tests.camera(location=tuple(cam_at), target=tuple(cam_aim), lens=lens)
    cam.data.clip_end = 6000
    bpy.context.view_layer.update()
    return root, lift, cam


def flames(col):
    """(engines, verniers): exit empties, each with its flame."""
    sus, boosters, verniers = atlas.engine_exits()
    main = []
    for obj in [sus] + boosters:
        e = common.empty(f"{obj.name}-exit", col, obj, (0, 0, 0))
        exhaust.flame(e, col, nozzle_r=0.57, length=13.0, name=f"flame-{obj.name}")
        main.append(e)
    small = []
    for obj in verniers:
        e = common.empty(f"{obj.name}-exit", col, obj, (0, 0, 0))
        exhaust.flame(e, col, nozzle_r=0.13, length=2.6, name=f"flame-{obj.name}")
        small.append(e)
    return main, small


def key(exits, f, length):
    for e in exits:
        e.scale = (1.0, 1.0, max(length, 0.001))
        e.keyframe_insert("scale", frame=f)
        for c in e.children:
            c.hide_render = length < 0.01
            c.keyframe_insert("hide_render", frame=f)


def vent_points(rest):
    a = math.radians(-70)
    out = Vector((math.cos(a), math.sin(a), 0.35)).normalized()
    r, z = atlas.VENT
    return [(rest @ Vector((r * math.cos(a), r * math.sin(a), z)), (rest.to_3x3() @ out).normalized())]


def vents(rest, col, mat, n, strength, fps=30, name="atlas-vent", seed=4):
    rnd = random.Random(seed)
    for i, (at, d) in enumerate(vent_points(rest)):
        for f in range(n + 1):
            s = strength(f / fps)
            if s <= 0:
                continue
            reach = 2.8 * (0.8 + 0.2 * s)
            j = Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.1, 0.1)))
            puffs.emit(col, mat, f"{name}{i}-{f:03d}", f, range(f, n + 1),
                       lambda age, at=at, d=d, r=reach, j=j: at + (d + j) * (r * (1 - math.exp(-age / 0.35)))
                       + Vector((0, 0, -0.6 * age * age)) + WIND * 0.5 * age,
                       lambda age: 0.2 + 1.1 * math.sqrt(min(age, 2.5) / 2.5),
                       lambda age, s=min(s, 1.4): s * min(1.0, age / 0.08) * max(0.0, 0.8 * (1 - age / 2.2)))


def _radius(z):
    if z <= atlas.TANK[1] or atlas.TAPER_TOP <= atlas.TANK[1]:       # (the Titan's core has no taper)
        return atlas.R
    return atlas.R + (0.8 - atlas.R) * min(1.0, (z - atlas.TANK[1]) / (atlas.TAPER_TOP - atlas.TANK[1]))


def skin_vapour(rest, col, mat, n, level, toward, fps=30, seed=21, name="atlas-skin"):
    rnd = random.Random(seed)
    look = toward - rest.translation
    facing = math.atan2(look.y, look.x)
    lo, hi = atlas.LOX
    for f in range(n + 1):
        lvl = level(f / fps)
        if lvl is None or lvl < 0.05:
            continue
        for k in range(2):                    # a bigger tank than the Delta's: twice the curls
            b = facing + rnd.uniform(-1.6, 1.6)
            z = rnd.uniform(lo, lo + (hi - lo) * lvl)
            r = _radius(z)
            at = rest @ Vector((r * math.cos(b), r * math.sin(b), z))
            out = Vector((math.cos(b), math.sin(b), 0.0))
            puffs.emit(col, mat, f"{name}-{f:03d}-{k}", f, range(f, n + 1),
                       lambda age, at=at, out=out: at + out * (0.25 * age + 0.1) + Vector((0, 0, -0.8 * age)) + WIND * 0.2 * age,
                       lambda age: 0.22 + 0.65 * math.sqrt(min(age, 1.6) / 1.6),
                       lambda age: min(1.0, age / 0.15) * max(0.0, 0.4 * (1 - age / 1.6)))


def pad_cloud(col, across):
    return exhaust.pad_cloud(col, exhaust.deflector_lobes(across, scale=1.3), density=2.5, glow_at=(0, 0, 1.5), glow=2.0)


def break_up(root, flight_matrix, fb, n, col, pcol, smoke, fire, blast_z=12.0, rise=0.35):
    return wreck.break_up(root, GROUPS, bpy.data.materials["atlas-steel"], PAD.COLLIDERS, flight_matrix, fb, n, col, pcol, smoke,
                          fire, blast_z=blast_z, rise=rise, shard_z=(3.0, 20.0), shard_r=atlas.R, fireball=1.3)


class Standing:
    def __init__(self, lift):
        self.lift = lift

    def __call__(self, f):
        return Matrix.Translation((0, 0, self.lift))
