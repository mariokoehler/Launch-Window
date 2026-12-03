"""Pegasus's ascent on the Saturn I (`pegasus-ascent`: its own, where the game plays Apollo's), three
variants, as frames.

    blender -b --python assets-raw/3d/scripts/pegasus_ascent.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/pegasus_ascent.py -- --sidecars

The story (shots/pegasus.md, step 4), two scenes cut together:
1. GROUND, long lens from the Cape: the Saturn I high and bright, pitching over, its trail curving down
   (Explorer's ground shot);
2. HIGH UP, beside it at the S-I's burnout: the eight H-1s die; retro-rockets flash and the S-I drops
   away; the S-IV's six RL10s light (their flame nearly invisible: pale blue cones); then the escape
   tower fires off the boilerplate and arcs away.
- glitch: one RL10 is late to light: the stage wobbles off its line, then steadies.
- failure: the stages don't part cleanly: the S-IV lights into the S-I's interstage, and the stack
  breaks up.
The high scene is in a frame that moves with the S-IV: no gravity, only relative motion.
"""
import json
import math
import os
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ascent_clip  # noqa: E402
import common  # noqa: E402
import earth  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import lc37  # noqa: E402
import puffs  # noqa: E402
import saturn1  # noqa: E402
import sat1_fx  # noqa: E402
import sputnik_ascent  # noqa: E402
import style_tests  # noqa: E402

CLIP = os.environ.get("LW_SAT_PREFIX", "pegasus") + "-ascent"       # (tug_*.py: the S-IVB tug's)
CLIPS = ascent_clip.CLIPS
FPS = 30
DURATION = {"success": 7.0, "glitch": 7.2, "failure": 7.2}
REVEAL = {"success": 5.4, "glitch": 5.2, "failure": 4.6}
CUT_HIGH = 2.6
BURNOUT = 3.4
SEPARATE = 3.7            # the variants part here
IGNITE = 4.2            # the RL10s
LATE = 0.6              # the glitch's late RL10
TOWER = 5.0             # the escape tower fires
BREAK = 4.6             # the failure
ELEVATION = math.radians(24)
AXIS = Vector((math.cos(ELEVATION), 0.0, math.sin(ELEVATION)))
SUN = Vector((0.35, -0.6, 0.72))
CAM = (Vector((-10.0, -64.0, 10.0)), Vector((6.0, 0.0, 2.0)), 30.0)
MID = 30.0                # the upper stage's middle above the root (apollo_ascent.py's Saturn V: further)


def smooth(x):
    return launch_clip.smooth(x)


def build_ground(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    lc37.build(common.collection("lc37"))
    root = saturn1.build(common.collection("sat1"))
    for socket, (bottom, top) in saturn1.lox_levels():
        socket.default_value = bottom - 1.0
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    cam = style_tests.camera(location=tuple(ascent_clip.GROUND_CAM), target=tuple(ascent_clip.path(0)), lens=420)
    cam.data.clip_end = 30000
    col = common.collection("exhaust")
    exits = sat1_fx.flames(col, length=22.0)
    for e in exits:
        e.scale = (1.5, 1.5, 1.0)
    for f in range(n + 1):
        t = f / FPS
        at = ascent_clip.path(t)
        root.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(ascent_clip.pitch(t), 4, "Y")
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        lag = ascent_clip.path(max(0.0, t - 0.15)) + Vector((0, 0, 26))
        cam.rotation_euler = (lag - ascent_clip.GROUND_CAM).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("rotation_euler", frame=f)
    ascent_clip.trail(col, n)
    bpy.context.scene.render.use_motion_blur = True
    return cam


def _rl10(col, parent, k, length=7.0):
    """A pale blue hydrogen flame from an RL10's exit."""
    noz = bpy.data.objects[f"sat1-s4-chamber{k}"]
    e = common.empty(f"rl10-exit{k}", col, noz, (0, 0, 0))
    o, c = exhaust.flame(e, col, nozzle_r=0.5, length=length, name=f"rl10-{k}")
    for m in (o, c):
        mat = m.data.materials[0]
        for nd in mat.node_tree.nodes:
            if nd.type == "VALTORGB":
                for el in nd.color_ramp.elements:
                    r, g, b, a = el.color
                    el.color = (0.55 * b + 0.2, 0.6 * b + 0.35, 1.0, a)
            if nd.type == "EMISSION":
                nd.inputs["Strength"].default_value *= 0.35
    return e


def build_high(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    root = saturn1.build(common.collection("sat1"))
    for socket, (bottom, top) in saturn1.lox_levels():
        socket.default_value = bottom - 1.0
    cam = style_tests.camera(location=tuple(CAM[0]), target=tuple(CAM[1]), lens=CAM[2])
    sc = bpy.context.scene
    earth.build(common.collection("orbit"), SUN, altitude=8.0e4, clouds=0.75, over=(27.0, -72.0))
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    rest = Matrix.Translation(-AXIS * MID) @ sputnik_ascent.upright(AXIS)       # the S-IV's middle at the origin
    root.matrix_world = rest
    bpy.context.view_layer.update()
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    s1 = bpy.data.objects["sat1-s1-stage"]
    s4 = bpy.data.objects["sat1-s4-stage"]
    csm = bpy.data.objects["sat1-csm"]
    les = bpy.data.objects["sat1-les"]
    exits = sat1_fx.flames(excol, length=26.0)
    for e in exits:
        for f in range(n + 1):
            t = f / FPS
            k = 1.0 if t < BURNOUT - 0.15 else max(0.0, (BURNOUT - t) / 0.15)
            e.scale = (2.4, 2.4, max(k, 0.001))
            e.keyframe_insert("scale", frame=f)
            for c in e.children:
                c.hide_render = k < 0.01
                c.keyframe_insert("hide_render", frame=f)
    rl10 = [_rl10(excol, s4, k) for k in range(1 if saturn1.J2 else 6)]
    fb = int(round(BREAK * FPS))
    for k, e in enumerate(rl10):
        lit = IGNITE + (LATE if variant == "glitch" and k == 2 else 0.0)
        for f in range(n + 1):
            t = f / FPS
            v = 0.0 if t < lit else min(1.0, (t - lit) / 0.2) * (1 + 0.04 * math.sin(f * 2.3 + k))
            if variant == "failure" and f >= fb:
                v = 0.0
            e.scale = (1.6, 1.6, max(v, 0.001))
            e.keyframe_insert("scale", frame=f)
            for c in e.children:
                c.hide_render = v < 0.01
                c.keyframe_insert("hide_render", frame=f)
    # the S-I drops away (retro-rockets push it back); the S-IV holds the frame
    s1.rotation_mode = s4.rotation_mode = les.rotation_mode = "QUATERNION"
    tumble = Vector((0.2, 1.0, 0.3)).normalized()
    for f in range(n + 1):
        t = f / FPS
        u = max(0.0, t - SEPARATE)
        if variant == "failure":
            u = min(u, 0.42)                                 # they hang together (from 4.12 s: after the fork, 4.1; 0.25 parted 0.15 s before)
        back = -0.5 * 9.0 * u * u
        s1.matrix_basis = Matrix.Translation((0, 0, back)) @ Matrix.Rotation(math.radians(6) * u, 4, tumble)
        s1.keyframe_insert("location", frame=f)
        s1.keyframe_insert("rotation_quaternion", frame=f)
        m4 = Matrix()
        if variant == "glitch" and t > IGNITE:
            w = t - IGNITE
            wob = math.radians(3.5) * math.sin(2 * math.pi * 1.1 * w) * (min(1.0, w / 0.3) if t < IGNITE + LATE else math.exp(-(t - IGNITE - LATE) / 0.8))
            m4 = Matrix.Translation((0, 0, MID)) @ Matrix.Rotation(wob, 4, "X") @ Matrix.Translation((0, 0, -MID))
        if variant != "failure" and t > IGNITE:
            m4 = Matrix.Translation((0, 0, 0.5 * 3.0 * (t - IGNITE) ** 2)) @ m4
        s4.matrix_basis = m4
        s4.keyframe_insert("location", frame=f)
        s4.keyframe_insert("rotation_quaternion", frame=f)
        # the escape tower: its motor fires and it arcs away
        v = max(0.0, t - TOWER) if variant != "failure" else 0.0
        les.matrix_basis = Matrix.Translation((2.5 * v * v, 0, 0.5 * 30.0 * v * v)) @ Matrix.Rotation(math.radians(25) * v, 4, "Y")
        les.keyframe_insert("location", frame=f)
        les.keyframe_insert("rotation_quaternion", frame=f)
    # retro-rocket flashes at the separation, the tower's motor plume
    gas = puffs.material("puff-bits", density=3.0, white=(0.85, 0.83, 0.8))
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.3, 0.03))
    fs = int(round(SEPARATE * FPS))
    sc.frame_set(fs)
    joint = rest @ Vector((0, 0, saturn1.S1_TOP - 1.0))
    rnd = random.Random(8)
    for k in range(8):
        a = 2 * math.pi * k / 8
        d = (sputnik_ascent.upright(AXIS).to_3x3() @ Vector((math.cos(a), math.sin(a), -0.6))).normalized()
        puffs.emit(pcol, gas, f"retro-{k}", fs, range(fs, n + 1),
                   lambda age, d=d: joint + d * (3.2 + 9.0 * (1 - math.exp(-age / 0.25))),
                   lambda age: 0.3 + 1.4 * math.sqrt(min(age, 0.6) / 0.6),
                   lambda age: min(1.0, age / 0.02) * max(0.0, 0.45 * (1 - age / 0.7)),
                   None, lambda age: max(0.0, 0.8 - age / 0.2))
    if variant != "failure" and getattr(saturn1, "HAS_LES", not saturn1.J2):   # (the tug's Saturn IB carries no tower)
        ft = int(round(TOWER * FPS))
        for f in range(ft, min(n, ft + 40)):
            sc.frame_set(f)
            at = les.matrix_world @ Vector((0, 0, saturn1.CM[1] + 2.0))
            puffs.emit(pcol, fire, f"les-{f:03d}", f, range(f, n + 1),
                       lambda age, at=at.copy(): at - AXIS * (6.0 * age),
                       lambda age: 0.3 + 1.2 * math.sqrt(min(age, 0.8) / 0.8),
                       lambda age: min(1.0, age / 0.03) * max(0.0, 0.6 * (1 - age / 0.8)),
                       lambda age: min(0.6, age / 0.5), lambda age: max(0.0, 1.0 - age / 0.25))
    fairing = [bpy.data.objects.get(f"sat1-fairing-{h}") for h in "ab"]
    if all(fairing):                                     # ("1b-transtage": the shroud's halves swing open on their hinges, fall
        for side, h in ((-1, fairing[0]), (1, fairing[1])):     # behind as the S-IVB pulls ahead, and tumble away; not in the failure)
            h.rotation_mode = "XYZ"
            l0 = h.location.copy()
            for f in range(n + 1):
                t = f / FPS
                u = max(0.0, t - TOWER) if variant != "failure" else 0.0
                lag = 0.5 * 3.0 * ((t - IGNITE) ** 2 - (TOWER - IGNITE) ** 2) if u > 0 else 0.0
                h.rotation_euler = (-side * (math.radians(60) * min(1.0, u / 0.7) + math.radians(30) * u), 0, 0)
                h.location = l0 + Vector((0, side * (0.8 * u + 0.6 * u * u), -lag))
                h.keyframe_insert("rotation_euler", frame=f)
                h.keyframe_insert("location", frame=f)
    if variant == "failure":
        sputnik_ascent.CENTRE_Z = 0
        space_breakup(root, fb, n, excol, pcol)
    camera_high(variant, cam, n)
    sc.render.use_motion_blur = True
    return cam


def space_breakup(root, fb, n, col, pcol):
    """The stack in pieces: S-IV, the S-I's tank bundles, the nose; a flash, no ground."""
    rnd = random.Random(31)
    bpy.context.scene.frame_set(fb - 1)
    bpy.context.view_layer.update()
    meshes = [o for o in root.children_recursive if o.type == "MESH" and not o.hide_render]   # (hidden parts stay hidden)
    _kept = [o.name for o in root.children_recursive if o.type == "MESH" and o.hide_render]
    if _kept:
        print("break-up keeps hidden:", ", ".join(_kept[:8]))
    groups = {}
    for o in meshes:
        key = next((g for g, keys, _ in sat1_fx.GROUPS              # (a key ending in "-" is a name's start: the stacks')
                    if any(f"-{k}" in o.name or k.endswith("-") and o.name.startswith(k) for k in keys)), "s4")
        groups.setdefault(key, []).append(o)
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.3, 0.03))
    smoke = puffs.material("puff-smoke", density=2.0, white=(0.55, 0.52, 0.48), dark=(0.05, 0.045, 0.04))
    centre = root.matrix_world @ Vector((0, 0, saturn1.S1_TOP))
    for key, objs in groups.items():
        holder = common.empty(f"frag-{key}", col)
        mid = sum((o.matrix_world.translation for o in objs), Vector()) / len(objs)
        holder.location = mid
        bpy.context.view_layer.update()
        for o in objs:
            c = o.copy()
            c.animation_data_clear()
            col.objects.link(c)
            c.parent = holder
            c.matrix_parent_inverse = holder.matrix_world.inverted()
            c.matrix_world = o.matrix_world.copy()
            for obj, before in ((c, True), (o, False)):
                # (an original keeps its own frame 0: a key there lit the RL10 flames for the failure's first frame)
                for f, hide in ((0, before), (fb - 1, before), (fb, not before)) if obj is c else ((fb - 1, before), (fb, not before)):
                    obj.hide_render = hide
                    obj.keyframe_insert("hide_render", frame=f)
        v = mid - centre
        v = (v.normalized() if v.length > 0.1 else Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized()) * rnd.uniform(5, 10)
        w = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() * rnd.uniform(0.4, 1.2)
        holder.rotation_mode = "QUATERNION"
        for f in range(n + 1):
            u = max(0.0, (f - fb) / FPS)
            holder.location = mid + v * u
            holder.rotation_quaternion = Quaternion(w.normalized(), w.length * u)
            holder.keyframe_insert("location", frame=f)
            holder.keyframe_insert("rotation_quaternion", frame=f)
    for j in range(18):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        r = rnd.uniform(6, 15)
        puffs.emit(pcol, fire, f"flash-{j:02d}", fb, range(fb, n + 1),
                   lambda age, d=d, r=r: centre + d * r * (1 - math.exp(-age / 0.15)),
                   lambda age, r=r: 2.5 + r * 0.6 * (1 - math.exp(-age / 0.12)),
                   lambda age: min(1.0, 0.8 + age / 0.03) * max(0.0, 1.0 - age / 0.9),
                   lambda age: min(0.7, age / 0.6), lambda age: max(0.0, 1.0 - age / 0.5))
    for j in range(10):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        puffs.emit(pcol, smoke, f"cloud-{j:02d}", fb + 3, range(fb + 3, n + 1),
                   lambda age, d=d: centre + d * 12.0 * (1 - math.exp(-age / 0.6)),
                   lambda age: 4.0 + 5.0 * math.sqrt(min(age, 2) / 2),
                   lambda age: min(1.0, age / 0.2) * max(0.0, 0.5 * (1 - age / 2.5)), lambda age: 0.6, None)


def camera_high(variant, cam, n):
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - CUT_HIGH) / (DURATION["success"] - CUT_HIGH))   # (one span for all: each its own parted them from 2.6 s)
        loc = CAM[0] + Vector((4.0, 3.0, 1.5)) * u
        aim = CAM[1] + Vector((6.0, 0.0, 2.5)) * smooth((t - IGNITE) / 2.0)
        lens = CAM[2] - (6 * smooth((t - BREAK) / 1.0) if variant == "failure" else 0)
        cam.location = loc
        cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    for owner in (cam, cam.data):
        for fc in puffs._fcurves(owner):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def build(variant, shot):
    n = int(round(DURATION[variant] * FPS))
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n
    if shot == "ground":
        launch_clip.VOLUME_RANGE = (25.0, 140.0)
        return build_ground(variant, n)
    launch_clip.VOLUME_RANGE = (1.0, 300.0)
    return build_high(variant, n)


def sidecar(variant):
    cues = [dict(at=0.0, sound="rocket-roar", loop=True, until=BURNOUT, fade=0.25), dict(at=0.3, sound="radio-max-q"),
            dict(at=SEPARATE, sound="decoupler")]
    if variant != "failure":
        cues.append(dict(at=IGNITE, sound="rocket-roar", loop=True, until=DURATION[variant], fade=0.6))
        if getattr(saturn1, "KIND", None) != "1b-lpm":   # (lunar-orbit Gemini's stack lets nothing go there; Apollo's stand-in has no kind)
            cues.append(dict(at=TOWER, sound="decoupler"))
    if variant == "success":
        cues.append(dict(at=REVEAL["success"] + 0.05, sound="radio-staging"))
    if variant == "glitch":
        cues.append(dict(at=REVEAL["glitch"] + 0.05, sound="radio-trajectory-low"))
    if variant == "failure":
        cues.append(dict(at=REVEAL["failure"] + 0.05, sound="radio-tumbling"))
        cues.append(dict(at=BREAK, sound="explosion-debris"))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=DURATION[variant], revealAt=REVEAL[variant], cues=cues)


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in DURATION:
        p = CLIPS / f"{CLIP}-{v}.json"
        p.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8")
        print("wrote", p)


def render_range(variant, first, last):
    n = int(round(DURATION[variant] * FPS))
    first = 0 if first is None else first
    last = n if last is None else last
    cut = int(round(CUT_HIGH * FPS))
    for shot, lo, hi in (("ground", first, min(last, cut - 1)), ("high", max(first, cut), last)):
        if lo > hi:
            continue
        build(variant, shot)
        launch_clip.render_frames(variant, lo, hi, clip=CLIP)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--sidecars" in argv:
        write_sidecars()
        return
    variant = argv[0] if argv else "success"
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        build(variant, "ground" if t < CUT_HIGH else "high")
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / CLIP / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        render_range(variant, *(nums + [None, None])[:2])


if __name__ == "__main__":
    main()
