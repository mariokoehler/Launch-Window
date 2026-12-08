"""Sputnik 1's ascent (`sputnik-1-ascent`), three variants, as frames.

    blender -b --python assets-raw/3d/scripts/sputnik_ascent.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/sputnik_ascent.py -- --sidecars

The story (shots/sputnik-1.md, step 4), two scenes cut together:
1. GROUND, long lens from the steppe: the R-7 small and bright high in the blue, pitching over, its
   trail curving down behind it (Explorer's ground shot, with the R-7);
2. HIGH UP, beside it at the strap-ons' burnout (T+116 s): their flames die, their tops swing out
   off the core and the four fall away behind it in a cross (the "Korolev cross"), the core's
   flame burning on over the Earth.
- glitch: one strap-on hangs on half a second too long and lets go unevenly: it tumbles past close
  to the core, which wobbles and steadies.
- failure: one strap-on's nose stays pinned: it swings out on it, dragging the stack sideways,
  until the stack breaks up.
The high scene is in a frame that moves with the core: no gravity, only relative motion.
"""
import json
import os
import math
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
import puffs  # noqa: E402
import r7  # noqa: E402
import r7_fx  # noqa: E402
import site1  # noqa: E402
import style_tests  # noqa: E402

CLIP = os.environ.get("LW_CLIP", "sputnik-1-ascent")      # another R-7 mission's clip: vostok_pad.py
CLIPS = ascent_clip.CLIPS
FPS = 30
DURATION = {"success": 6.8, "glitch": 7.0, "failure": 7.2}
REVEAL = {"success": 5.3, "glitch": 5.0, "failure": 4.4}
CUT_HIGH = 2.6
SEPARATE = 3.8          # the strap-ons let go (their flames die just before); the variants part here
LATE = 0.5              # the glitch's strap-on, this much later
ODD = 3                 # the glitch's and the failure's strap-on (the camera's side)
BREAK = 5.0             # the failure's stack breaks up
ELEVATION = math.radians(28)
AXIS = Vector((math.cos(ELEVATION), 0.0, math.sin(ELEVATION)))
SUN = Vector((0.3, -0.62, 0.72))
CAM = (Vector((-14.0, -40.0, 4.0)), Vector((-2.0, 0.0, -1.0)), 32.0)


def smooth(x):
    return launch_clip.smooth(x)


def shot_of(f):
    return "ground" if f < int(round(CUT_HIGH * FPS)) else "high"


# --- shot 1: from the ground -------------------------------------------------------------------

def build_ground(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    site1.build(common.collection("site1"))
    root = r7.build(common.collection("r7"))
    for socket, (bottom, top) in r7_fx.frost_levels():
        socket.default_value = bottom - 1.0            # the frost has gone in the climb
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    cam = style_tests.camera(location=tuple(ascent_clip.GROUND_CAM), target=tuple(ascent_clip.path(0)), lens=600)
    cam.data.clip_end = 30000
    for name in ("bk-ground-middle", "bk-ground-background", "bk-scatter"):   # (the steppe's hills: the camera, 6.7 km
        o = bpy.data.objects.get(name)  # out, stands inside one, and looks up into the sky)
        if o is not None:
            o.hide_render = o.hide_viewport = True
    col = common.collection("exhaust")
    exits = r7_fx.flames(col, length=16.0)
    for es in exits.values():
        for e in es:
            e.scale = (1.6, 1.6, 1.0)
    for f in range(n + 1):
        t = f / FPS
        at = ascent_clip.path(t)
        root.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(ascent_clip.pitch(t), 4, "Y")
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        lag = ascent_clip.path(max(0.0, t - 0.15)) + Vector((0, 0, 14))
        cam.rotation_euler = (lag - ascent_clip.GROUND_CAM).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("rotation_euler", frame=f)
    ascent_clip.trail(col, n)
    bpy.context.scene.render.use_motion_blur = True
    return cam


# --- shot 2: high up ---------------------------------------------------------------------------

def upright(axis):
    return Vector((0, 0, 1)).rotation_difference(axis).to_matrix().to_4x4()


def build_high(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    col = common.collection("r7")
    root = r7.build(col)
    for socket, (bottom, top) in r7_fx.frost_levels():
        socket.default_value = bottom - 1.0
    cam = style_tests.camera(location=tuple(CAM[0]), target=tuple(CAM[1]), lens=CAM[2])
    sc = bpy.context.scene
    earth.build(common.collection("orbit"), SUN, altitude=6.0e4, clouds=0.7, over=(10.0, 80.0))          # over the Indian Ocean: the steppe's brown didn't read as the Earth (user)
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    rest = Matrix.Translation(-AXIS * r7.CG) @ upright(AXIS)
    root.matrix_world = rest
    bpy.context.view_layer.update()

    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    exits = r7_fx.flames(excol, length=18.0)
    fs = int(round(SEPARATE * FPS))
    sep = {k: SEPARATE + (LATE if variant == "glitch" and k == ODD else 0.0) for k in range(4)}
    for block, es in exits.items():
        for e in es:
            for f in range(n + 1):
                t = f / FPS
                if block == "core":
                    k = 1.0 + 0.05 * math.sin(f * 2.1)
                else:
                    end = sep[block] - 0.12
                    k = 1.0 if t < end - 0.15 else max(0.0, (end - t) / 0.15)
                e.scale = (2.6, 2.6, max(k, 0.001))
                e.keyframe_insert("scale", frame=f)
                for c in e.children:
                    c.hide_render = k < 0.01
                    c.keyframe_insert("hide_render", frame=f)

    strap = r7.strapons()
    base0 = {k: s.matrix_basis.copy() for k, s in enumerate(strap)}
    rnd = random.Random(12)
    vapour = puffs.material("puff-vapour", density=2.0, noise_scale=1.8)
    fb = int(round(BREAK * FPS))
    for k, s in enumerate(strap):
        a = k * math.pi / 2 + r7.PACKET_YAW
        out = Vector((math.cos(a), math.sin(a), 0.0))
        tangent = Vector((-math.sin(a), math.cos(a), 0.0))
        hinge = Vector((r7.STRAP_AT * math.cos(a) * 0.55, r7.STRAP_AT * math.sin(a) * 0.55, 1.6))
        nose = Vector((r7.NOSE_AT * math.cos(a), r7.NOSE_AT * math.sin(a), r7.STRAP_TOP - 0.3))
        tumble = Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(-1, 1))).normalized()
        s.rotation_mode = "QUATERNION"
        pinned = variant == "failure" and k == ODD
        for f in range(n + 1):
            t = f / FPS
            u = t - sep[k]
            if u <= 0:
                m = base0[k]
            elif pinned:
                # the base swings out round the stuck nose
                ang = math.radians(70) * smooth(u / 1.1)
                m = Matrix.Translation(nose) @ Matrix.Rotation(-ang, 4, tangent) @ Matrix.Translation(-nose) @ base0[k]
            else:
                ang = math.radians(28) * smooth(u / 0.4) + math.radians(55) * max(0.0, u - 0.4)
                back = Vector((0, 0, -0.5 * 16.0 * u * u))
                drift = out * (2.5 * u)
                if variant == "glitch" and k == ODD:
                    drift = out * (0.7 * u) + tangent * (1.2 * u)       # it lets go unevenly, close past the core
                spin = Matrix.Rotation(math.radians(30) * max(0.0, u - 0.4), 4, tumble)
                m = (Matrix.Translation(back + drift) @ Matrix.Translation(hinge) @ Matrix.Rotation(ang, 4, tangent)
                     @ spin @ Matrix.Translation(-hinge) @ base0[k])
            s.matrix_basis = m
            s.keyframe_insert("location", frame=f)
            s.keyframe_insert("rotation_quaternion", frame=f)
        # the oxygen left in its tank vents from the nose as it goes
        f0 = int(round(sep[k] * FPS))
        for f in range(f0, min(n, f0 + 8)):
            bpy.context.scene.frame_set(f)
            at = s.matrix_world @ (base0[k].inverted() @ nose)
            puffs.emit(pcol, vapour, f"sep-vent{k}-{f:03d}", f, range(f, n + 1),
                       lambda age, at=at.copy(): at + Vector((0, 0, 0)) - AXIS * (3.0 * age),
                       lambda age: 0.2 + 0.9 * math.sqrt(min(age, 0.6) / 0.6),
                       lambda age, s_=max(0.0, 1 - (f - f0) / 8): s_ * min(1.0, age / 0.03) * max(0.0, 0.25 * (1 - age / 0.6)))

    # the core: steady, a wobble (glitch), or dragged sideways and broken up (failure)
    root.rotation_mode = "QUATERNION"
    side = Vector((0.0, -1.0, 0.0))
    for f in range(n + 1):
        t = f / FPS
        m = rest
        if variant == "glitch" and t > sep[ODD]:
            u = t - sep[ODD]
            wob = math.radians(3.0) * math.exp(-u / 0.9) * math.sin(2 * math.pi * 1.3 * u)
            m = Matrix.Rotation(wob, 4, Vector((0, 1, 0))) @ rest
        if variant == "failure" and t > SEPARATE:
            u = t - SEPARATE
            yaw = math.radians(16) * smooth(u / 1.4) + math.radians(6) * max(0.0, u - 0.6)
            m = Matrix.Rotation(-yaw, 4, Vector((0, 0, 1))) @ rest
        root.matrix_world = m
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_quaternion", frame=f)
    if variant == "failure":
        space_breakup(root, fb, n, excol, pcol, exits)
    camera_high(variant, cam, n)
    sc.render.use_motion_blur = True
    return cam


def space_breakup(root, fb, n, col, pcol, exits):
    """The stack in pieces high up: no ground to fall to, just pieces flying apart and tumbling, a
    brief flash of burning propellant that thins out fast in the thin air."""
    rnd = random.Random(31)
    bpy.context.scene.frame_set(fb - 1)
    bpy.context.view_layer.update()
    rocket = [o for o in root.children_recursive if o.type == "MESH" and o.name.startswith("r7-")
              and not o.hide_render]                      # (hidden parts stay hidden: ours under the user's model)
    groups = {}
    for o in rocket:
        key = o.name.split("-")[1] if "strapon" in o.name else ("hi" if r7_fx._mid_z(o, root.matrix_world) > 18.2 else "lo")
        groups.setdefault(key, []).append(o)
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.3, 0.03))
    smoke = puffs.material("puff-smoke", density=2.0, white=(0.55, 0.52, 0.48), dark=(0.05, 0.045, 0.04))
    centre = root.matrix_world @ Vector((0, 0, 12.0))
    for key, objs in groups.items():
        holder = common.empty(f"frag-{key}", col)
        mids = [o.matrix_world.translation for o in objs]
        mid = sum(mids, Vector()) / len(mids)
        holder.location = mid
        bpy.context.view_layer.update()
        for o in objs:
            # a copy takes over at the break (the original keeps its motion up to it)
            c = o.copy()
            c.animation_data_clear()
            if any(m.type == "ARMATURE" for m in c.modifiers):   # (Luna 2's tapes: a copy would follow the original's rig,
                c.data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
                c.modifiers.clear()                              # so it takes their shape at the break, fixed)
            col.objects.link(c)
            c.parent = holder
            c.matrix_parent_inverse = holder.matrix_world.inverted()
            c.matrix_world = o.matrix_world.copy()
            for obj, hidden_before in ((c, True), (o, False)):
                for f, hide in ((0, hidden_before), (fb - 1, hidden_before), (fb, not hidden_before)):
                    obj.hide_render = hide
                    obj.keyframe_insert("hide_render", frame=f)
        v = (mid - centre)
        v = (v.normalized() if v.length > 0.1 else Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized()) * rnd.uniform(4, 8)
        w = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() * rnd.uniform(0.6, 1.6)
        holder.rotation_mode = "QUATERNION"
        for f in range(n + 1):
            u = max(0.0, (f - fb) / FPS)
            holder.location = mid + v * u
            holder.rotation_quaternion = Quaternion(w.normalized(), w.length * u)
            holder.keyframe_insert("location", frame=f)
            holder.keyframe_insert("rotation_quaternion", frame=f)
    for block, es in exits.items():
        for e in es:
            for f in range(fb, n + 1):
                e.scale = (2.6, 2.6, 0.001)
                e.keyframe_insert("scale", frame=f)
                for c in e.children:
                    c.hide_render = True
                    c.keyframe_insert("hide_render", frame=f)
    for j in range(16):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        reach = rnd.uniform(5, 12)
        puffs.emit(pcol, fire, f"flash-{j:02d}", fb, range(fb, n + 1),
                   lambda age, d=d, r=reach: centre + d * r * (1 - math.exp(-age / 0.15)),
                   lambda age, r=reach: 2.0 + r * 0.6 * (1 - math.exp(-age / 0.12)),
                   lambda age: min(1.0, 0.8 + age / 0.03) * max(0.0, 1.0 - age / 0.9),
                   lambda age: min(0.7, age / 0.6),
                   lambda age: max(0.0, 1.0 - age / 0.5))
    for j in range(10):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        puffs.emit(pcol, smoke, f"cloud-{j:02d}", fb + 3, range(fb + 3, n + 1),
                   lambda age, d=d: centre + d * 9.0 * (1 - math.exp(-age / 0.6)),
                   lambda age: 3.0 + 4.0 * math.sqrt(min(age, 2) / 2),
                   lambda age: min(1.0, age / 0.2) * max(0.0, 0.5 * (1 - age / 2.5)),
                   lambda age: 0.6, None)


def camera_high(variant, cam, n):
    """Beside and behind the stack; a slow drift; in the failure it widens to keep the pieces."""
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - CUT_HIGH) / (DURATION["success"] - CUT_HIGH))
        loc = CAM[0] + Vector((1.5, 1.0, 0.6)) * u
        aim = CAM[1] + Vector((-3.0, 0.0, -1.0)) * smooth((t - SEPARATE) / 1.5)
        lens = CAM[2]
        if variant == "failure" and t > BREAK:
            lens = CAM[2] - 8 * smooth((t - BREAK) / 1.0)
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


# --- building, sidecars, rendering ------------------------------------------------------------

def build(variant, shot):
    n = int(round(DURATION[variant] * FPS))
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n
    if shot == "ground":
        launch_clip.VOLUME_RANGE = (25.0, 140.0)
        return build_ground(variant, n)
    launch_clip.VOLUME_RANGE = (1.0, 250.0)
    return build_high(variant, n)


def sidecar(variant):
    cues = [dict(at=0.0, sound="rocket-roar", loop=True, until=DURATION[variant] if variant != "failure" else BREAK, fade=0.4),
            dict(at=0.3, sound="radio-max-q"), dict(at=SEPARATE, sound="decoupler")]
    if variant == "success":
        cues.append(dict(at=REVEAL["success"] + 0.05, sound="radio-staging"))
    if variant == "glitch":
        cues.append(dict(at=SEPARATE + LATE, sound="decoupler"))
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


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--sidecars" in argv:
        write_sidecars()
        sys.exit(0)
    variant = argv[0] if argv else "success"
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        build(variant, shot_of(int(round(t * FPS))))
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / "sputnik-ascent" / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        render_range(variant, *(nums + [None, None])[:2])
