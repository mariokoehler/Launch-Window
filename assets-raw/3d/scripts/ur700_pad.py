"""The UR-700's pad clips at Site 110 (`ur700-launch-preparations`, `-countdown`, `-launch`), for the LK-700's Moon flights,
which flew on the Proton's pictures before. Daylight. The N1's clips' beats (n1_pad.py), its own story: the service tower's
floors are the N1's and would cut into this rocket, so it stands turned away. (shots/ur700.md)
- preparations: storable propellants: nothing frosts; tank lorries and hoses at the base, red-brown wisps of nitrogen dioxide from the
  couplings and the tanks' vents, a lorry driving off. Glitch: a coupling leaks, a thick brown jet, the valve shut. Failure:
  the jet meets the fuel and burns, the rocket blows up.
- countdown: the tower turning away, still turning; the base: the nine engines swing once to either side, a
  steering test; the wide shot. Glitch: one engine sticks at the end of its swing, then follows. Failure: a rough early start.
- launch: nine engines, the cloud out of the three trenches, a slow climb. Glitch: a thrust hiccup. Failure: the engines
  die, it sinks back leaning onto the pad and blows up.

    blender -b --python assets-raw/3d/scripts/ur700_<prep|countdown|launch>.py -- <variant> [first last] [--still t[,t..]]
    blender -b --python assets-raw/3d/scripts/ur700_pad.py -- --sidecars
"""
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import countdown_clip  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import launch_prep_clip  # noqa: E402
import n1_pad  # noqa: E402
import physics  # noqa: E402
import puffs  # noqa: E402
import r7_fx  # noqa: E402
import site110  # noqa: E402
import sputnik_launch  # noqa: E402
import style_tests  # noqa: E402
import ur700  # noqa: E402
import wreck  # noqa: E402

FPS = 30
CLIPS = launch_prep_clip.CLIPS
PREFIX = "ur700"
DECK = site110.DECK
WIDE = (Vector((-158.0, -72.0, 6.5)), Vector((6.0, 8.0, 46.0)), 31.0)
WIND = Vector((1.1, -0.3, 0.3))
ACCEL = 3.6
smooth = launch_clip.smooth


def mats():
    """(nitrogen dioxide, a jet of it, smoke, fire): the Proton's brown, for a bigger rocket."""
    no2 = puffs.material("puff-no2", density=1.1, white=(0.11, 0.047, 0.028), noise_scale=1.5)
    jet = puffs.material("puff-no2-jet", density=1.7, white=(0.105, 0.042, 0.023))
    for m in (no2, jet):                                  # (it swallows the blue: brown against the sky, not a pale haze)
        vol = next(nd for nd in m.node_tree.nodes if nd.type == "PRINCIPLED_VOLUME")
        for l in list(m.node_tree.links):
            if l.to_socket == vol.inputs["Absorption Color"]:
                m.node_tree.links.remove(l)
        vol.inputs["Absorption Color"].default_value = (0.62, 0.42, 0.28, 1)
    smoke = puffs.material("puff-smoke", density=2.0, white=(0.5, 0.36, 0.28), dark=(0.13, 0.075, 0.05))
    fire = puffs.material("puff-fire", density=3.0, white=(0.28, 0.16, 0.10), dark=(0.08, 0.045, 0.035),
                          heat=9.0, heat_color=(1.0, 0.36, 0.05))
    return no2, jet, smoke, fire


def scene(cam, turn=site110.AWAY):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    site110.build(common.collection("site110"))
    site110.tower(turn, 1.0)
    bpy.data.objects["S110_Pedestal"].hide_render = True          # (the N1's: the UR-700 has its own table)
    root = ur700.build(common.collection("ur700"), table=True)
    style_tests.look_clean()
    old = bpy.data.objects.get("lox-vent")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    c = style_tests.camera(location=tuple(cam[0]), target=tuple(cam[1]), lens=cam[2])
    c.data.clip_start = 0.5
    c.data.clip_end = site110.CLIP_END
    bpy.context.view_layer.update()
    return root, c


# The tanks' vents (azimuth, radius, height): on the oxidizer's tanks, turned to the camera's side
VENTS = ((236.0, 7.7, 33.5), (305.0, 7.6, 33.5), (200.0, 7.4, 17.2), (262.0, 3.1, 45.0))


def vents(col, mat, n, strength, seed=4, at=VENTS, size=1.0):
    for i, (az, r, z) in enumerate(at):
        rnd = random.Random(seed * 100 + i)                # (one each: the variants' lengths differ, their wisps mustn't)
        a = math.radians(az)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        p = d * r + Vector((0, 0, z))
        for f in range(n + 1):
            s = strength(f / FPS)
            if s <= 0 or (f + i) % 2:
                continue
            j = Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.1, 0.1)))
            puffs.emit(col, mat, f"no2-{seed}-{i}-{f:03d}", f, range(f, n + 1),
                       lambda age, p=p, d=d, j=j: p + (d + j) * (3.0 * size * (1 - math.exp(-age / 0.45))) + WIND * age + Vector((0, 0, -0.25 * age * age)),
                       lambda age: size * (0.25 + 1.5 * math.sqrt(min(age, 2.6) / 2.6)),
                       lambda age, s=min(s, 1.3): s * min(1.0, age / 0.1) * max(0.0, 0.5 * (1 - age / 2.8)))


class Plume:
    """A pale flame on each of the nine RD-270s, and the long one they merge into below."""

    def __init__(self, col, length=17.0, merged=52.0, kinds=("I", "II"), root=None):
        self.of = {k: [ur700.flame(o, col, 1.15, length, f"flame-{o.name}") for o in ur700.exits(k)] for k in kinds}
        e = common.empty("ur7-merged-at", col, root or bpy.data.objects["UR7_Root"], (0, 0, -6.0))
        self.merged = ur700.flame(e, col, 5.4 if "I" in kinds else 3.0, merged, "flame-merged")

    def key(self, f, k, width=1.0, kinds=None, merged=None):
        for kind, es in self.of.items():
            for i, e in enumerate(es):
                v = k if kinds is None else kinds[kind]
                ur700.key_flame(e, f, v * (1 + 0.05 * math.sin(f * 1.7 + i * 2)), width)
        ur700.key_flame(self.merged, f, (k if merged is None else merged) * (1 + 0.04 * math.sin(f * 1.3)), width)


def blow_up(root, flight_matrix, fb, n, pcol, smoke, fire, blast_z):
    """wreck.break_up with the pieces passing through each other: the cluster's hulls start inside one another."""
    skin = common.material("ur7-shard", (0.78, 0.77, 0.72), roughness=0.5)
    sim = physics.simulate

    def loose(pieces, release, last, colliders, **kw):
        return sim(pieces, release, last, colliders, self_collide=False, **kw)
    physics.simulate = loose
    try:
        return wreck.break_up(root, ur700.GROUPS, skin, site110.COLLIDERS, flight_matrix, fb, n, common.collection("wreck"), pcol,
                              smoke, fire, blast_z=blast_z, rise=0.6, fireball=3.6, shard_z=(6.0, 50.0), shard_r=6.0)
    finally:
        physics.simulate = sim


def brown_cloud(at, pcol, no2, fb, n, seed=17):
    """What doesn't burn of the nitrogen tetroxide: a red-brown cloud rolling out from under the fireball."""
    rnd = random.Random(seed)
    for j in range(26):
        a = rnd.uniform(0, 2 * math.pi)
        d = Vector((math.cos(a), math.sin(a), rnd.uniform(0.05, 0.5)))
        reach, size = rnd.uniform(18.0, 44.0), rnd.uniform(6.0, 10.0)
        born = fb + 4 + int(rnd.uniform(0, 14))
        puffs.emit(pcol, no2, f"brown-{j:02d}", born, range(born, n + 1),
                   lambda age, d=d, r=reach: at + d * r * (1 - math.exp(-age / 1.1)) + Vector((1.5, 0, 2.5)) * age,
                   lambda age, s=size: s * (0.4 + 0.8 * (1 - math.exp(-age / 0.9))) + 1.0 * age,
                   lambda age: min(1.0, age / 0.3) * max(0.0, 0.55 - 0.08 * age))


def explode(root, flight_matrix, fb, n, pcol, blast_z):
    no2, jet, smoke, fire = mats()
    blow_up(root, flight_matrix, fb, n, pcol, smoke, fire, blast_z)
    at = flight_matrix(fb).translation + Vector((0, 0, blast_z + 4.0))
    n1_pad.more_fire(at, pcol, fire, smoke, fb, n)
    brown_cloud(at, pcol, no2, fb, n)


# --- the fuelling gear ----------------------------------------------------------------------------

def lorry(col, name, at, turn, tank):
    """A tank lorry (our own simple one, 9.6 m): an olive cab and chassis, three axles, the tank in its propellant's colour."""
    olive = common.material("lorry-olive", (0.10, 0.13, 0.06), roughness=0.55)
    black = common.material("lorry-rubber", (0.02, 0.02, 0.02), roughness=0.8)
    glass = common.material("lorry-glass", (0.03, 0.05, 0.07), roughness=0.08, metallic=0.3)
    band = common.material("lorry-band", (0.5, 0.03, 0.02), roughness=0.5)
    steel = common.material("lorry-steel", (0.45, 0.46, 0.47), roughness=0.35, metallic=0.8)
    root = common.empty(name, col, None, tuple(at))
    root.rotation_euler = (0, 0, math.radians(turn))

    def part(tag, bm, mat, angle=35):
        return common.mesh_object(f"{name}-{tag}", bm, col, mat, root, smooth_angle=angle)
    part("frame", common.box((9.2, 0.9, 0.3), (0.0, 0, 1.0)), olive)
    part("cab", common.box((1.5, 2.5, 1.75), (3.55, 0, 2.2)), olive)
    part("bonnet", common.box((1.3, 1.5, 0.95), (4.9, 0, 1.75)), olive)
    part("windscreen", common.box((0.06, 2.1, 0.65), (4.32, 0, 2.62)), glass)
    for s in (1, -1):
        part(f"window{s}", common.box((0.8, 0.06, 0.6), (3.6, 1.25 * s, 2.6)), glass)
        part(f"wing{s}", common.box((1.5, 0.5, 0.12), (4.75, 1.0 * s, 1.35)), olive)
    t = common.lathe([(0.0, -3.1), (0.75, -3.05), (1.12, -2.85), (1.22, -2.6), (1.22, 2.6), (1.12, 2.85), (0.75, 3.05), (0.0, 3.1)], 40)
    bmesh.ops.rotate(t, verts=t.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"))
    o = part("tank", t, common.material(f"lorry-{tank}", {"oxidizer": (0.50, 0.24, 0.045), "fuel": (0.62, 0.62, 0.58)}[tank], roughness=0.4), 40)
    o.location = (-0.6, 0, 2.5)
    for x in (-2.6, 1.4):
        b = common.lathe([(1.235, -0.13), (1.25, -0.1), (1.25, 0.1), (1.235, 0.13)], 40)
        bmesh.ops.rotate(b, verts=b.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"))
        part(f"band{x}", b, band).location = (x, 0, 2.5)
    part("hatch", common.box((0.9, 0.9, 0.35), (-0.6, 0, 3.8)), steel)
    part("walk", common.box((5.0, 0.5, 0.06), (-0.6, 0.0, 3.76)), steel)
    part("pumps", common.box((0.7, 2.0, 1.2), (-4.1, 0, 1.75)), steel)
    for x in (4.3, -1.9, -3.2):
        for s in (1, -1):
            w = common.lathe([(0.0, -0.18), (0.45, -0.18), (0.58, -0.12), (0.58, 0.12), (0.45, 0.18), (0.0, 0.18)], 28)
            bmesh.ops.rotate(w, verts=w.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "X"))
            part(f"wheel{x}{s}", w, black, 30).location = (x, 1.05 * s, 0.58)
    return root


def hose(col, name, pts, r=0.11, color=(0.03, 0.03, 0.035)):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.materials.append(common.material(f"{name}-m", color, roughness=0.7))
    o = bpy.data.objects.new(name, cu)
    col.objects.link(o)
    return o


OX_AT = Vector((-3.35, -7.25, 9.4))          # a filling coupling on pair A's left module, its oxidizer's
FU_AT = Vector((3.35, -7.25, 9.4))           # and the fuel's on the right one
OX_OUT = Vector((-0.55, -0.83, 0.0)).normalized()


def fuelling(col, n):
    """Two lorries at the base with their hoses up to the couplings over a light stand; a third driving off."""
    yellow = common.material("stand-yellow", (0.62, 0.42, 0.04), roughness=0.5)
    red = common.material("coupling-red", (0.5, 0.03, 0.02), roughness=0.45)
    lorry(col, "lorry-ox", (-17.5, -19.5, DECK), 205.0, "oxidizer")
    lorry(col, "lorry-fuel", (15.5, -20.5, DECK), -25.0, "fuel")
    for side, c, tail, colr in ((-1, OX_AT, Vector((-13.6, -17.7, DECK + 1.6)), (0.25, 0.10, 0.02)), (1, FU_AT, Vector((11.7, -18.8, DECK + 1.6)), (0.03, 0.03, 0.035))):
        foot = Vector((5.6 * side, -13.0, DECK))
        bm = bmesh.new()
        for dx in (-0.5, 0.5):
            for dy in (-0.5, 0.5):
                common.beam((foot.x + dx, foot.y + dy, DECK), (foot.x + dx * 0.6, foot.y + dy * 0.6, DECK + 7.2), 0.07, bm)
        for k in range(6):
            z0, z1 = DECK + 1.2 * k, DECK + 1.2 * (k + 1)
            s0, s1 = 0.5 * (1 - 0.4 * (z0 - DECK) / 7.2), 0.5 * (1 - 0.4 * (z1 - DECK) / 7.2)
            for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
                common.beam((foot.x + a[0] * s0, foot.y + a[1] * s0, z0), (foot.x + b[0] * s1, foot.y + b[1] * s1, z1), 0.035, bm)
        common.mesh_object(f"stand{side}", bm, col, yellow)
        common.mesh_object(f"stand-foot{side}", common.box((2.2, 2.2, 0.12), (foot.x, foot.y, DECK + 0.06)), col, yellow)
        out = Vector((c.x - 2.1 * side, c.y + 5.46, 0)).normalized()
        for k in (0, 1):
            off = Vector((0.16 * (2 * k - 1), 0, 0.0))
            hose(col, f"hose{side}{k}", [tail + off * 3, Vector((tail.x * 0.75 + foot.x * 0.25, tail.y * 0.75 + foot.y * 0.25, DECK + 0.25)) + off * 3,
                                         Vector((foot.x + 0.6 * side, foot.y - 0.6, DECK + 1.2)) + off, foot + Vector((0, 0, 7.45)) + off,
                                         c + out * 1.1 + Vector((0, 0, -0.25)) + off, c + off], color=colr)
        q = common.mesh_object(f"coupling{side}", common.lathe([(0.0, 0.0), (0.42, 0.0), (0.42, 0.25), (0.25, 0.4), (0.25, 0.7), (0.0, 0.7)], 24), col, red,
                               smooth_angle=35)
        q.location = c - out * 0.15
        q.rotation_euler = out.to_track_quat("Z", "Y").to_euler()
    away = lorry(col, "lorry-away", (-31.0, -34.0, DECK), 200.0, "oxidizer")
    d = Vector((math.cos(math.radians(200.0)), math.sin(math.radians(200.0)), 0.0))
    for f in range(n + 1):                                          # (walking pace, 1.8 m/s)
        away.location = Vector((-22.0, -38.0, DECK)) + d * 1.8 * f / FPS
        away.keyframe_insert("location", frame=f)
    for fc in puffs._fcurves(away):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


# --- preparations --------------------------------------------------------------------------------

PREP_PATH = [
    (Vector((-74.0, -118.0, 7.5)), Vector((6.0, 2.0, 38.0)), 27.0),
    (Vector((-40.0, -66.0, 9.0)), Vector((0.0, -2.0, 20.0)), 28.0),
    (Vector((-22.0, -46.0, 8.0)), Vector((-0.5, -6.0, 12.5)), 29.0),
]


def build_prep(variant, n):
    root, cam = scene(PREP_PATH[0])
    launch_prep_clip.PATH = PREP_PATH
    launch_prep_clip.camera(cam, variant, n)
    fuelling(common.collection("fuelling"), n)
    pcol = common.collection("puffs")
    no2, jet, smoke, fire = mats()
    P = launch_prep_clip
    burst = P.BURST
    gone = (lambda t: t >= burst) if variant == "failure" else (lambda t: False)
    vents(pcol, no2, n, lambda t: 0.0 if gone(t) else 0.55 + 0.7 * P.fill(variant, t))
    a = math.degrees(math.atan2(OX_AT.y, OX_AT.x)) % 360
    vents(pcol, no2, n, lambda t: 0.0 if gone(t) or P.leaking(variant, t) else 0.75, seed=5,          # round the oxidizer's coupling
          at=((a, math.hypot(OX_AT.x, OX_AT.y) + 0.3, OX_AT.z),), size=0.55)
    rnd = random.Random(21)
    away = (OX_OUT + Vector((-0.55, 0.0, 0.05))).normalized()
    for f in range(n + 1):
        t = f / FPS
        if not P.leaking(variant, t):
            continue
        s = min(1.0, (t - P.LEAK) / 0.15)
        if variant == "glitch":
            s *= max(0.0, min(1.0, (P.VALVE - t) / 0.2))
        for k in range(4):
            d = (away + Vector((rnd.uniform(-0.14, 0.14), rnd.uniform(-0.14, 0.14), rnd.uniform(-0.05, 0.10)))).normalized()
            sub = k / 4 / FPS
            puffs.emit(pcol, jet, f"leak-{f:03d}-{k}", f, range(f, n + 1),
                       lambda age, d=d, sub=sub, s=s: _ground(OX_AT + d * (17.0 * s * (1 - math.exp(-(age + sub) / 0.4))) + Vector((0, 0, -1.6 * age * age))),
                       lambda age: 0.25 + 3.2 * math.sqrt(min(age, 1.8) / 1.8),
                       lambda age, s=s: s * min(1.0, age / 0.03) * max(0.0, 0.85 * (1 - age / 1.8)))
    if variant == "failure":
        fb, fi = int(round(burst * FPS)), int(round(P.IGNITE * FPS))
        for f in range(fi, fb + 8):                       # the jet meets the fuel: it burns on touch, and the fire climbs the side
            k = min(1.0, (f - fi) / 20)
            for j in range(3):
                off = Vector((rnd.uniform(-1.6, 2.6), rnd.uniform(-1.4, 0.3), rnd.uniform(-5.5, 2.0))) * (0.5 + k)
                puffs.emit(pcol, fire, f"jetfire-{f:03d}-{j}", f, range(f, n + 1),
                           lambda age, off=off: OX_AT + away * 1.2 + off + away * 3.0 * age + Vector((0, 0, 5.5 * age)),
                           lambda age, k=k: (0.7 + 0.8 * k) + 1.8 * math.sqrt(min(age, 1.5) / 1.5),
                           lambda age: min(1.0, age / 0.06) * max(0.0, 0.95 - 0.6 * age),
                           lambda age: min(0.9, age / 0.9), lambda age: max(0.0, 1.0 - age / 0.7))
        explode(root, lambda f: Matrix(), fb, n, pcol, 12.0)
    n1_pad.blur()


def _ground(p):
    return Vector((p.x, p.y, max(p.z, DECK + 0.6)))


def prep_sidecar(v):
    d = launch_prep_clip.sidecar(v)
    d["cues"] = [c for c in d["cues"] if c["sound"] != "vent"]           # (no white venting roar: brown wisps)
    return d


# --- countdown -----------------------------------------------------------------------------------

DURATION_C = {"success": 7.0, "glitch": 8.0, "failure": 7.6}
REVEAL_C = {"success": 5.0, "glitch": 4.4, "failure": 5.15}
EARLY, HARD = countdown_clip.EARLY, countdown_clip.HARD
TURN_FROM, TURN_RATE = 40.0, 3.4  # degrees, degrees a second; from 20 degrees on its floors are over 10 m clear of the rocket
SWING = (2.3, 2.75, 2.9, 3.75, 3.9, 4.35)       # the steering test: out, held, across, held, home (the keys' times)
STUCK, FREE = 3.9, 5.3                            # the glitch: one engine stays at the end of its swing, till then
STICKS = "UR7_RD270_I_3"                          # (the near left one)
TOWER_SHOT = ((Vector((-40.0, -172.0, 6.0)), Vector((16.0, 12.0, 54.0)), 27.0), (Vector((-43.0, -169.0, 6.5)), Vector((17.0, 12.0, 54.0)), 27.5))
BASE_SHOT = ((Vector((-8.6, -23.5, 6.0)), Vector((-1.2, -4.0, 2.75)), 40.0), (Vector((-8.1, -22.6, 5.8)), Vector((-1.2, -4.0, 2.75)), 41.0))
STUCK_SHOT = ((Vector((-1.5, -19.5, 5.4)), Vector((0.0, -7.0, 2.7)), 38.0), (Vector((-1.4, -18.9, 5.3)), Vector((0.0, -7.0, 2.7)), 38.5))     # the glitch's own: the stuck one beside its neighbour
WIDE_SHOT = (WIDE, WIDE)


def swing_at(engine, variant, t):
    a = [0.0, 7.5, 7.5, -7.5, -7.5, 0.0]
    if variant == "glitch" and engine == STICKS and t > STUCK:
        if t < FREE:                                     # (it tries three times to come home)
            return -7.5 + 1.3 * (1 - math.cos(2 * math.pi * 3 * (t - STUCK) / (FREE - STUCK)))
        return -7.5 * (1 - smooth((t - FREE) / 0.5))
    if t <= SWING[0]:
        return 0.0
    for (t0, a0), (t1, a1) in zip(zip(SWING, a), zip(SWING[1:], a[1:])):
        if t <= t1:
            return a0 + (a1 - a0) * smooth((t - t0) / (t1 - t0))
    return 0.0


def build_countdown(variant, n):
    root, cam = scene(WIDE)
    wides = {"success": 4.6, "glitch": 6.2, "failure": 4.6}
    wide = wides[variant]
    countdown_clip.SHOTS = {v: [(0.0, TOWER_SHOT), (2.1, BASE_SHOT), (wides[v], WIDE_SHOT)] for v in ("success", "glitch", "failure")}
    countdown_clip.SHOTS["glitch"].insert(2, (REVEAL_C["glitch"], STUCK_SHOT))
    countdown_clip.DURATION = DURATION_C
    countdown_clip.camera_shared(cam, variant, n)
    fw = int(round(wide * FPS))
    for f in range(n + 1):
        site110.tower(site110.AWAY if f >= fw else TURN_FROM + TURN_RATE * f / FPS, 1.0, frame=f)
        for e in [f"UR7_RD270_I_{k}" for k in range(1, 7)] + [f"UR7_RD270_II_{k}" for k in (1, 2, 3)]:
            ur700.swing(e, swing_at(e, variant, f / FPS), f)
    for fc in puffs._fcurves(bpy.data.objects["S110_Tower"]):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"                 # (a cut in time at the wide shot: no blur across it)
    pcol = common.collection("puffs")
    no2, jet, smoke, fire = mats()
    blown = (lambda t: t >= HARD) if variant == "failure" else (lambda t: False)
    vents(pcol, no2, n, lambda t: 0.0 if blown(t) else 0.7)
    if variant == "failure":
        plume = Plume(common.collection("exhaust"), length=9.0, merged=12.0)
        rnd = random.Random(9)
        fe, fh = int(round(EARLY * FPS)), int(round(HARD * FPS))
        for f in range(n + 1):
            plume.key(f, rnd.uniform(0.1, 0.9) if fe <= f < fh else 0.0)
        for f in range(fe, fh + 6):
            for side in range(4):
                a = rnd.uniform(0, 2 * math.pi)
                d = Vector((math.cos(a), math.sin(a), 0.25)).normalized()
                puffs.emit(pcol, fire if side < 2 else smoke, f"early-{f:03d}-{side}", f, range(f, n + 1),
                           lambda age, d=d: Vector((0, 0, 2.0)) + d * (9.0 + 13.0 * (1 - math.exp(-age / 0.5))) + Vector((0, 0, 2.5 * age)),
                           lambda age: 1.6 + 4.5 * math.sqrt(min(age, 2.0) / 2.0),
                           lambda age: min(1.0, age / 0.06) * max(0.0, 0.8 * (1 - age / 2.4)),
                           (lambda age: min(0.8, age / 0.8)) if side < 2 else (lambda age: 0.55),
                           (lambda age: max(0.0, 1.0 - age / 0.5)) if side < 2 else None)
        explode(root, lambda f: Matrix(), fh, n, pcol, 6.0)
    n1_pad.blur()


def countdown_sidecar(v):
    cues = [dict(at=0.15, sound="radio-guidance-internal"), dict(at=0.0, sound="servo"), dict(at=SWING[0], sound="servo")]
    if v == "glitch":
        cues += [dict(at=REVEAL_C["glitch"] + 0.05, sound="radio-countdown-hold"), dict(at=FREE, sound="servo")]
    if v == "failure":
        cues += [dict(at=HARD, sound="explosion-debris"), dict(at=HARD + 0.15, sound="radio-cutoff")]
    return dict(duration=DURATION_C[v], revealAt=REVEAL_C[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- launch --------------------------------------------------------------------------------------

def build_launch(variant, n):
    root, cam = scene(WIDE)
    launch_clip.CG, launch_clip.ACCEL = ur700.CG, ACCEL
    launch_clip.DRIFT = (1.4, 3.0)                     # (the dead rocket leans, slowly)
    across = tuple(cam.matrix_world.to_3x3().col[0])[:2]
    flight = sputnik_launch.Flight(variant, across)
    col = common.collection("exhaust")
    plume = Plume(col)
    light = bpy.data.lights.new("flame-light", "POINT")
    light.color = (1.0, 0.62, 0.32)
    light.shadow_soft_size = 8.0
    light.volume_factor = 0.25
    lo = bpy.data.objects.new("flame-light", light)
    col.objects.link(lo)
    lo.parent = root
    lo.location = (0, 0, -9.0)
    k = 1.4
    cloud = exhaust.pad_cloud(col, r7_fx.pit_lobes(k), density=1.5, size=(380 * k, 90 * k, 84 * k), center=(80 * k, 0, 12 * k),
                              color=(0.86, 0.68, 0.54), glow_at=(0, 0, -5.0), glow_radius=24.0, glow=2.2, noise_scale=0.22, billow=1.1)
    cmat = cloud.data.materials[0]
    noises = [nd for nd in cmat.node_tree.nodes if nd.type == "TEX_NOISE"]
    for nd in noises:
        nd.noise_dimensions = "4D"
    glow_in = next(nd for nd in cmat.node_tree.nodes if nd.type == "MAP_RANGE" and abs(nd.inputs["To Min"].default_value - 2.2) < 1e-6)
    streams = site110.clouds(cloud)
    no2, jet, smoke, fire = mats()
    steam = puffs.material("puff-steam-red", density=2.6, white=(0.84, 0.68, 0.55))
    pcol = common.collection("puffs")
    vents(pcol, no2, n, lambda t: 0.7 if t < 1.0 else 0.0)
    rnd = random.Random(7)
    for f in range(n + 1):
        s = flight.states[f]
        t, whole = s["t"], s["whole"]
        if whole or variant != "failure":
            root.matrix_world = flight.matrix(f, 0.0)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        flick = 1.0 + 0.05 * math.sin(f * 2.3) + 0.03 * math.sin(f * 5.1)
        length = (s["thrust"] * flick) if whole else 0.0
        if s["rough"] > 0:
            length *= 1.0 - 0.45 * s["rough"] * rnd.random()
        plume.key(f, length)
        light.energy = 2.4e6 * (s["thrust"] if whole else 0.0) * flick
        light.keyframe_insert("energy", frame=f)
        grow = 0.0 if t < launch_clip.IGNITE else 0.12 + 0.88 * (1 - math.exp(-(t - launch_clip.IGNITE) / 2.2))
        for c in streams:
            c.scale = (max(grow, 0.001),) * 3
            c.keyframe_insert("scale", frame=f)
            c.hide_render = grow < 0.01
            c.keyframe_insert("hide_render", frame=f)
        for nd in noises:
            launch_clip.key_node_input(nd.inputs["W"], t * 0.25, f)
        launch_clip.key_node_input(glow_in.inputs["To Min"], 2.2 * s["thrust"] * max(0.1, 1 - s["base"].z / 45) if whole else 0.0, f)
        follow = smooth((t - launch_clip.RELEASE - 0.3) / 1.4)
        aim = WIDE[1] + Vector((0, 0, 0.55 * s["base"].z * follow))
        cam.rotation_euler = (aim - WIDE[0]).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("rotation_euler", frame=f)
    if variant == "failure":
        fb = int(round(launch_clip.BREAKUP * FPS))
        explode(root, lambda f: flight.matrix(f, 0.0), fb, n, pcol, 8.0)
    n1_pad.trail(flight, pcol, steam, smoke, n)
    for fc in puffs._fcurves(root) + puffs._fcurves(cam):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    n1_pad.blur()


def launch_sidecar(v):
    d = json.loads((CLIPS / f"soyuz-l1-launch-{v}.json").read_text(encoding="utf-8"))
    d["cues"] = [c for c in d["cues"] if c["sound"] != "vent"]           # (nothing vents white)
    return d


# --- sidecars, entry -----------------------------------------------------------------------------

def write_sidecars():
    """The drawn clips' timing, as every other rocket's."""
    for v in ("success", "glitch", "failure"):
        for which, d in (("launch-preparations", prep_sidecar(v)), ("countdown", countdown_sidecar(v)), ("launch", launch_sidecar(v))):
            p = CLIPS / f"{PREFIX}-{which}-{v}.json"
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
            print("wrote", p)


def main(which):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    durations = {"launch-preparations": launch_prep_clip.DURATION, "countdown": DURATION_C, "launch": launch_clip.DURATION}
    build, vr = {"launch-preparations": (build_prep, (5.0, 400.0)), "countdown": (build_countdown, (5.0, 500.0)),
                 "launch": (build_launch, (30.0, 600.0))}[which]
    launch_clip.VOLUME_RANGE = vr
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(durations[which][variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    build(variant, n)
    sc.frame_start, sc.frame_end = 0, n
    clip = f"{PREFIX}-{which}"
    if "--still" in argv:
        for t in argv[argv.index("--still") + 1].split(","):
            launch_clip.render_still(variant, float(t), launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{float(t):.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
