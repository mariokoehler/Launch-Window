"""Explorer 1's countdown (`explorer-1-countdown`), three variants, as frames.

    blender -b --python assets-raw/3d/scripts/countdown_clip.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/countdown_clip.py -- --sidecars

The story (shots/explorer-1.md, step 2): no clock on screen (the console and the call-outs carry the count);
the last minutes are told by what the rocket does. Three shots, cut:
1. the tub on top, close: two electric motors spin the upper stages up before lift-off (to 550 rpm,
   JPL's account), the dark panel turning, then blurring;
2. the oxygen tank, frosted, venting harder;
3. wide, the launch clip's own opening framing, so the cut to the launch is a straight cut.
- glitch (a hold): back on the tub, the spin winds down to a stop; everything waits, the vent
  still pluming; the spin starts again, and the wide shot.
- failure: in the wide shot, the engine lights early on the stand: it sputters, a puff of cloud
  round the stand, and a hard start blows the tail out: the pad explosion (`break_up`).
Sidecars (length, reveal, cues) are written by `--sidecars` to assets-raw/3d/clips/.
"""
import json
import math
import os
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import exhaust  # noqa: E402
import juno1  # noqa: E402
import launch_clip  # noqa: E402
import launch_prep_clip  # noqa: E402
import pad_fx  # noqa: E402
import puffs  # noqa: E402
import style_tests  # noqa: E402

CLIP = os.environ.get("LW_CLIP", "explorer-1-countdown")      # another Juno mission's: juno2_*.py
CLIPS = launch_prep_clip.CLIPS
FPS = 30
DURATION = {"success": 7.0, "glitch": 7.8, "failure": 7.6}
REVEAL = {"success": 5.0, "glitch": 3.9, "failure": 5.15}
SPIN_FROM = 0.4        # the motors start
HOLD = (3.4, 4.6, 5.2)  # the glitch: the spin winds down from, is still at, starts again at
EARLY = 5.0            # the failure: the engine lights on the stand
HARD = 5.45            # and the hard start blows the tail out

launch_clip.VOLUME_RANGE = (2.0, 100.0)

# Shots: (start, (location, aim, lens) at its start, the same at its end).
TUB = ((Vector((-8.0, -12.0, 14.5)), Vector((0.0, 0.0, 20.4)), 52.0),
       (Vector((-7.2, -12.5, 15.2)), Vector((0.0, 0.0, 20.5)), 60.0))
VENT = ((Vector((-3.5, -11.0, 8.0)), Vector((-1.4, 0.0, 9.3)), 35.0),
        (Vector((-4.3, -11.3, 8.7)), Vector((-1.4, 0.0, 9.4)), 37.0))
WIDE = ((launch_clip.CAM_AT.copy(), launch_clip.CAM_AIM.copy(), 55.0),
        (launch_clip.CAM_AT.copy(), launch_clip.CAM_AIM.copy(), 55.0))
SHOTS = {
    "success": [(0.0, TUB), (2.6, VENT), (4.6, WIDE)],
    "glitch": [(0.0, TUB), (2.6, VENT), (3.4, TUB), (5.8, WIDE)],
    "failure": [(0.0, TUB), (2.6, VENT), (4.6, WIDE)],
}


def smooth(x):
    return launch_clip.smooth(x)


def spin_rate(variant, t):
    """The tub's spin, revolutions a second."""
    up = juno1.SPIN_PAD * smooth((t - SPIN_FROM) / 3.2)
    if variant != "glitch" or t < HOLD[0]:
        return up
    at_hold = juno1.SPIN_PAD * smooth((HOLD[0] - SPIN_FROM) / 3.2)
    if t < HOLD[1]:
        return at_hold * (1 - smooth((t - HOLD[0]) / (HOLD[1] - HOLD[0])))
    if t < HOLD[2]:
        return 0.0
    return juno1.SPIN_PAD * smooth((t - HOLD[2]) / 2.0)


def camera(cam, variant, n):
    shots = SHOTS[variant]
    for f in range(n + 1):
        t = f / FPS
        i = max(k for k, (t0, _) in enumerate(shots) if t0 <= t + 1e-6)
        t0, (a, b) = shots[i]
        t1 = shots[i + 1][0] if i + 1 < len(shots) else DURATION[variant]
        u = smooth((t - t0) / max(t1 - t0, 1e-3))
        loc = a[0].lerp(b[0], u)
        aim = a[1].lerp(b[1], u)
        cam.location = loc
        cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = a[2] + (b[2] - a[2]) * u
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    # Cuts: hold each frame's camera (no blur smeared across a cut into the next shot).
    for owner in (cam, cam.data):
        for fc in puffs._fcurves(owner):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def build(variant):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    root, lamps = style_tests.build_scene()
    lift = root.location.z
    style_tests.look_clean()
    old_vent = bpy.data.objects.get("lox-vent")
    if old_vent:
        bpy.data.objects.remove(old_vent, do_unlink=True)
    cam = style_tests.camera()
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(DURATION[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    camera(cam, variant, n)
    juno1.spin(bpy.data.objects["juno1-upper"], n, lambda t: spin_rate(variant, t))

    rest = root.matrix_world.copy()
    pcol = common.collection("puffs")
    vapour = pad_fx.vapour_material()
    blown = (lambda t: t >= HARD) if variant == "failure" else (lambda t: False)
    top = juno1.LOX_TANK[1]
    pad_fx.skin_vapour(rest, pcol, vapour, n, lambda t: None if blown(t) else top, WIDE[0][0])
    pad_fx.skin_vapour(rest, pcol, vapour, n, lambda t: None if blown(t) else top, VENT[0][0],
                       seed=22, name="skin-near")
    pad_fx.vent(rest, pcol, vapour, n,
                lambda t: 0.0 if blown(t) else 1.0 + 0.35 * smooth((t - 2.6) / 1.5))   # heavier

    if variant == "failure":
        early_start(root, rest, lift, pcol, n)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    return root


def early_start(root, rest, lift, pcol, n):
    """The engine lights on the stand before its time: sputters, a puff of cloud round the stand,
    then a hard start blows the tail out."""
    col = common.collection("exhaust")
    nozzle = bpy.data.objects["juno1-nozzle"]
    exit_ = common.empty("juno1-nozzle-exit", col, nozzle.parent, (0, 0, juno1.z(juno1.NOZZLE_Y)))
    outer, core = exhaust.flame(exit_, col, nozzle_r=juno1.r(21), length=5.0)
    light = bpy.data.lights.new("early-light", "POINT")
    light.color = (1.0, 0.45, 0.15)
    light.volume_factor = 0.2
    lo = bpy.data.objects.new("early-light", light)
    col.objects.link(lo)
    lo.location = rest @ Vector((0, 0, -0.5))
    rnd = random.Random(9)
    fe, fh = int(round(EARLY * FPS)), int(round(HARD * FPS))
    for f in range(n + 1):
        on = fe <= f < fh
        k = rnd.uniform(0.15, 1.0) if on else 0.0
        exit_.scale = (1.0, 1.0, max(k, 0.001))
        exit_.keyframe_insert("scale", frame=f)
        for o in (outer, core):
            o.hide_render = not on
            o.keyframe_insert("hide_render", frame=f)
        light.energy = 45000 * k
        light.keyframe_insert("energy", frame=f)
    steam = puffs.material("puff-steam", density=5.0)
    across = Vector((0.93, -0.36, 0))
    for f in range(fe, fh + 6):
        for side in (1, -1):
            d = (across * side + Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 0.1))).normalized()
            puffs.emit(pcol, steam, f"early-{f:03d}-{side}", f, range(f, n + 1),
                       lambda age, d=d: Vector((0, 0, 0.8)) + d * (6.0 * (1 - math.exp(-age / 0.5))) + Vector((0, 0, 0.6 * age)),
                       lambda age: 0.5 + 1.6 * math.sqrt(min(age, 2.0) / 2.0),
                       lambda age: min(1.0, age / 0.06) * max(0.0, 0.8 * (1 - age / 2.4)))
    smoke = puffs.material("puff-smoke", density=3.0, white=(0.55, 0.52, 0.48), dark=(0.05, 0.045, 0.04))
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.3, 0.03))
    launch_clip.break_up(launch_prep_clip.Standing(n), root, lift, col, pcol, smoke, fire, n,
                         fb=fh, rise=0.9, blast_y=1250)


# --- sidecars and rendering ------------------------------------------------------------------

def sidecar(variant):
    cues = [dict(at=0.0, sound="vent", loop=True), dict(at=0.15, sound="radio-guidance-internal"),
            dict(at=SPIN_FROM, sound="servo")]
    if variant == "glitch":
        cues.append(dict(at=REVEAL["glitch"] + 0.05, sound="radio-countdown-hold"))
        cues.append(dict(at=HOLD[2], sound="servo"))
    if variant == "failure":
        cues.append(dict(at=HARD, sound="explosion-debris"))
        cues.append(dict(at=HARD + 0.15, sound="radio-cutoff"))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=DURATION[variant], revealAt=REVEAL[variant], cues=cues)


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in DURATION:
        path = CLIPS / f"{CLIP}-{v}.json"
        path.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8")
        print("wrote", path)



def camera_shared(cam, variant, n):
    """`camera`, but a shot the variant shares with the success (the same start and framing) drifts over the
    success's length of it, whatever comes after: the variants' frames stay identical until a variant cuts
    away (a glitch cutting early otherwise hurried the shared shot's drift, forking it seconds before its reveal)."""
    ok = SHOTS["success"]
    ends = {}
    for i, (t0, poses) in enumerate(ok):
        ends[(t0, id(poses))] = ok[i + 1][0] if i + 1 < len(ok) else DURATION["success"]
    shots = SHOTS[variant]
    for f in range(n + 1):
        t = f / FPS
        i = max(k for k, (t0, _) in enumerate(shots) if t0 <= t + 1e-6)
        t0, (a, b) = shots[i]
        t1 = ends.get((t0, id(shots[i][1])), shots[i + 1][0] if i + 1 < len(shots) else DURATION[variant])
        u = smooth((t - t0) / max(t1 - t0, 1e-3))
        loc = a[0].lerp(b[0], u)
        aim = a[1].lerp(b[1], u)
        cam.location = loc
        cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = a[2] + (b[2] - a[2]) * u
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    for owner in (cam, cam.data):
        for fc in puffs._fcurves(owner):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--sidecars" in argv:
        write_sidecars()
        sys.exit(0)
    variant = argv[0] if argv else "success"
    build(variant)
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / "countdown" / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=CLIP)
