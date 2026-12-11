"""What the Saturn I does on LC-37, for its clips: the scene (pad, rocket, daylight, fuelled), the
eight H-1s' flames, the vents (the S-IV's hydrogen vent at its top, the S-I's oxygen vents), vapour
off the frosted S-IV, the cloud off the deflector, and the break-up of a cluster rocket (the tail,
the oxygen tanks' bundle, the kerosene tanks', the S-IV, the nose: each a piece).
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import common
import exhaust
import lc37
import physics
import puffs
import saturn1
import style_tests

WIND = Vector((0.8, 0.35, 0.0))


def scene(cam_at, cam_aim, lens):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    lift = lc37.build(common.collection("lc37"))
    root = saturn1.build(common.collection("sat1"))
    root.location.z = lift
    style_tests.look_clean()
    old = bpy.data.objects.get("lox-vent")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    cam = style_tests.camera(location=tuple(cam_at), target=tuple(cam_aim), lens=lens)
    cam.data.clip_end = 6000
    bpy.context.view_layer.update()
    return root, lift, cam


def _s4_r():
    """The upper stage's radius: saturn1's, or the S-IV's 2.745 m for a stand-in without one (apollo_pad's Saturn V)."""
    return getattr(saturn1, "S4_R", 2.745)


def _chamber_r():
    return getattr(saturn1, "CHAMBER_R", 0.5)


def flames(col, length=14.0):
    out = []
    for obj in saturn1.first_stage_exits():
        e = common.empty(f"{obj.name}-exit", col, obj, (0, 0, 0))
        exhaust.flame(e, col, nozzle_r=_chamber_r(), length=length, name=f"flame-{obj.name}")
        out.append(e)
    return out


def key_flames(exits, f, length, extra=None):
    for k, e in enumerate(exits):
        l = length * (extra(k) if extra else 1.0)
        e.scale = (1.0, 1.0, max(l, 0.001))
        e.keyframe_insert("scale", frame=f)
        for c in e.children:
            c.hide_render = l < 0.01
            c.keyframe_insert("hide_render", frame=f)


def vent_points(rest):
    """The S-IV's hydrogen vent near its top (the big plume), two oxygen vents on the S-I."""
    pts = []
    for a in (math.radians(-60), math.radians(120)):
        out = Vector((math.cos(a), math.sin(a), 0.0))
        r = _s4_r() + 0.05
        pts.append((rest @ Vector((r * math.cos(a), r * math.sin(a), saturn1.S4[1] - 1.2)), (rest.to_3x3() @ out).normalized(), 1.3))
    for a in (math.radians(-100), math.radians(10)):
        out = Vector((math.cos(a), math.sin(a), 0.0))
        pts.append((rest @ Vector((3.3 * math.cos(a), 3.3 * math.sin(a), saturn1.TANKS[1] + 0.8)), (rest.to_3x3() @ out).normalized(), 0.9))
    return pts


def vents(rest, col, mat, n, strength, fps=30, name="sat1-vent", seed=4):
    rnd = random.Random(seed)
    for i, (at, d, size) in enumerate(vent_points(rest)):
        for f in range(n + 1):
            s = strength(f / fps)
            if s <= 0 or (f + i) % 2:
                continue
            reach = 3.5 * size * (0.8 + 0.2 * s)
            j = Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.1, 0.1)))
            puffs.emit(col, mat, f"{name}{i}-{f:03d}", f, range(f, n + 1),
                       lambda age, at=at, d=d, r=reach, j=j: at + (d + j) * (r * (1 - math.exp(-age / 0.35)))
                       + Vector((0, 0, -0.5 * age * age)) + WIND * 0.6 * age,
                       lambda age, g=size: 0.3 + 1.5 * g * math.sqrt(min(age, 2.5) / 2.5),
                       lambda age, s=min(s, 1.4): s * min(1.0, age / 0.08) * max(0.0, 0.75 * (1 - age / 2.4)))


def skin_vapour(rest, col, mat, n, level, toward, fps=30, seed=21, name="sat1-skin"):
    """Vapour off the S-IV's frosted skin, on the camera's side, up to `level(t)` (0..1)."""
    rnd = random.Random(seed)
    look = toward - rest.translation
    facing = math.atan2(look.y, look.x)
    lo, hi = saturn1.S4[0] + 1.5, saturn1.S4[1] - 1.0
    for f in range(n + 1):
        lvl = level(f / fps)
        if lvl is None or lvl < 0.05:
            continue
        for _ in range(2):
            b = facing + rnd.uniform(-1.4, 1.4)
            z = rnd.uniform(lo, lo + (hi - lo) * lvl)
            at = rest @ Vector(((_s4_r() + 0.03) * math.cos(b), (_s4_r() + 0.03) * math.sin(b), z))
            out = Vector((math.cos(b), math.sin(b), 0.0))
            puffs.emit(col, mat, f"{name}-{f:03d}-{_}", f, range(f, n + 1),
                       lambda age, at=at, out=out: at + out * (0.3 * age + 0.1) + Vector((0, 0, -0.9 * age)) + WIND * 0.25 * age,
                       lambda age: 0.3 + 1.0 * math.sqrt(min(age, 1.8) / 1.8),
                       lambda age: min(1.0, age / 0.15) * max(0.0, 0.38 * (1 - age / 1.8)))


def pad_cloud(col, top):
    """The cloud off the deflector, both ways along Y, under and round the pedestal."""
    lobes = [((0.0, 0.0, 3.0), (6.0, 6.0, 4.5))]
    for side in (1, -1):
        for dist, (rx, ry, rz), zc in ((12.0, (8, 9, 6), 4.0), (26.0, (11, 13, 8), 6.0), (44.0, (14, 16, 11), 8.5),
                                       (66.0, (17, 19, 14), 11.0)):
            lobes.append(((0.0, side * dist, zc), (rx, ry, rz)))
    return exhaust.pad_cloud(col, lobes, density=2.4, size=(80, 180, 60), center=(0, 0, 18), glow_at=(0, 0, top - 2.0),
                             glow_radius=10.0, glow=2.0)


# --- the break-up ----------------------------------------------------------------------------

GROUPS = (("tail", ("s1-tail", "s1-chamber", "s1-shroud", "s1-fin"), 6000),
          ("lox", ("s1-centre", "s1-tank0", "s1-tank2", "s1-tank4", "s1-tank6", "s1-band"), 9000),
          ("fuel", ("s1-tank1", "s1-tank3", "s1-tank5", "s1-tank7"), 7000),
          ("inter", ("s1-interstage", "s1-spider"), 1500),
          ("s4", ("s4", "iu"), 5000),
          ("nose", ("adapter", "sm", "cm", "les", "pegasus",
                    "fairing", "ce-", "lpm-", "gm-", "tt-", "eor", "ll-"), 3000))   # (the lunar Gemini stacks on the three-stage Saturn IB:
# the adapter, the stack and the shroud go together, as Pegasus's nose does)


SHY = {}       # a group's piece: the colliders it passes through (its hull starts inside them: apollo_pad.py's Nova)


def break_up(root, flight_matrix, fb, n, col, pcol, smoke, fire, blast_z=18.0, rise=0.35, fps=30, seed=5):
    rnd = random.Random(seed)
    bpy.context.view_layer.update()
    rest = root.matrix_world.copy()
    meshes = [o for o in root.children_recursive if o.type == "MESH" and not o.hide_render]   # (hidden parts stay hidden)
    _kept = [o.name for o in root.children_recursive if o.type == "MESH" and o.hide_render]
    if _kept:
        print("break-up keeps hidden:", ", ".join(_kept[:8]))
    pieces = []
    taken = set()
    for name, keys, mass in GROUPS:
        objs = [o for o in meshes if o not in taken and any(f"-{k}" in o.name or o.name.startswith(k) for k in keys)]
        if not objs:
            continue
        taken.update(objs)
        obj, mid = physics.joined(f"frag-{name}", objs, rest, col)
        pieces.append((obj, mass, Matrix.Translation(mid)))
    skin = bpy.data.materials["sat1-white"]
    for j in range(12):
        sh = physics.plate(f"sat1-shard{j}", (rnd.uniform(0.8, 1.8), rnd.uniform(0.6, 1.3)), skin, col)
        z = rnd.uniform(4.0, 36.0)
        a = rnd.uniform(0, 2 * math.pi)
        pieces.append((sh, 25, Matrix.Translation((3.0 * math.cos(a), 3.0 * math.sin(a), z)) @ Matrix.Rotation(a + math.pi / 2, 4, "Z")))
    blast = flight_matrix(fb - 1) @ Vector((0, 0, blast_z))
    for obj, mass, off in pieces:
        small = mass < 100
        obj.rotation_mode = "QUATERNION"
        for f in range(0, fb):
            m = flight_matrix(min(f, fb - 1)) @ off
            if f == fb - 1:
                out = m.translation - blast
                out = out.normalized() if out.length > 0.1 else Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.3)).normalized()
                out.z = max(-0.4, min(out.z, rise))
                out.normalize()
                kick = out * (rnd.uniform(5, 9) if small else rnd.uniform(1.5, 3.5)) + Vector(
                    (rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5), rnd.uniform(0, 1.5)))
                spin = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * (2.5 if small else 0.5)
                m = Matrix.Translation(kick / fps) @ m
                m = Matrix.Translation(m.translation) @ (Matrix.Rotation(spin.length / fps, 3, spin.normalized()) @ m.to_3x3()).to_4x4()
            obj.matrix_world = m
            obj.keyframe_insert("location", frame=f)
            obj.keyframe_insert("rotation_quaternion", frame=f)
        for f, hide in ((0, True), (fb - 1, True), (fb, False)):
            obj.hide_render = hide
            obj.keyframe_insert("hide_render", frame=f)
    for o in meshes:
        for f, hide in ((fb - 1, False), (fb, True)):
            o.hide_render = hide
            o.keyframe_insert("hide_render", frame=f)
    colliders = [bpy.data.objects[c] for c in lc37.COLLIDERS if bpy.data.objects.get(c)]
    shy = {f"frag-{g}": [bpy.data.objects[c] for c in cs if bpy.data.objects.get(c)] for g, cs in SHY.items()}
    track = physics.simulate([(o, m) for o, m, _ in pieces], fb, n, colliders, self_collide=False, shy=shy)   # (the lox and fuel
    # groups' hulls each enclose the other's tanks, and the shards start inside them: colliding, they flew apart at 300 m/s)
    wreck = {}
    for k, (obj, mass, _) in enumerate(pieces):
        path = [(f, track[obj.name][f].translation.copy()) for f in range(fb, n + 1)]
        for f, at in path:
            if mass >= 1000:
                wreck.setdefault(f, []).append(at)
        landed = None
        for (f0, a0), (f1, a1) in zip(path, path[1:]):
            if (a1 - a0).length * fps < 5.0 and f1 > fb + 5:
                landed = (f1, a1)
                break
        if mass >= 100 or k % 3 == 0:
            for f, at in path:
                if landed and f >= landed[0]:
                    break
                puffs.emit(pcol, smoke, f"wake{k}-{f:03d}", f, range(f, n + 1),
                           lambda age, at=at: at + Vector((0.4, 0.15, 0.7)) * age,
                           lambda age, s=1.8 if mass >= 100 else 0.5: s * (0.75 + 1.1 * math.sqrt(min(age, 3) / 3)),
                           lambda age: min(1.0, age / 0.06) * max(0.0, 0.7 - 0.22 * age),
                           lambda age: min(0.75, 0.35 + 0.5 * age), lambda age: max(0.0, 0.7 - age * 2.5))
        if landed and mass >= 100:
            lf, lat = landed
            for j in range(0, n + 1 - lf, 3):
                f = lf + j
                puffs.emit(pcol, fire, f"fire{k}-{f:03d}", f, range(f, n + 1),
                           lambda age, at=lat: at + Vector((0.6 * age, 0.2 * age, 2.2 * age)),
                           lambda age: 1.5 + 2.4 * math.sqrt(min(age, 2) / 2),
                           lambda age: min(1.0, age / 0.08) * max(0.0, 0.9 - 0.35 * age),
                           lambda age: min(1.0, 0.3 + age * 0.8), lambda age: max(0.0, 0.9 - age * 1.6))
    for j in range(26):
        off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.5, 1))).normalized()
        reach = rnd.uniform(5.0, 13.0)
        delay = int(rnd.uniform(0, 3))
        puffs.emit(pcol, fire, f"blast-{j:02d}", fb + delay, range(fb + delay, n + 1),
                   lambda age, off=off, reach=reach: blast + off * reach * (1 - math.exp(-age / 0.2)) + Vector((0, 0, 1.8 * age)),
                   lambda age, reach=reach: 3.2 + reach * 0.55 * (1 - math.exp(-age / 0.15)) + 0.8 * age,
                   lambda age: min(1.0, 0.7 + age / 0.04) * max(0.0, 1.0 - 0.2 * age),
                   lambda age: min(0.8, age / 1.1), lambda age: max(0.0, 1.0 - age / 0.9))
    return wreck


class Standing:
    def __init__(self, lift):
        self.lift = lift

    def __call__(self, f):
        return Matrix.Translation((0, 0, self.lift))
