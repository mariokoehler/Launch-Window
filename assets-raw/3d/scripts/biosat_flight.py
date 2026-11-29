"""Biosatellite's ascent and deployment on the Delta (`biosatellite-ascent`, `biosatellite-deployment`),
three variants each, as frames.

    blender -b --python assets-raw/3d/scripts/biosat_<ascent|deploy>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/biosat_flight.py -- --sidecars

Ascent (shots/biosatellite.md): GROUND, long lens: the Delta high in the blue, its trail curving
down (the Castors long gone); cut, HIGH UP at the Thor's cut-off: the main engine dies, the Thor drops
away, the second stage lights; the fairing's two halves spring off and Biosatellite shows on top.
- glitch: one fairing half hangs on a moment, then goes, tumbling past close.
- failure: the stages don't part: the second stage lights into the Thor's top, and it breaks apart.
Deployment: in orbit over the Earth, springs push Biosatellite off the second stage, which backs away
on a thruster puff; the camera pulls back.
- glitch: it hangs on; a second try frees it, turning slowly.
- failure: the stage's thrusters fire the wrong way and push it back into Biosatellite: a knock, and
  it tumbles off.
Both high scenes are in a frame that moves with the second stage: no gravity, only relative motion.
"""
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ascent_clip  # noqa: E402
import biosat  # noqa: E402
import common  # noqa: E402
import delta  # noqa: E402
import delta_fx  # noqa: E402
import earth  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import lc17  # noqa: E402
import puffs  # noqa: E402
import space_fx  # noqa: E402
import sputnik_ascent  # noqa: E402
import style_tests  # noqa: E402

FPS = 30
CLIPS = ascent_clip.CLIPS
ASCENT = "biosatellite-ascent"
DEPLOY = "biosatellite-deployment"
SUN = Vector((0.35, -0.6, 0.72))


def smooth(x):
    return launch_clip.smooth(x)


def payload(col, parent):
    root, rv = biosat.build(col)
    root.parent = parent
    return root


def mount(build_payload=True):
    """The Delta in space: no Castors, no frost; Biosatellite on top."""
    root = delta.build(common.collection("delta"))
    for k in range(3):
        c = bpy.data.objects[f"delta-castor{k}"]
        for o in [c] + list(c.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    for socket, (bottom, top) in delta.lox_levels():
        socket.default_value = bottom - 1.0
    sat = payload(common.collection("payload"), bpy.data.objects["delta-payload"]) if build_payload else None
    return root, sat


# --- ascent -------------------------------------------------------------------------------------

A_DURATION = {"success": 6.8, "glitch": 7.0, "failure": 7.0}
A_REVEAL = {"success": 5.3, "glitch": 5.4, "failure": 4.4}
CUT_HIGH = 2.6
MECO = 3.45
STAGE = 3.7              # the variants part here
LIGHT = 4.05
FAIR = 4.7
HANG = 0.7
BREAK = 4.3
ELEVATION = math.radians(22)
AXIS = Vector((math.cos(ELEVATION), 0.0, math.sin(ELEVATION)))
A_CAM = (Vector((-6.0, -34.0, 6.0)), Vector((4.0, 0.0, 1.5)), 30.0)


def build_ground(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    lc17.build(common.collection("lc17"))
    root, _ = mount(build_payload=False)
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    cam = style_tests.camera(location=tuple(ascent_clip.GROUND_CAM), target=tuple(ascent_clip.path(0)), lens=650)
    cam.data.clip_end = 30000
    col = common.collection("exhaust")
    main, _ = delta_fx.flames(col, castors=False)
    for e in main:
        e.scale = (1.5, 1.5, 1.4)
    for f in range(n + 1):
        t = f / FPS
        at = ascent_clip.path(t)
        root.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(ascent_clip.pitch(t), 4, "Y")
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        lag = ascent_clip.path(max(0.0, t - 0.15)) + Vector((0, 0, 12))
        cam.rotation_euler = (lag - ascent_clip.GROUND_CAM).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("rotation_euler", frame=f)
    ascent_clip.trail(col, n)
    bpy.context.scene.render.use_motion_blur = True
    return cam


def build_high(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    root, sat = mount()
    cam = style_tests.camera(location=tuple(A_CAM[0]), target=tuple(A_CAM[1]), lens=A_CAM[2])
    sc = bpy.context.scene
    earth.build(common.collection("orbit"), SUN, altitude=1.2e5, clouds=0.75, over=(27.0, -70.0))
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    rest = Matrix.Translation(-AXIS * delta.STAGE2[0]) @ sputnik_ascent.upright(AXIS)
    root.matrix_world = rest
    bpy.context.view_layer.update()
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    thor = bpy.data.objects["delta-thor"]
    s2 = bpy.data.objects["delta-stage2"]
    halves = [bpy.data.objects["delta-fairing-a"], bpy.data.objects["delta-fairing-b"]]
    main, _ = delta_fx.flames(excol, castors=False)
    for f in range(n + 1):
        t = f / FPS
        k = 1.0 if t < MECO - 0.12 else max(0.0, (MECO - t) / 0.12)
        for e in main:
            e.scale = (2.4, 2.4, max(k, 0.001))
            e.keyframe_insert("scale", frame=f)
            for c in e.children:
                c.hide_render = k < 0.01
                c.keyframe_insert("hide_render", frame=f)
    s2_noz = bpy.data.objects["delta-stage2-chamber"]
    ex2 = common.empty("s2-exit", excol, s2_noz, (0, 0, 0))
    exhaust.flame(ex2, excol, nozzle_r=0.35, length=6.0, name="s2-flame")
    fb = int(round(BREAK * FPS))
    for f in range(n + 1):
        t = f / FPS
        v = 0.0 if t < LIGHT else min(1.0, (t - LIGHT) / 0.2) * (1 + 0.04 * math.sin(f * 2.1))
        if variant == "failure" and f >= fb:
            v = 0.0
        ex2.scale = (2.0, 2.0, max(v, 0.001))
        ex2.keyframe_insert("scale", frame=f)
        for c in ex2.children:
            c.hide_render = v < 0.01
            c.keyframe_insert("hide_render", frame=f)
    thor.rotation_mode = s2.rotation_mode = "QUATERNION"
    tumble = Vector((0.3, 1.0, 0.2)).normalized()
    for f in range(n + 1):
        t = f / FPS
        u = max(0.0, t - STAGE)
        if variant == "failure":
            u = min(u, 0.15)
        thor.matrix_basis = Matrix.Translation((0, 0, -0.5 * 4.0 * u * u - 1.2 * u)) @ Matrix.Rotation(math.radians(5) * u, 4, tumble)
        thor.keyframe_insert("location", frame=f)
        thor.keyframe_insert("rotation_quaternion", frame=f)
        w = max(0.0, t - LIGHT)
        s2.matrix_basis = Matrix.Translation((0, 0, 0.5 * 8.0 * w * w if variant != "failure" else 0.0))
        s2.keyframe_insert("location", frame=f)
        s2.keyframe_insert("rotation_quaternion", frame=f)
    for k, h in enumerate(halves):
        h.rotation_mode = "QUATERNION"
        side = Vector((1.0, 0.0, 0.0)) if k == 0 else Vector((-1.0, 0.0, 0.0))
        start = FAIR + (HANG if variant == "glitch" and k == 1 else 0.0)
        hinge = Vector((side.x * 0.83, 0.0, delta.FAIRING[0]))
        for f in range(n + 1):
            u = max(0.0, f / FPS - start)
            if variant == "failure":
                u = 0.0
            ang = math.radians(45) * smooth(u / 0.5) + math.radians(60) * max(0.0, u - 0.5)
            m = Matrix.Translation(side * 2.2 * u + Vector((0, 0, -1.5 * u * u))) @ Matrix.Translation(hinge) \
                @ Matrix.Rotation(ang * (1 if k == 0 else -1), 4, "Y") @ Matrix.Translation(-hinge)
            h.matrix_basis = m
            h.keyframe_insert("location", frame=f)
            h.keyframe_insert("rotation_quaternion", frame=f)
    space_fx.gas(pcol, "stage-gas", rest @ Vector((0, 0, delta.STAGE2[0] - 0.3)), int(round(STAGE * FPS)), n, count=10,
                 reach=3.0, size=0.6, opacity=0.35)
    if variant == "failure":
        meshes = [o for o in root.children_recursive if o.type == "MESH"]
        groups = {"thor": [o for o in meshes if o.name.startswith("delta-thor") or "chamber-main" in o.name or "vernier" in o.name],
                  "stage2": [o for o in meshes if o.name.startswith("delta-stage2")],
                  "nose": [o for o in meshes if o.name.startswith("delta-fairing") or o.name.startswith("biosat")]}
        space_fx.break_apart(groups, rest @ Vector((0, 0, delta.STAGE2[0])), fb, n, excol, pcol, speed=(3.0, 7.0), flash=0.7)
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - CUT_HIGH) / (A_DURATION[variant] - CUT_HIGH))
        loc = A_CAM[0] + Vector((3.0, 2.0, 1.0)) * u
        aim = A_CAM[1] + Vector((4.0, 0.0, 1.6)) * smooth((t - LIGHT) / 2.0)
        cam.location = loc
        cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    for owner in (cam, cam.data):
        for fc in puffs._fcurves(owner):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    sc.render.use_motion_blur = True
    return cam


def ascent_sidecar(variant):
    cues = [dict(at=0.0, sound="rocket-roar", loop=True, until=MECO, fade=0.25), dict(at=0.3, sound="radio-max-q"),
            dict(at=STAGE, sound="decoupler")]
    if variant != "failure":
        cues.append(dict(at=LIGHT, sound="rocket-roar", loop=True, until=A_DURATION[variant], fade=0.6))
        cues.append(dict(at=FAIR, sound="decoupler"))
    if variant == "success":
        cues.append(dict(at=A_REVEAL["success"] + 0.05, sound="radio-staging"))
    if variant == "glitch":
        cues.append(dict(at=A_REVEAL["glitch"] + 0.05, sound="radio-trajectory-low"))
    if variant == "failure":
        cues.append(dict(at=A_REVEAL["failure"] + 0.05, sound="radio-tumbling"))
        cues.append(dict(at=BREAK, sound="explosion-debris"))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=A_DURATION[variant], revealAt=A_REVEAL[variant], cues=cues)


# --- deployment ---------------------------------------------------------------------------------

D_DURATION = {"success": 6.4, "glitch": 7.0, "failure": 7.0}
D_REVEAL = {"success": 2.8, "glitch": 3.2, "failure": 3.5}
D_BURNOUT = 0.7
PUSH = 2.3                # the variants part here
RETRY = 3.4
HIT = 3.4


def build_deploy(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    sc = bpy.context.scene
    cam = style_tests.camera(location=(1.5, -6.5, 1.8), target=(0.3, 0, 0), lens=30)
    globe = earth.build(common.collection("orbit"), SUN, altitude=3.0e5, clouds=0.75, over=(15.0, -40.0))
    air = bpy.data.objects["earth-atmosphere"]
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    root, sat = mount()
    for o in list(bpy.data.objects):
        if o.name.startswith("delta-thor") or o.name in ("delta-chamber-main",) or o.name.startswith("delta-vernier") \
                or o.name.startswith("delta-fairing"):
            bpy.data.objects.remove(o, do_unlink=True)
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -delta.STAGE2[1]))
    bpy.context.view_layer.update()
    base_g, base_a = globe.matrix_world.copy(), air.matrix_world.copy()
    centre = globe.matrix_world.translation.copy()
    for f in range(n + 1):
        tr = Matrix.Translation(centre) @ Matrix.Rotation(-math.radians(0.065) * f / FPS, 4, "Y") @ Matrix.Translation(-centre)
        for o, b in ((globe, base_g), (air, base_a)):
            o.matrix_world = tr @ b
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    s2_noz = bpy.data.objects["delta-stage2-chamber"]
    ex2 = common.empty("s2-exit", excol, s2_noz, (0, 0, 0))
    exhaust.flame(ex2, excol, nozzle_r=0.35, length=5.0, name="s2-flame")
    for f in range(n + 1):
        t = f / FPS
        k = 1.0 if t < D_BURNOUT - 0.12 else max(0.0, (D_BURNOUT - t) / 0.12)
        ex2.scale = (2.0, 2.0, max(k, 0.001))
        ex2.keyframe_insert("scale", frame=f)
        for c in ex2.children:
            c.hide_render = k < 0.01
            c.keyframe_insert("hide_render", frame=f)
    # the spacecraft pushed off; the stage backs away
    sat.parent = None
    sat.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
    s0 = sat.matrix_world.copy()
    sat.rotation_mode = "QUATERNION"
    root.rotation_mode = "QUATERNION"
    r0 = root.matrix_world.copy()
    tumble = Vector((0.2, 1.0, 0.5)).normalized()
    fh = int(round(HIT * FPS))
    for f in range(n + 1):
        t = f / FPS
        start = RETRY if variant == "glitch" else PUSH
        u = max(0.0, t - start)
        spin = Quaternion(Vector((1, 0, 0)), math.radians(20) * u).to_matrix().to_4x4()
        if variant == "failure" and t >= HIT:
            uh = t - HIT
            x = 0.5 * (HIT - PUSH) + 0.2 * uh
            att = Quaternion(tumble, math.radians(120) * uh).to_matrix().to_4x4()
            sat.matrix_world = Matrix.Translation((x, 0.4 * uh, 0.5 * uh)) @ att @ s0 @ spin
        else:
            sat.matrix_world = Matrix.Translation((0.5 * u, 0, 0)) @ s0 @ spin
        sat.keyframe_insert("location", frame=f)
        sat.keyframe_insert("rotation_quaternion", frame=f)
        b = max(0.0, t - (start + 0.6))
        if variant == "failure":
            back = 0.5 * 0.7 * b * b if t < HIT else 0.5 * 0.7 * max(0.0, HIT - start - 0.6) ** 2 - 0.2 * (t - HIT)
        else:
            back = -0.25 * b
        root.matrix_world = Matrix.Translation((back, 0, 0)) @ r0
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_quaternion", frame=f)
    space_fx.gas(pcol, "springs", Vector((0.1, 0, 0)), int(round((RETRY if variant == "glitch" else PUSH) * FPS)), n)
    if variant == "glitch":
        space_fx.gas(pcol, "springs-first", Vector((0.1, 0, 0)), int(round(PUSH * FPS)), n, count=5, seed=9)
    space_fx.gas(pcol, "thruster", Vector((-1.6, 0.6, 0.6)), int(round((PUSH + 0.6) * FPS)), n, count=6, reach=1.8,
                 along=Vector((1, 0.3, 0.3)) if variant == "failure" else Vector((-0.2, 1, 0.5)), seed=5)
    if variant == "failure":
        space_fx.gas(pcol, "knock", Vector((0.0, 0, 0)), fh, n, count=10, reach=1.2, size=0.35, seed=7, opacity=0.4)
    a = (Vector((1.5, -6.5, 1.8)), Vector((0.3, 0.0, 0.0)), 30.0)
    b = (Vector((0.0, -16.0, 5.0)), Vector((0.0, 0.0, -0.3)), 32.0)
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - 2.0) / (D_DURATION[variant] - 2.0))
        cam.location = a[0].lerp(b[0], u)
        aim = a[1].lerp(b[1], u)
        if variant == "failure" and t > HIT:
            sc.frame_set(f)
            aim = aim.lerp(sat.matrix_world.translation, 0.5 * smooth((t - HIT) / 0.6))
        cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = a[2] + (b[2] - a[2]) * u
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.3
    return cam


def deploy_sidecar(variant):
    cues = [dict(at=0.0, sound="rocket-roar", loop=True, until=D_BURNOUT, fade=0.3), dict(at=0.3, sound="radio-watching"),
            dict(at=PUSH, sound="deploy")]
    if variant == "success":
        cues.append(dict(at=D_REVEAL["success"] + 0.05, sound="radio-payload-separation"))
    if variant == "glitch":
        cues.append(dict(at=D_REVEAL["glitch"] + 0.05, sound="radio-separation-late"))
        cues.append(dict(at=RETRY, sound="deploy"))
    if variant == "failure":
        cues.append(dict(at=HIT, sound="decoupler"))
        cues.append(dict(at=D_REVEAL["failure"] + 0.05, sound="radio-collision"))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=D_DURATION[variant], revealAt=D_REVEAL[variant], cues=cues)


# --- entry --------------------------------------------------------------------------------------

def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in ("success", "glitch", "failure"):
        for name, d in ((ASCENT, ascent_sidecar(v)), (DEPLOY, deploy_sidecar(v))):
            p = CLIPS / f"{name}-{v}.json"
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    clip = ASCENT if which == "ascent" else DEPLOY
    dur = (A_DURATION if which == "ascent" else D_DURATION)[variant]
    n = int(round(dur * FPS))
    sc.frame_start, sc.frame_end = 0, n

    def build_at(f):
        if which == "deploy":
            launch_clip.VOLUME_RANGE = (0.3, 150.0)
            return build_deploy(variant, n)
        if f < int(round(CUT_HIGH * FPS)):
            launch_clip.VOLUME_RANGE = (25.0, 140.0)
            return build_ground(variant, n)
        launch_clip.VOLUME_RANGE = (0.5, 250.0)
        return build_high(variant, n)

    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        build_at(int(round(t * FPS)))
        sc.frame_start, sc.frame_end = 0, n
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
        return
    nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
    first = nums[0] if nums else 0
    last = nums[1] if len(nums) > 1 else n
    cut = int(round(CUT_HIGH * FPS)) if which == "ascent" else 0
    spans = (("a", first, min(last, cut - 1)), ("b", max(first, cut), last)) if which == "ascent" else (("b", first, last),)
    for _, lo, hi in spans:
        if lo > hi:
            continue
        build_at(lo)
        sc.frame_start, sc.frame_end = 0, n
        launch_clip.render_frames(variant, lo, hi, clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
