"""Pegasus's pad clips on the Saturn I at LC-37 (`pegasus-launch-preparations`, `pegasus-countdown`,
`pegasus-launch`: Pegasus's own, where the game plays Apollo's; `clips/rules.json` points the replayer
at them). Morning daylight; the stories as Explorer's and Sputnik's (shots/pegasus.md):
- preparations: the service structure rolls back off the rocket; the oxygen tanks frost (the S-I's
  banded ones and the centre), the S-IV's hydrogen frosts heavily and vapour pours off it; the vents
  plume. Glitch: a leak at a swing arm's fitting, the valve shut, the filling on. Failure: a fire at
  the S-I's tail, the pad explosion.
- countdown: the swing arms pull back from the rocket one by one, the vents pluming; the wide shot
  the launch opens on. Glitch: an arm stops half way, a hold, it goes on. Failure: a rough early
  start, the pad explosion.
- launch: the eight H-1s light, the hold-downs let go, the rocket climbs past the tower. Glitch: a
  thrust hiccup. Failure: the engines die, it coasts and turns, range safety, the break-up.

    blender -b --python assets-raw/3d/scripts/pegasus_<prep|countdown|launch>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/pegasus_pad.py -- --sidecars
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
import countdown_clip  # noqa: E402
import launch_clip  # noqa: E402
import launch_prep_clip  # noqa: E402
import lc37  # noqa: E402
import puffs  # noqa: E402
import saturn1  # noqa: E402
import sat1_fx  # noqa: E402
import sputnik_launch  # noqa: E402

FPS = 30
CLIPS = launch_prep_clip.CLIPS
WIDE = (Vector((88.0, -118.0, 4.0)), Vector((-2.0, 0.0, 30.0)), 30.0)

# --- launch preparations ------------------------------------------------------------------------

PREP = os.environ.get("LW_SAT_PREFIX", "pegasus") + "-launch-preparations"      # (tug_*.py: the S-IVB tug's)
ROLL = (0.0, 2.6)           # the service structure rolls back (it starts at the pad, off frame right)
PREP_PATH = [
    (Vector((120.0, -150.0, 3.0)), Vector((10.0, 10.0, 26.0)), 26.0),
    (Vector((52.0, -66.0, 10.0)), Vector((0.0, 0.0, 34.0)), 30.0),
    (Vector((22.0, -32.0, 30.0)), Vector((0.0, 0.0, 40.0)), 32.0),
]
LEAK_AT = Vector((-9.0, -1.0, 11.5))    # the S-I arm's fitting


def build_prep(variant):
    root, lift, cam = sat1_fx.scene(*PREP_PATH[0])
    sc = bpy.context.scene
    n = int(round(launch_prep_clip.DURATION[variant] * FPS))
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n
    launch_prep_clip.PATH = PREP_PATH
    launch_prep_clip.camera(cam, variant, n)
    lc37.roll_service(bpy.data.objects["lc37-service"], 0.0, 6.0, n, last=14.0)
    fill = launch_prep_clip.fill
    for socket, (bottom, top) in saturn1.lox_levels():
        for f in range(n + 1):
            start = 0.75 if (bottom, top) != tuple(saturn1.TANKS) else (saturn1.TANKS[1] - 6.0 - bottom) / (top - bottom)
            socket.default_value = launch_prep_clip.frost_at(bottom, top, fill(variant, f / FPS), start)
            socket.keyframe_insert("default_value", frame=f)
    rest = root.matrix_world.copy()
    pcol = common.collection("puffs")
    vapour = puffs.material("puff-vapour", density=1.6, noise_scale=1.8)
    jet = puffs.material("puff-jet", density=7.0)
    smoke = puffs.material("puff-smoke", density=3.0, white=(0.55, 0.52, 0.48), dark=(0.05, 0.045, 0.04))
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.3, 0.03))
    burst = launch_prep_clip.BURST
    gone = (lambda t: t >= burst) if variant == "failure" else (lambda t: False)
    sat1_fx.skin_vapour(rest, pcol, vapour, n, lambda t: None if gone(t) else 0.75 + 0.25 * fill(variant, t), PREP_PATH[0][0])
    vs = launch_prep_clip.vent_start(variant)
    sat1_fx.vents(rest, pcol, vapour, n, lambda t: 0.0 if vs is None or t < vs or gone(t) else min(1.0, (t - vs) / 0.6))
    rnd = random.Random(21)
    away = Vector((0.3, -1.0, -0.2)).normalized()
    for f in range(n + 1):
        t = f / FPS
        if not launch_prep_clip.leaking(variant, t):
            continue
        strength = min(1.0, (t - launch_prep_clip.LEAK) / 0.15)
        if variant == "glitch":
            strength *= max(0.0, min(1.0, (launch_prep_clip.VALVE - t) / 0.2))
        for k in range(5):
            d = (away + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), rnd.uniform(-0.05, 0.1)))).normalized()
            reach = 10.0 * strength * rnd.uniform(0.8, 1.1)
            sub = k / 5 / FPS
            puffs.emit(pcol, jet, f"leak-{f:03d}-{k}", f, range(f, n + 1),
                       lambda age, d=d, r=reach, sub=sub: LEAK_AT + d * (r * (1 - math.exp(-(age + sub) / 0.35)))
                       + Vector((0, 0, -0.9 * age * age)) + sat1_fx.WIND * 0.3 * age,
                       lambda age: 0.12 + 1.7 * math.sqrt(min(age, 1.6) / 1.6),
                       lambda age, s=strength: s * min(1.0, age / 0.03) * max(0.0, 0.85 * (1 - age / 1.6)))
    if variant == "failure":
        import r7_fx
        fb = int(round(burst * FPS))
        r7_fx.pad_fire(Vector((0.0, -5.0, lift)), pcol, fire, n, int(round(launch_prep_clip.IGNITE * FPS)), fb, rnd,
                       spread=4.5)
        sat1_fx.break_up(root, sat1_fx.Standing(lift), fb, n, common.collection("exhaust"), pcol, smoke, fire,
                         blast_z=10.0, rise=0.9)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5


# --- countdown ----------------------------------------------------------------------------------

COUNT = os.environ.get("LW_SAT_PREFIX", "pegasus") + "-countdown"
DURATION_C = countdown_clip.DURATION
REVEAL_C = countdown_clip.REVEAL
ARMS = [(0.4, 1.4), (0.9, 1.4), (1.4, 1.4), (2.6, 1.6), None]    # the CSM's arm stays (it goes at lift-off)
HOLD = (3.4, 1.8)                                               # the glitch: arm 3 stops half way (0.5 s before the reveal)
EARLY, HARD = countdown_clip.EARLY, countdown_clip.HARD
ARMS_SHOT = ((Vector((10.0, -30.0, 30.0)), Vector((-6.0, 0.0, 28.0)), 30.0),
             (Vector((11.0, -31.0, 31.0)), Vector((-6.0, 0.0, 29.0)), 32.0))
VENT_SHOT = ((Vector((14.0, -18.0, 40.0)), Vector((1.0, -1.5, 35.5)), 40.0),
             (Vector((14.5, -18.5, 40.5)), Vector((1.0, -1.5, 35.5)), 42.0))
WIDE_SHOT = ((WIDE[0], WIDE[1], WIDE[2]), (WIDE[0], WIDE[1], WIDE[2]))


if lc37.MODEL and os.environ.get("LW_PAD") != "lc39":        # the user's LC-37B: its tower on phi 315 (the stand-in's
    _TURN = Matrix.Rotation(math.radians(lc37.lc37_model.TOWER_PHI - 180.0), 3, "Z")   # at 180): every shot turned with it
    _DZ = Vector((0.0, 0.0, lc37.lc37_model.LIFT - lc37.PEDESTAL_TOP))                # round the rocket, up with the rocket
    _mv = lambda v: _TURN @ v + _DZ
    _up = lambda s: tuple((_mv(c), _mv(a), lens) for c, a, lens in s)
    PREP_PATH = list(_up(PREP_PATH))
    WIDE = (_mv(WIDE[0]), _mv(WIDE[1]), WIDE[2])
    ARMS_SHOT, VENT_SHOT, WIDE_SHOT = _up(ARMS_SHOT), _up(VENT_SHOT), (WIDE, WIDE)
    LEAK_AT = _mv(LEAK_AT)


def build_countdown(variant):
    root, lift, cam = sat1_fx.scene(*WIDE)
    sc = bpy.context.scene
    n = int(round(DURATION_C[variant] * FPS))
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n
    countdown_clip.SHOTS = {"success": [(0.0, ARMS_SHOT), (2.6, VENT_SHOT), (4.6, WIDE_SHOT)],
                            "glitch": [(0.0, ARMS_SHOT), (2.6, VENT_SHOT), (3.4, ARMS_SHOT), (5.8, WIDE_SHOT)],
                            "failure": [(0.0, ARMS_SHOT), (2.6, VENT_SHOT), (4.6, WIDE_SHOT)]}
    countdown_clip.DURATION = DURATION_C
    countdown_clip.camera_shared(cam, variant, n)
    lc37.roll_service(bpy.data.objects["lc37-service"], -10.0, 1.0, n)        # long gone
    arms = lc37.arms()
    for k, (p, when) in enumerate(zip(arms, ARMS)):
        for f in range(n + 1):
            t = f / FPS
            if when is None:
                u = 0.0
            else:
                tt = t
                if variant == "glitch" and k == 3 and t > HOLD[0]:
                    tt = max(HOLD[0], t - HOLD[1])
                u = max(0.0, min(1.0, (tt - when[0]) / when[1]))
            p.rotation_euler = (0, 0, -math.radians(80) * (u * u * (3 - 2 * u)))
            p.keyframe_insert("rotation_euler", frame=f)
    rest = root.matrix_world.copy()
    pcol = common.collection("puffs")
    vapour = puffs.material("puff-vapour", density=1.6, noise_scale=1.8)
    blown = (lambda t: t >= HARD) if variant == "failure" else (lambda t: False)
    sat1_fx.skin_vapour(rest, pcol, vapour, n, lambda t: None if blown(t) else 1.0, WIDE[0])
    sat1_fx.vents(rest, pcol, vapour, n, lambda t: 0.0 if blown(t) else 1.0 + 0.35 * launch_clip.smooth((t - 2.6) / 1.5))
    if variant == "failure":
        col = common.collection("exhaust")
        exits = sat1_fx.flames(col, length=7.0)
        rnd = random.Random(9)
        fe, fh = int(round(EARLY * FPS)), int(round(HARD * FPS))
        for f in range(n + 1):
            on = fe <= f < fh
            sat1_fx.key_flames(exits, f, 1.0 if on else 0.0, extra=lambda k: rnd.uniform(0.1, 1.0) if rnd.random() < 0.8 else 0.0)
        smoke = puffs.material("puff-smoke", density=3.0, white=(0.55, 0.52, 0.48), dark=(0.05, 0.045, 0.04))
        fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                              heat=9.0, heat_color=(1.0, 0.3, 0.03))
        for f in range(fe, fh + 6):
            for side in (1, -1):
                d = Vector((0.0, side, 0.15)).normalized()
                puffs.emit(pcol, fire if f % 3 == 0 else smoke, f"early-{f:03d}-{side}", f, range(f, n + 1),
                           lambda age, d=d: Vector((0, 0, 2.0)) + d * (12.0 * (1 - math.exp(-age / 0.5))) + Vector((0, 0, 1.0 * age)),
                           lambda age: 1.0 + 3.0 * math.sqrt(min(age, 2.0) / 2.0),
                           lambda age: min(1.0, age / 0.06) * max(0.0, 0.8 * (1 - age / 2.4)),
                           lambda age: 0.6, (lambda age: max(0.0, 1.0 - age / 0.5)) if f % 3 == 0 else None)
        sat1_fx.break_up(root, sat1_fx.Standing(lift), fh, n, col, pcol, smoke, fire, blast_z=4.0, rise=0.9)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5


def countdown_sidecar(variant):
    """The arms' servos as they start (and the glitch's held arm going on), the vents, the call-outs."""
    cues = [dict(at=0.0, sound="vent", loop=True), dict(at=0.15, sound="radio-guidance-internal")]
    cues += [dict(at=w[0], sound="servo") for w in ARMS if w]
    if variant == "glitch":
        cues.append(dict(at=REVEAL_C["glitch"] + 0.05, sound="radio-countdown-hold"))
        cues.append(dict(at=HOLD[0] + HOLD[1], sound="servo"))
    if variant == "failure":
        cues.append(dict(at=HARD, sound="explosion-debris"))
        cues.append(dict(at=HARD + 0.15, sound="radio-cutoff"))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=DURATION_C[variant], revealAt=REVEAL_C[variant], cues=cues)


# --- launch -------------------------------------------------------------------------------------

LAUNCH = os.environ.get("LW_SAT_PREFIX", "pegasus") + "-launch"


def build_launch(variant):
    root, lift, cam = sat1_fx.scene(*WIDE)
    sc = bpy.context.scene
    n = int(round(launch_clip.DURATION[variant] * FPS))
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n
    launch_clip.CG = saturn1.CG
    launch_clip.ACCEL = 3.2
    across = tuple(cam.matrix_world.to_3x3().col[0])[:2]
    flight = sputnik_launch.Flight(variant, across)
    lc37.roll_service(bpy.data.objects["lc37-service"], -10.0, 1.0, n)
    arms = lc37.arms()
    for k, p in enumerate(arms):
        for f in range(n + 1):
            t = f / FPS
            u = 1.0 if k < 4 else max(0.0, min(1.0, (t - launch_clip.RELEASE) / 0.9))   # the CSM arm at lift-off
            p.rotation_euler = (0, 0, -math.radians(80) * (u * u * (3 - 2 * u)))
            p.keyframe_insert("rotation_euler", frame=f)
    if getattr(lc37, "MODEL", False):             # the hold-downs let go (not apollo_pad's LC-39)
        lc37.lc37_model.release(n, launch_clip.RELEASE)
    col = common.collection("exhaust")
    exits = sat1_fx.flames(col)
    light = bpy.data.lights.new("flame-light", "POINT")
    light.color = (1.0, 0.5, 0.18)
    light.shadow_soft_size = 3.0
    light.volume_factor = 0.25
    lo = bpy.data.objects.new("flame-light", light)
    col.objects.link(lo)
    lo.parent = root
    lo.location = (0, 0, -3.0)
    cloud = sat1_fx.pad_cloud(col, lift)
    cmat = cloud.data.materials[0]
    noises = [nd for nd in cmat.node_tree.nodes if nd.type == "TEX_NOISE"]
    for nd in noises:
        nd.noise_dimensions = "4D"
    glow_in = next(nd for nd in cmat.node_tree.nodes if nd.type == "MAP_RANGE"
                   and abs(nd.inputs["To Min"].default_value - 2.0) < 1e-6)
    vapour = puffs.material("puff-vapour", density=1.6, noise_scale=1.8)
    steam = puffs.material("puff-steam", density=5.0)
    smoke = puffs.material("puff-smoke", density=3.0, white=(0.55, 0.52, 0.48), dark=(0.05, 0.045, 0.04))
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.3, 0.03))
    pcol = common.collection("puffs")
    rest = flight.matrix(0, lift)
    sat1_fx.vents(rest, pcol, vapour, n, lambda t: 1.0 if t < 0.9 else 0.0)
    rnd = random.Random(7)
    for f in range(n + 1):
        s = flight.states[f]
        t = s["t"]
        whole = s["whole"]
        if whole or variant != "failure":
            root.matrix_world = flight.matrix(f, lift)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        flick = 1.0 + 0.06 * math.sin(f * 2.3) + 0.04 * math.sin(f * 5.1)
        length = (s["thrust"] * flick) if whole else 0.0
        if s["rough"] > 0:
            length *= 1.0 - 0.45 * s["rough"] * rnd.random()
        sat1_fx.key_flames(exits, f, length, extra=lambda k: 1 + 0.04 * math.sin(f * 1.7 + k))
        light.energy = 5.0e5 * (s["thrust"] if whole else 0.0) * flick
        light.keyframe_insert("energy", frame=f)
        grow = 0.0 if t < launch_clip.IGNITE else 0.2 + 0.8 * (1 - math.exp(-(t - launch_clip.IGNITE) / 1.0))
        cloud.scale = (max(grow, 0.001),) * 3
        cloud.keyframe_insert("scale", frame=f)
        cloud.hide_render = grow < 0.01
        cloud.keyframe_insert("hide_render", frame=f)
        for nd in noises:
            launch_clip.key_node_input(nd.inputs["W"], t * 0.35, f)
        height = s["base"].z
        launch_clip.key_node_input(glow_in.inputs["To Min"], 2.0 * s["thrust"] * max(0.15, 1 - height / 20) if whole else 0.0, f)
        follow = launch_clip.smooth((t - launch_clip.RELEASE - 0.3) / 1.4)
        aim = WIDE[1] + Vector((0, 0, 0.8 * height * follow))
        cam.rotation_euler = (aim - WIDE[0]).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = WIDE[2] + 6 * launch_clip.smooth((t - 3.0) / 3.0)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    exit_ = common.empty("sat1-exit", col, root, (0, 0, -1.5))
    if variant == "failure":
        fb = int(round(launch_clip.BREAKUP * FPS))
        wreck = sat1_fx.break_up(root, lambda f: flight.matrix(f, lift), fb, n, col, pcol, smoke, fire)
        sputnik_launch.CAM_AT = WIDE[0]
        sputnik_launch.CAM_AIM = WIDE[1]
        sputnik_launch.follow_wreckage(flight, cam, wreck, n, fb)
    launch_clip.trail(flight, exit_, pcol, steam, n, soot=smoke)
    for fc in puffs._fcurves(root) + puffs._fcurves(cam):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5


# --- sidecars, entry ----------------------------------------------------------------------------

def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    repo = Path(__file__).resolve().parents[3]
    for v in ("success", "glitch", "failure"):
        out = {PREP: launch_prep_clip.sidecar(v), COUNT: countdown_sidecar(v)}
        # the launch keeps the drawn clip's timing: Apollo's launch sidecar, as Pegasus plays it today
        out[LAUNCH] = json.loads((repo / "assets-raw" / "replay" / "drawn-sidecars" / f"apollo-launch-{v}.json").read_text(encoding="utf-8"))
        for name, d in out.items():
            p = CLIPS / f"{name}-{v}.json"
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    builders = {PREP: (build_prep, (3.0, 300.0)), COUNT: (build_countdown, (3.0, 300.0)), LAUNCH: (build_launch, (20.0, 300.0))}
    build, vr = builders[which]
    launch_clip.VOLUME_RANGE = vr
    build(variant)
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / which / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=which)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
