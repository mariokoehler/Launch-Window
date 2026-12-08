"""What the R-7 does on Site 1, for every R-7 clip on the ground: its twenty main chambers'
flames, the oxygen vents at the strap-ons' tops and the core's, vapour off the frosted tanks, the
exhaust cloud out of the flame pit, and its break-up (the core in two, the strap-ons whole, the
fairing and the satellite, shards).
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import common
import exhaust
import physics
import puffs
import r7
import site1

WIND = Vector((0.8, 0.35, 0.0))


def flames(col, length=11.0):
    """A flame on each main chamber, each hanging from its own empty at the chamber's exit (scale
    the empty's Z for the flame's length). Returns {block: [empties]}, block 'core' or 0..3."""
    out = {}
    for obj in r7.chamber_exits():
        if "-vernier" in obj.name:
            continue
        block = "core" if "-core-" in obj.name else int(obj.name.split("strapon")[1][0])
        e = common.empty(f"{obj.name}-exit", col, obj, (0, 0, 0))
        exhaust.flame(e, col, nozzle_r=r7.CHAMBER_R, length=length, name=f"flame-{obj.name}")
        out.setdefault(block, []).append(e)
    return out


def flame_objects(exits):
    return [c for e in exits for c in e.children]


def vent_points(rest):
    """The oxygen vents (world points and outward directions): each strap-on's, near its nose on
    its outer side, and the core's, under its upper ring."""
    pts = []
    vr, vz = r7.STRAP_VENT
    for k in range(4):
        a = k * math.pi / 2 + r7.PACKET_YAW
        out = Vector((math.cos(a), math.sin(a), 0.0))
        at = rest @ Vector((vr * math.cos(a), vr * math.sin(a), vz))
        pts.append((at, (rest.to_3x3() @ out).normalized()))
    for a in (math.radians(45) + r7.PACKET_YAW, math.radians(225) + r7.PACKET_YAW):
        out = Vector((math.cos(a), math.sin(a), 0.0))
        at = rest @ Vector((r7.CORE_VENT_R * math.cos(a), r7.CORE_VENT_R * math.sin(a), 24.6))
        pts.append((at, (rest.to_3x3() @ out).normalized()))
    return pts


def vents(rest, col, mat, n, strength, fps=30, name="r7-vent", seed=3):
    """Every vent's plume, drooping as it cools; `strength(t)` 0..1 (above 1 heavier)."""
    rnd = random.Random(seed)
    for i, (at, d) in enumerate(vent_points(rest)):
        for f in range(n + 1):
            s = strength(f / fps)
            if s <= 0 or (f + i) % 2:
                continue
            reach = 3.0 * (0.8 + 0.2 * s)
            grow = 1.3 * (0.85 + 0.15 * s)
            j = Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.1, 0.1)))
            puffs.emit(col, mat, f"{name}{i}-{f:03d}", f, range(f, n + 1),
                       lambda age, at=at, d=d, r=reach, j=j: at + (d + j) * (r * (1 - math.exp(-age / 0.35)))
                       + Vector((0, 0, -0.5 * age * age)) + WIND * 0.6 * age,
                       lambda age, g=grow: 0.25 + g * math.sqrt(min(age, 2.5) / 2.5),
                       lambda age, s=min(s, 1.4): s * min(1.0, age / 0.08) * max(0.0, 0.75 * (1 - age / 2.4)))


def skin_vapour(rest, col, mat, n, level, toward, fps=30, seed=21, name="r7-skin"):
    """Vapour off the frosted strap-ons, sinking, on the side facing `toward` (the camera), up
    to `level(t)` (0..1 of each oxygen tank, None for none)."""
    rnd = random.Random(seed)
    look = toward - rest.translation
    facing = math.atan2(look.y, look.x)
    lo, hi = r7.STRAP_LOX
    for f in range(n + 1):
        lvl = level(f / fps)
        if lvl is None or lvl < 0.05:
            continue
        for _ in range(2):
            k = rnd.choice(range(4))
            a = k * math.pi / 2 + r7.PACKET_YAW
            if math.cos(a - facing) < -0.2:
                continue
            z = rnd.uniform(lo, lo + (hi - lo) * lvl)
            u = max(0.0, (z - r7.STRAP_TAPER) / (r7.STRAP_TOP - r7.STRAP_TAPER))
            rad = r7.STRAP_R + (0.34 - r7.STRAP_R) * u ** 0.92
            cx = r7.STRAP_AT - (r7.STRAP_AT - r7.NOSE_AT) * u
            b = a + rnd.uniform(-1.3, 1.3)
            local = Vector((cx * math.cos(a) + rad * math.cos(b), cx * math.sin(a) + rad * math.sin(b), z))
            at = rest @ local
            out = Vector((math.cos(b), math.sin(b), 0.0))
            puffs.emit(col, mat, f"{name}-{f:03d}-{k}", f, range(f, n + 1),
                       lambda age, at=at, out=out: at + out * (0.3 * age + 0.1) + Vector((0, 0, -0.8 * age)) + WIND * 0.25 * age,
                       lambda age: 0.25 + 0.8 * math.sqrt(min(age, 1.8) / 1.8),
                       lambda age: min(1.0, age / 0.15) * max(0.0, 0.38 * (1 - age / 1.8)))


def pit_lobes(scale=1.0):
    """The exhaust's way: down through the opening, along the pit and up out of it, rising as
    it goes (lobes of (centre, radii), world metres)."""
    lobes = [((0.0, 0.0, -6.0), (7.0, 7.0, 6.0)), ((2.0, 0.0, 2.0), (6.5, 6.5, 3.0))]
    for x, (rx, ry, rz), z in ((16.0, (12, 17, 9), -6.0), (38.0, (16, 21, 12), 0.0), (64.0, (20, 24, 15), 6.0),
                               (94.0, (24, 27, 18), 11.0), (126.0, (27, 30, 21), 15.0), (158.0, (28, 31, 22), 18.0)):
        lobes.append(((x * scale, 0.0, z * scale), (rx * scale, ry * scale, rz * scale)))
    return lobes


def pit_cloud(col, density=2.2):
    cloud = exhaust.pad_cloud(col, pit_lobes(), density=density, size=(380, 90, 80), center=(80, 0, 10),
                              glow_at=(0, 0, -5.0), glow_radius=12.0, glow=2.2)
    return cloud


# --- the break-up ----------------------------------------------------------------------------

def break_up(root, flight_matrix, fb, n, col, pcol, smoke, fire, rnd_seed=5, blast_z=13.0, fps=30, rise=0.35):
    """The R-7 in pieces at frame `fb`: the strap-ons whole, the core's lower and upper halves (the
    fairing and the sphere on the upper), and shards; each rides with the rocket (`flight_matrix(f)`
    the root's world matrix) until `fb`, is kicked out from the blast, and Bullet takes it to the
    ground. Smoke trails from the big pieces, fires where they land, a fireball where it broke.
    Returns the heavy pieces' positions per frame (for a camera to follow)."""
    rnd = random.Random(rnd_seed)
    bpy.context.view_layer.update()
    rest = root.matrix_world.copy()
    pieces = []
    core = bpy.data.objects["r7-core"]
    body = bpy.data.objects.get("r7-core-model") or core        # (the user's model's core, when it stands in for ours)
    core_parts = [core] + [o for o in core.children_recursive if o.type == "MESH" and not o.hide_render]
    upper = [o for o in core_parts if _mid_z(o, rest) > 18.2 or o.name.startswith("r7-sputnik")
             or o.name.startswith("r7-fairing")]
    lower = [o for o in core_parts if o not in upper]
    # the core's own mesh spans both: split by cutting a copy at 18.2
    lo_obj = _cut(body, rest, None, 18.2, col, "r7-core-lo")
    hi_obj = _cut(body, rest, 18.2, None, col, "r7-core-hi")
    lower = [o for o in lower if o not in (core, body)] + [lo_obj]
    upper = [o for o in upper if o not in (core, body)] + [hi_obj]
    obj, mid = physics.joined("frag-core-lo", lower, rest, col)
    pieces.append((obj, 9000, Matrix.Translation(mid)))
    obj, mid = physics.joined("frag-core-hi", upper, rest, col)
    pieces.append((obj, 6000, Matrix.Translation(mid)))
    for k in range(4):
        holder = bpy.data.objects[f"r7-strapon{k}"]
        parts = [o for o in holder.children_recursive if o.type == "MESH" and not o.hide_render]
        obj, mid = physics.joined(f"frag-strapon{k}", parts, rest, col)
        pieces.append((obj, 7000, Matrix.Translation(mid)))
    skin = bpy.data.materials["r7-paint"]
    for j in range(10):
        sh = physics.plate(f"r7-shard{j}", (rnd.uniform(0.7, 1.6), rnd.uniform(0.5, 1.2)), skin, col)
        z = rnd.uniform(6.0, 22.0)
        a = rnd.uniform(0, 2 * math.pi)
        pieces.append((sh, 25, Matrix.Translation((1.2 * math.cos(a), 1.2 * math.sin(a), z))
                       @ Matrix.Rotation(a + math.pi / 2, 4, "Z")))
    for o in (lo_obj, hi_obj):
        bpy.data.objects.remove(o, do_unlink=True)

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
                kick = out * (rnd.uniform(10, 17) if small else rnd.uniform(3.5, 6.5)) + Vector(
                    (rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5), rnd.uniform(0, 1.5)))
                spin = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * (6.0 if small else 1.2)
                m = Matrix.Translation(kick / fps) @ m
                m = Matrix.Translation(m.translation) @ (Matrix.Rotation(spin.length / fps, 3, spin.normalized())
                                                         @ m.to_3x3()).to_4x4()
            obj.matrix_world = m
            obj.keyframe_insert("location", frame=f)
            obj.keyframe_insert("rotation_quaternion", frame=f)
        for f, hide in ((0, True), (fb - 1, True), (fb, False)):
            obj.hide_render = hide
            obj.keyframe_insert("hide_render", frame=f)
    rocket = [o for o in root.children_recursive if o.type == "MESH" and o.name.startswith("r7-") and not o.hide_render]
    _kept = [o.name for o in root.children_recursive if o.type == "MESH" and o.hide_render]
    if _kept:
        print("break-up keeps hidden:", ", ".join(_kept[:8]))
    for o in rocket:
        for f, hide in ((fb - 1, False), (fb, True)):
            o.hide_render = hide
            o.keyframe_insert("hide_render", frame=f)

    import baikonur
    colliders = [bpy.data.objects[c] for c in site1.COLLIDERS + baikonur.COLLIDERS if bpy.data.objects.get(c)]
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
        smoky = mass >= 100 or k % 3 == 0
        for f, at in path:
            if landed and f >= landed[0]:
                break
            if not smoky or f % 1:
                continue
            puffs.emit(pcol, smoke, f"wake{k}-{f:03d}", f, range(f, n + 1),
                       lambda age, at=at: at + Vector((0.4, 0.15, 0.7)) * age,
                       lambda age, s=1.5 if mass >= 100 else 0.5: s * (0.75 + 1.1 * math.sqrt(min(age, 3) / 3)),
                       lambda age: min(1.0, age / 0.06) * max(0.0, 0.7 - 0.22 * age),
                       lambda age: min(0.75, 0.35 + 0.5 * age), lambda age: max(0.0, 0.7 - age * 2.5))
        if landed and mass >= 100:
            lf, lat = landed
            for j in range(0, n + 1 - lf, 3):
                f = lf + j
                puffs.emit(pcol, fire, f"fire{k}-{f:03d}", f, range(f, n + 1),
                           lambda age, at=lat: at + Vector((0.6 * age, 0.2 * age, 2.0 * age)),
                           lambda age: 1.2 + 2.0 * math.sqrt(min(age, 2) / 2),
                           lambda age: min(1.0, age / 0.08) * max(0.0, 0.9 - 0.35 * age),
                           lambda age: min(1.0, 0.3 + age * 0.8),
                           lambda age: max(0.0, 0.9 - age * 1.6))

    # the fireball: a kerosene-and-oxygen rocket this size makes a big one
    for j in range(22):
        off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.5, 1))).normalized()
        reach = rnd.uniform(4.0, 10.0)
        delay = int(rnd.uniform(0, 3))
        puffs.emit(pcol, fire, f"blast-{j:02d}", fb + delay, range(fb + delay, n + 1),
                   lambda age, off=off, reach=reach: blast + off * reach * (1 - math.exp(-age / 0.2))
                   + Vector((0, 0, 1.6 * age)),
                   lambda age, reach=reach: 2.6 + reach * 0.5 * (1 - math.exp(-age / 0.15)) + 0.7 * age,
                   lambda age: min(1.0, 0.7 + age / 0.04) * max(0.0, 1.0 - 0.2 * age),
                   lambda age: min(0.8, age / 1.1),
                   lambda age: max(0.0, 1.0 - age / 0.9))
    return wreck


def _mid_z(o, rest):
    inv = rest.inverted()
    pts = [inv @ o.matrix_world @ Vector(c) for c in o.bound_box]
    return sum(p.z for p in pts) / 8


def _cut(obj, rest, lo, hi, col, name):
    """A copy of `obj`'s mesh kept between heights lo and hi (rocket space), the cut filled."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    m = rest.inverted() @ obj.matrix_world
    bm.transform(m)
    for zc, keep_above in ((lo, True), (hi, False)):
        if zc is None:
            continue
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, zc), plane_no=(0, 0, 1),
                                     clear_inner=keep_above, clear_outer=not keep_above)
        cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if cut:
            bmesh.ops.holes_fill(bm, edges=cut, sides=0)
    bm.transform(m.inverted())
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for mat in obj.data.materials:
        me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.matrix_world = obj.matrix_world
    return o


# --- the scene ---------------------------------------------------------------------------------

def scene(cam_at=(-34.0, -76.0, 3.0), cam_aim=(6.0, 0.0, 12.0), lens=40):
    """Site 1 and the R-7 in daylight, fuelled (frosted), the masts up: returns (root, lift, cam)."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    lift = site1.build(common.collection("site1"))
    root = r7.build(common.collection("r7"))
    root.location.z = lift
    import style_tests
    style_tests.look_clean()
    old = bpy.data.objects.get("lox-vent")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    cam = style_tests.camera(location=tuple(cam_at), target=tuple(cam_aim), lens=lens)
    cam.data.clip_end = site1.CLIP_END
    bpy.context.view_layer.update()
    return root, lift, cam


def frost_levels():
    """The two frost sockets (core, strap-ons) and their bands, to key the tanks filling."""
    out = []
    for name, band in (("r7-core-paint", r7.CORE_LOX), ("r7-strap-paint", r7.STRAP_LOX)):
        out.append((bpy.data.materials[name].node_tree.nodes["frost_level"].outputs[0], band))
    return out + list(r7.MODEL_FROST)


class Standing:
    """The rocket on its pad, as `break_up` reads a flight."""

    def __init__(self, lift):
        self.lift = lift

    def __call__(self, f):
        return Matrix.Translation((0, 0, self.lift))


def pad_fire(at, pcol, fire, n, f0, fb, rnd, fps=30, spread=3.2):
    """A spill burning on the platform from frame f0, spreading, licking up; its flickering light.
    Until fb (the burst), then embers."""
    light = bpy.data.lights.new("pad-fire-light", "POINT")
    light.color = (1.0, 0.45, 0.12)
    light.shadow_soft_size = 1.5
    light.volume_factor = 0.2
    lo = bpy.data.objects.new("pad-fire-light", light)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = at + Vector((0, 0, 1.5))
    for f in range(n + 1):
        t = (f - f0) / fps
        grow = 0.0 if f < f0 else min(1.0, t / 1.0)
        light.energy = 0 if f < f0 else (60000 * grow if f < fb else 15000) * (0.8 + 0.4 * rnd.random())
        light.keyframe_insert("energy", frame=f)
        if f < f0 or f >= fb + 8:
            continue
        for k in range(1 + int(3 * grow)):
            r = rnd.uniform(0, 0.6 + spread * grow)
            a = rnd.uniform(0, 2 * math.pi)
            base = at + Vector((math.cos(a) * r, math.sin(a) * r, 0.3))
            rise = rnd.uniform(2.5, 4.5)
            puffs.emit(pcol, fire, f"padfire-{f:03d}-{k}", f, range(f, n + 1),
                       lambda age, b=base, r=rise: b + Vector((0.4 * age, 0.15 * age, r * age)),
                       lambda age: 0.45 + 1.5 * math.sqrt(min(age, 1.5) / 1.5),
                       lambda age: min(1.0, age / 0.05) * max(0.0, 0.85 * (1 - age / 2.2)),
                       lambda age: min(0.85, age / 0.7),
                       lambda age: max(0.0, 1.0 - age / 0.55))
