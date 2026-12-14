"""The Soyuz descent module coming home, shared by every Soyuz mission (`soyuz-reentry`,
`soyuz-descent-and-splashdown`), three variants each, as frames. (shots/zond-5.md, steps 10-11)
- re-entry: biosat_return's, with the descent module (heat shield first) in place of Biosatellite's
  re-entry vehicle: the glow and the plasma trail. Glitch: oscillation, damped. Failure: it breaks up.
- descent and splashdown: high, the drogue, then the big orange-and-white main filling over the module;
  low by the water, the splash, and it floats. Glitch: the main fills only part way, a harder splash.
  Failure: the main streams and never opens; it hits the sea and sinks.

    blender -b --python assets-raw/3d/scripts/soyuz_<reentry|splash>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/soyuz_return.py -- --sidecars
"""
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biosat_return  # noqa: E402
import common  # noqa: E402
import launch_clip  # noqa: E402
import puffs  # noqa: E402
import real_chute  # noqa: E402
import recovery  # noqa: E402
import soyuz  # noqa: E402
import style_tests  # noqa: E402

FPS = 30
CLIPS = biosat_return.CLIPS
smooth = launch_clip.smooth


def descent_module(col):
    """The descent module alone, wrapped as biosat_return's `rv`: heat shield toward the empty's +Z
    (its leading face about 1.4 m out), the body behind. Ours, never the 7K-OK's model: every Soyuz shares these clips."""
    import craft_models
    on, craft_models.SOYUZ7K_ON = craft_models.SOYUZ7K_ON, False
    try:
        root, dm, sm, om = soyuz.build(col, "ok")
    finally:
        craft_models.SOYUZ7K_ON = on
    for o in [sm] + list(sm.children_recursive) + ([om] + list(om.children_recursive) if om else []):
        bpy.data.objects.remove(o, do_unlink=True)
    rv = common.empty("soyuz-rv", col)
    dm.parent = rv
    dm.matrix_parent_inverse = Matrix()
    dm.location = (0, 0, 1.3)
    dm.rotation_euler = (math.pi, 0, 0)
    bpy.data.objects.remove(root, do_unlink=True)
    return rv, dm


# --- re-entry ------------------------------------------------------------------------------------

def build_reentry(variant, n):
    old_build = biosat_return.biosat.build

    def dm_only(col, name="biosat"):
        rv, dm = descent_module(col)
        return rv, rv

    def shell(col, rv, mat):
        prof = [(0.0, -0.17), (0.6, -0.14), (1.0, -0.07), (1.17, 0.03), (1.15, 0.32)]
        common.mesh_object("sheath", common.lathe(prof, 64), col, mat, bpy.data.objects["soyuz-dm"], smooth_angle=60)

    old = biosat_return.SHEATH, biosat_return.FRONT
    biosat_return.biosat.build = dm_only
    biosat_return.SHEATH, biosat_return.FRONT = shell, 0.95
    try:
        biosat_return.build_reentry(variant, n)
    finally:
        biosat_return.biosat.build = old_build
        biosat_return.SHEATH, biosat_return.FRONT = old
    cam = bpy.context.scene.camera
    for fc in puffs._fcurves(cam):
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                kp.co.y *= 1.7


# --- descent and splashdown -----------------------------------------------------------------------

SP_D = {"success": 6.4, "glitch": 6.4, "failure": 6.4}
SP_R = {"success": 2.4, "glitch": 3.4, "failure": 2.6}
SPLASH = {"success": 4.433, "glitch": 4.733, "failure": 3.633}
CUT = {"success": 3.2, "glitch": 3.7, "failure": 3.0}
DROGUE, MAIN, FILLED = 0.3, 1.9, 2.6       # the main from 0.5 s before the first reveal (2.4 s): the variants part there
OPEN = DROGUE                # the main out at the release cue when there is no drogue (user, 2026-12-14)
MAIN_R = 11.0
HIGH_Z = 900.0


def _speed(variant, t):
    if t < DROGUE:
        return 90.0
    if t < MAIN:
        return 60.0 - 30.0 * smooth((t - DROGUE) / 0.5)
    if variant == "failure":
        return 32.0
    if variant == "glitch":
        return 30.0 - 18.0 * smooth((t - MAIN) / 1.6)          # part-filled: 12 m/s at the water
    return 30.0 - 23.0 * smooth((t - MAIN) / 1.0)              # 7 m/s under the full canopy


def _fall(variant, t, z0=HIGH_Z):
    z, tt, step = z0, 0.0, 1 / 120
    while tt < t:
        z -= _speed(variant, tt) * step
        tt += step
    return z


def _fill(variant, t, f):
    """The main's (fill, length): streaming at MAIN, filled by FILLED; part way in the glitch, never in the failure.
    Without the drogue (recovery.DROGUE off) it comes out at the cue (OPEN) and fills half way alike in every variant
    until MAIN, where they part (user, 2026-12-14: the release sound matched the drogue)."""
    if not recovery.DROGUE:
        if t < OPEN:
            return 0.0, 0.0
        shared = 0.1 + 0.45 * smooth((t - OPEN) / 1.2)
        if t < MAIN:
            return shared, 1.0
        if variant == "failure":
            return 0.1 + 0.45 * (1 - smooth((t - MAIN) / 0.4)) + 0.04 * math.sin(f * 1.7), 1.0
        if variant == "glitch":
            return shared + 0.06 * math.sin(f * 0.9) * smooth((t - MAIN) / 0.5), 1.0
        return shared + 0.45 * smooth((t - MAIN) / (FILLED - MAIN)), 1.0
    if t < MAIN:
        return 0.0, 0.0
    if variant == "failure":
        return 0.1 + 0.04 * math.sin(f * 1.7), 1.0
    top = 0.55 if variant == "glitch" else 1.0
    fill = 0.1 + (top - 0.1) * smooth((t - MAIN) / (FILLED - MAIN))
    if variant == "glitch":
        fill += 0.06 * math.sin(f * 0.9) * smooth((t - FILLED) / 0.5)        # the reefing hung up: it breathes
    return fill, 1.0


def build_splash(variant, n, shot):
    biosat_return.fresh()
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (1.0, 2000.0)
    col = common.collection("recovery")
    recovery.ocean(col)
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    rv, dm = descent_module(common.collection("ship"))
    rv.rotation_mode = "QUATERNION"
    drogue_root, drogue = recovery.parachute(col, "drogue", 2.0)
    main_root, main, sim = recovery.cloth_canopy(col, "main", MAIN_R)      # cloth (the rigid dome looked like a toy: user)
    cam = style_tests.camera(location=(30.0, -60.0, HIGH_Z), target=(0, 0, HIGH_Z), lens=30)
    cam.data.clip_end = 40000
    pcol = common.collection("puffs")
    sea_shift = _fall(variant, SPLASH[variant]) - 0.4 if shot == "low" else 0.0       # the sea at z = 0, the splash on time
    fs = int(round(SPLASH[variant] * FPS))
    for f in range(n + 1):
        t = f / FPS
        z = _fall(variant, t) - sea_shift
        afloat = shot == "low" and f >= fs
        sway = math.radians(8) * math.sin(t * 1.9)
        if afloat:
            u = t - SPLASH[variant]
            if variant == "failure":
                z = -0.4 - 2.2 * u                                          # holed: it goes down
            else:
                hard = 1.6 if variant == "glitch" else 1.0
                z = -0.6 * hard * math.exp(-u * 1.4) * math.cos(u * 4.0) + 0.05 * math.sin(u * 1.6) - 0.5
            sway = math.radians(12) * math.exp(-u * 0.8) * math.sin(u * 3.0) + math.radians(14) * smooth(u / 1.5)  # it settles leaning
        # body up, heat shield down: the module's nose (its +Z) up; the rv flips it, so turn the rv over
        m = Matrix.Translation((0, 0, z)) @ Quaternion(Vector((1, 0.3, 0)).normalized(), sway).to_matrix().to_4x4() \
            @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Translation((0, 0, -1.3))
        rv.matrix_world = m
        rv.keyframe_insert("location", frame=f)
        rv.keyframe_insert("rotation_quaternion", frame=f)
        top = (m @ Vector((0, 0, 1.3 - soyuz.DM_H - 0.4))).to_3d()
        d_on = recovery.DROGUE and DROGUE <= t < MAIN + 0.25
        dk = smooth((t - DROGUE) / 0.25) * (1 - smooth((t - MAIN) / 0.25))
        drogue_root.location = top
        drogue.scale = (max(dk, 0.01),) * 2 + (1.0,)
        drogue_root.keyframe_insert("location", frame=f)
        drogue.keyframe_insert("scale", frame=f)
        for obj in [drogue_root] + list(drogue_root.children_recursive):
            obj.hide_render = not d_on
            obj.keyframe_insert("hide_render", frame=f)
        fill, length = _fill(variant, t, f)
        on = length > 0
        if afloat:
            u = t - SPLASH[variant]
            if variant == "failure":
                on = False
        slump = smooth((t - SPLASH[variant]) / 1.4) if afloat and variant != "failure" else 0.0   # it lies down on the sea downwind
        main_root.location = top
        hem = recovery.key_fill(sim, f, fill)                                   # the cloth opens as far as `fill`
        main.scale = (1 - 0.4 * slump, 1 - 0.4 * slump, 1 - 0.7 * slump)
        main.rotation_euler = (0.0, -math.radians(105) * slump, 0.0)          # the dome itself flat on the water
        main.keyframe_insert("rotation_euler", frame=f)
        lines = bpy.data.objects["main-lines"]                                 # the rigging meets the canopy's hem
        lines.scale = (hem * (1 - 0.6 * slump), hem * (1 - 0.6 * slump), 1.0)
        lines.keyframe_insert("scale", frame=f)
        main_root.scale = (1.0, 1.0, 1.0 - 0.5 * slump)
        tilt = Vector((math.sin(math.radians(105) * slump), 0.0, math.cos(math.radians(105) * slump)))
        main_root.rotation_euler = Vector((0, 0, 1)).rotation_difference(tilt).to_euler()
        main_root.keyframe_insert("scale", frame=f)
        main_root.keyframe_insert("location", frame=f)
        main_root.keyframe_insert("rotation_euler", frame=f)
        main.keyframe_insert("scale", frame=f)
        for obj in [main_root] + list(main_root.children_recursive):
            obj.hide_render = not on
            obj.keyframe_insert("hide_render", frame=f)
    if shot == "low" and variant != "failure":
        real_chute.ground(sim, SPLASH[variant], 0.0)                          # (the cloth lies down on the sea)
    if shot == "low":
        spray = puffs.material("puff-spray", density=4.0, white=(0.95, 0.97, 1.0))
        rnd = random.Random(5)
        big = {"success": 1.0, "glitch": 1.3, "failure": 1.7}[variant]
        for j in range(40):
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.4, 2.2))).normalized()
            v = rnd.uniform(5.0, 11.0) * big
            puffs.emit(pcol, spray, f"splash-{j}", fs, range(fs, n + 1),
                       lambda age, d=d, v=v: Vector((d.x * 1.3, d.y * 1.3, 0.2)) + Vector((d.x * v * 0.5, d.y * v * 0.5, d.z * v)) * age
                       + Vector((0, 0, -4.9 * age * age)),
                       lambda age: (0.25 + 0.7 * math.sqrt(min(age, 1.0))) * big,
                       lambda age: min(1.0, age / 0.03) * max(0.0, 0.55 * (1 - age / 1.1)))
    for f in range(n + 1):
        t = f / FPS
        sc.frame_set(f)
        at = rv.matrix_world.translation.copy()
        if shot == "high":
            loc = Vector((30.0, -60.0, _fall(variant, t) + 36.0))      # down past the horizon (the sea's edge out of frame)
            aim = at + Vector((0, 0, 10.0 * smooth((t - MAIN) / 0.8)))
        else:
            loc = Vector((22.0, -50.0, 5.0))
            aim = Vector((0.0, 0.0, max(at.z, 0.0) * 0.5 + 4.0))
        cam.location = loc
        cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    recovery.preroll(n)                                                         # the cloth's cache, every frame
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.4


def splash_sidecar(v):
    cues = [dict(at=DROGUE, sound="decoupler")]
    cues.append(dict(at=SP_R[v] + 0.05, sound={"success": "radio-main-good", "glitch": "radio-chute-partial",
                                               "failure": "radio-main-chute-failed"}[v]))
    cues.append(dict(at=SPLASH[v], sound="splash"))
    if v == "failure":
        cues.append(dict(at=SPLASH[v] + 1.2, sound="radio-capsule-sinking"))
    return dict(duration=SP_D[v], revealAt=SP_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- entry ---------------------------------------------------------------------------------------

CLIPS_OF = {"reentry": ("soyuz-reentry", biosat_return.RE_DURATION, biosat_return.reentry_sidecar),
            "splash": ("soyuz-descent-and-splashdown", SP_D, splash_sidecar)}


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for which, (clip, d, sidecar) in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip, durations, _ = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(durations[variant] * FPS))
    shots = [("one", 0)] if which == "reentry" else [("high", 0), ("low", int(round(CUT[variant] * FPS)))]

    def build(shot):
        sc.frame_start, sc.frame_end = 0, n
        if which == "reentry":
            build_reentry(variant, n)
        else:
            build_splash(variant, n, shot)
        sc.frame_start, sc.frame_end = 0, n

    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        build([s for s, f0 in shots if f0 <= int(round(t * FPS))][-1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
        return
    nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
    first, last = (nums + [0, n])[:2] if nums else (0, n)
    if len(nums) == 1:
        last = n
    for i, (shot, f0) in enumerate(shots):
        f1 = shots[i + 1][1] - 1 if i + 1 < len(shots) else n
        lo, hi = max(first, f0), min(last, f1)
        if lo <= hi:
            build(shot)
            launch_clip.render_frames(variant, lo, hi, clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
