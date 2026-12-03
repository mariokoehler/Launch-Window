"""What the Delta does on LC-17, for its clips: the scene (pad, rocket with its payload, daylight,
fuelled), the flames (the Thor's main engine and verniers, the Castors' solid plumes), the oxygen
vent, vapour off the Thor's frosted oxygen tank, the pad cloud, and the break-up.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import common
import delta
import exhaust
import lc17
import physics
import puffs
import style_tests

WIND = Vector((0.8, 0.35, 0.0))


def scene(cam_at, cam_aim, lens, payload=None):
    """`payload(col, parent)`: builds the spacecraft on the second stage's mount (inside the fairing)."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    lift = lc17.build(common.collection("lc17"))
    root = delta.build(common.collection("delta"))
    root.location.z = lift
    if payload:
        payload(common.collection("payload"), bpy.data.objects["delta-payload"])
    style_tests.look_clean()
    old = bpy.data.objects.get("lox-vent")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    cam = style_tests.camera(location=tuple(cam_at), target=tuple(cam_aim), lens=lens)
    cam.data.clip_end = 6000
    bpy.context.view_layer.update()
    return root, lift, cam


def flames(col, castors=True):
    """(main and verniers, castors): exit empties, each with its flame."""
    main = []
    for obj in [bpy.data.objects["delta-chamber-main"]] + [bpy.data.objects[f"delta-vernier{k}"] for k in range(2)]:
        e = common.empty(f"{obj.name}-exit", col, obj, (0, 0, 0))
        exhaust.flame(e, col, nozzle_r=0.62 if "main" in obj.name else 0.12, length=12.0 if "main" in obj.name else 2.5,
                      name=f"flame-{obj.name}")
        main.append(e)
    solids = []
    if castors and bpy.data.objects.get("delta-castor0-chamber"):       # (the Thor-Able has none)
        for k in range(3):
            obj = bpy.data.objects[f"delta-castor{k}-chamber"]
            e = common.empty(f"{obj.name}-exit", col, obj, (0, 0, 0))
            exhaust.flame(e, col, nozzle_r=delta.CASTOR_EXIT_R, length=9.0, name=f"flame-{obj.name}")
            solids.append(e)
    return main, solids


def key(exits, f, length):
    for e in exits:
        e.scale = (1.0, 1.0, max(length, 0.001))
        e.keyframe_insert("scale", frame=f)
        for c in e.children:
            c.hide_render = length < 0.01
            c.keyframe_insert("hide_render", frame=f)


def vent_points(rest):
    a = math.radians(-70)
    out = Vector((math.cos(a), math.sin(a), 0.0))
    z = delta.LOX[1] - 0.2
    r = delta.skin_r(z) + 0.03
    return [(rest @ Vector((r * math.cos(a), r * math.sin(a), z)), (rest.to_3x3() @ out).normalized())]


def vents(rest, col, mat, n, strength, fps=30, name="delta-vent", seed=4):
    rnd = random.Random(seed)
    for i, (at, d) in enumerate(vent_points(rest)):
        for f in range(n + 1):
            s = strength(f / fps)
            if s <= 0:
                continue
            reach = 2.6 * (0.8 + 0.2 * s)
            j = Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.1, 0.1)))
            puffs.emit(col, mat, f"{name}{i}-{f:03d}", f, range(f, n + 1),
                       lambda age, at=at, d=d, r=reach, j=j: at + (d + j) * (r * (1 - math.exp(-age / 0.35)))
                       + Vector((0, 0, -0.45 * age * age)) + WIND * 0.5 * age,
                       lambda age: 0.2 + 1.0 * math.sqrt(min(age, 2.5) / 2.5),
                       lambda age, s=min(s, 1.4): s * min(1.0, age / 0.08) * max(0.0, 0.8 * (1 - age / 2.2)))


def skin_vapour(rest, col, mat, n, level, toward, fps=30, seed=21, name="delta-skin"):
    rnd = random.Random(seed)
    look = toward - rest.translation
    facing = math.atan2(look.y, look.x)
    lo, hi = delta.LOX
    for f in range(n + 1):
        lvl = level(f / fps)
        if lvl is None or lvl < 0.05:
            continue
        b = facing + rnd.uniform(-1.6, 1.6)
        z = rnd.uniform(lo, lo + (hi - lo) * lvl)
        r = delta.skin_r(z) + 0.02
        at = rest @ Vector((r * math.cos(b), r * math.sin(b), z))
        out = Vector((math.cos(b), math.sin(b), 0.0))
        puffs.emit(col, mat, f"{name}-{f:03d}", f, range(f, n + 1),
                   lambda age, at=at, out=out: at + out * (0.25 * age + 0.1) + Vector((0, 0, -0.7 * age)) + WIND * 0.2 * age,
                   lambda age: 0.18 + 0.55 * math.sqrt(min(age, 1.6) / 1.6),
                   lambda age: min(1.0, age / 0.15) * max(0.0, 0.4 * (1 - age / 1.6)))


def pad_cloud(col, across):
    return exhaust.pad_cloud(col, exhaust.deflector_lobes(across, scale=1.1), density=2.5, glow_at=(0, 0, 1.5), glow=2.0)


GROUPS = (("tail", ("delta-thor-body", "delta-chamber", "delta-vernier", "delta-thor-ring"), 6000),
          ("taper", ("delta-thor-black", "delta-thor-taper", "delta-band"), 2500 if delta.MODEL or delta.ABLE_MODEL else 300),
          # (the models': the Thor's top half; the Thor-Able's blast band with it)
          ("castor0", ("delta-castor0",), 1500), ("castor1", ("delta-castor1",), 1500), ("castor2", ("delta-castor2",), 1500),
          ("stage2", ("delta-stage2",), 2000), ("nose", ("delta-fairing", "delta-stage3", "biosat", "ofo", "p2"), 800))


def break_up(root, flight_matrix, fb, n, col, pcol, smoke, fire, blast_z=10.0, rise=0.35, fps=30, seed=5):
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
        objs = [o for o in meshes if o not in taken and any(o.name.startswith(k) for k in keys)]
        if not objs:
            continue
        taken.update(objs)
        obj, mid = physics.joined(f"frag-{name}", objs, rest, col)
        pieces.append((obj, mass, Matrix.Translation(mid)))
    skin = bpy.data.materials["delta-white"]
    for j in range(8):
        sh = physics.plate(f"delta-shard{j}", (rnd.uniform(0.6, 1.4), rnd.uniform(0.5, 1.1)), skin, col)
        z = rnd.uniform(3.0, 18.0)
        a = rnd.uniform(0, 2 * math.pi)
        pieces.append((sh, 25, Matrix.Translation((1.2 * math.cos(a), 1.2 * math.sin(a), z)) @ Matrix.Rotation(a + math.pi / 2, 4, "Z")))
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
    colliders = [bpy.data.objects[c] for c in lc17.COLLIDERS if bpy.data.objects.get(c)]
    track = physics.simulate([(o, m) for o, m, _ in pieces], fb, n, colliders)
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
                           lambda age, at=at: at + Vector((0.3, 0.1, 0.6)) * age,
                           lambda age, s=1.0 if mass >= 100 else 0.5: s * (0.75 + 1.1 * math.sqrt(min(age, 3) / 3)),
                           lambda age: min(1.0, age / 0.06) * max(0.0, 0.7 - 0.22 * age),
                           lambda age: min(0.75, 0.35 + 0.5 * age), lambda age: max(0.0, 0.7 - age * 2.5))
        if landed and mass >= 100:
            lf, lat = landed
            for j in range(0, n + 1 - lf, 3):
                f = lf + j
                puffs.emit(pcol, fire, f"fire{k}-{f:03d}", f, range(f, n + 1),
                           lambda age, at=lat: at + Vector((0.5 * age, 0.15 * age, 1.6 * age)),
                           lambda age: 0.8 + 1.4 * math.sqrt(min(age, 2) / 2),
                           lambda age: min(1.0, age / 0.08) * max(0.0, 0.9 - 0.35 * age),
                           lambda age: min(1.0, 0.3 + age * 0.8), lambda age: max(0.0, 0.9 - age * 1.6))
    for j in range(16):
        off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1))).normalized()
        reach = rnd.uniform(3.0, 7.5)
        delay = int(rnd.uniform(0, 3))
        puffs.emit(pcol, fire, f"blast-{j:02d}", fb + delay, range(fb + delay, n + 1),
                   lambda age, off=off, reach=reach: blast + off * reach * (1 - math.exp(-age / 0.18)) + Vector((0, 0, 1.2 * age)),
                   lambda age, reach=reach: 1.9 + reach * 0.45 * (1 - math.exp(-age / 0.15)) + 0.5 * age,
                   lambda age: min(1.0, 0.7 + age / 0.04) * max(0.0, 1.0 - 0.22 * age),
                   lambda age: min(0.8, age / 1.1), lambda age: max(0.0, 1.0 - age / 0.9))
    return wreck


class Standing:
    def __init__(self, lift):
        self.lift = lift

    def __call__(self, f):
        return Matrix.Translation((0, 0, self.lift))
