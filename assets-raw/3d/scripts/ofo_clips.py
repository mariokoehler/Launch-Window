"""The Orbiting Frog Otolith's clips on the Scout from Wallops Island (`ofo-launch-preparations`,
`-countdown`, `-launch`, `-ascent`, `-deployment`, `-earth-orbit`), three variants each, as frames.
Daylight (the real launch was at 1 a.m.: daytime launches only).

    blender -b --python assets-raw/3d/scripts/ofo_<prep|countdown|launch|ascent|deploy|orbit>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/ofo_clips.py -- --sidecars

(shots/ofo.md)
- preparations: a solid rocket isn't fuelled on the pad: the shelter rolls off the Scout lying on its
  lowered launcher, and the launcher raises it to its launch angle. Glitch: the boom stalls part way,
  then climbs on. Failure: a fire at the launcher's base spreads to the Algol, which lights on the
  stand: a long fierce roaring fire, not a blast.
- countdown: the umbilical drops away; close on the heat shield; the wide shot the launch opens on.
  Glitch (a hold): the umbilical stays connected, then drops. Failure: the Algol lights early and
  tears the Scout off its rail at an angle: range safety.
- launch: the Algol lights: a dense white plume and a smoke cloud lit from inside; the Scout leaves the
  rail fast, angled out over the sea. Glitch: a chuff (a thrust dip). Failure: the case burns through:
  a side jet, the rocket turning, range safety.
- ascent, three shots: long lens from the shore, the first stage dropping off, the second lighting;
  beside it, the second burning out, the heat shield's halves swinging off, and the third lighting
  inside its own skirt (fire in the hole: gas bursts out of the joint, the spent stage falls back in
  the flame); high up, the third burning out, the fourth stage spun up on its table, let go and lit.
  Glitch: it lights late, wobbling. Failure: it doesn't light: the last stage coasts on and tumbles.
- deployment: the spacecraft pushed off the spent fourth stage, spinning; the yo-yo weights unwind on
  their cables and let go, slowing the spin; the four booms swing out. Glitch: one weight lets go late:
  a wobble, then it settles. Failure: a cable fouls and wraps back round: it tumbles away.
- Earth orbit: the spacecraft over the Earth; cut, inside: the experiment package, its centrifuge
  turning (the frogs dark shapes); cut, a tracking station. Glitch: the station hunts. Failure: decay.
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
import common  # noqa: E402
import countdown_clip  # noqa: E402
import earth  # noqa: E402
import earth_orbit_clip  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import launch_prep_clip  # noqa: E402
import ofo  # noqa: E402
import puffs  # noqa: E402
import r7_fx  # noqa: E402
import scout  # noqa: E402
import space_fx  # noqa: E402
import sputnik_ascent  # noqa: E402
import style_tests  # noqa: E402
import wallops  # noqa: E402
import wreck  # noqa: E402

FPS = 30
CLIPS = launch_prep_clip.CLIPS
P = "ofo"
SUN = Vector((0.35, -0.5, 0.8))
LIFT = 0.6                     # the Scout's root above the boom's pivot
MOUNT = wallops.wallops_model.MOUNT if wallops.MODEL else (0, 0, LIFT)   # (the user's LA-3A: its rocket mount)
WIDE = (Vector((-34.0, -56.0, 3.0)), Vector((6.0, 0.0, 12.0)), 34.0)
GROUPS = (("s1", ("scout-stage1", "scout-fin"), 5000), ("s2", ("scout-stage2",), 2500), ("s3", ("scout-stage3",), 1200),
          ("nose", ("scout-stage4", "scout-shield"), 400))


def smooth(x):
    return launch_clip.smooth(x)


def mats():
    smoke = puffs.material("puff-smoke", density=3.0, white=(0.55, 0.52, 0.48), dark=(0.05, 0.045, 0.04))
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.3, 0.03))
    white = puffs.material("puff-solid", density=4.5, white=(0.95, 0.94, 0.92))
    return smoke, fire, white


def pad_scene(cam):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    pivot = wallops.build(common.collection("wallops"))
    root = scout.build(common.collection("scout"))
    root.parent = pivot
    root.location = MOUNT
    style_tests.look_clean()
    old = bpy.data.objects.get("lox-vent")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    c = style_tests.camera(location=tuple(cam[0]), target=tuple(cam[1]), lens=cam[2])
    c.data.clip_end = 120000
    return pivot, root, c


def algol_flame(col, length=16.0):
    noz = bpy.data.objects["scout-stage1-chamber"]
    e = common.empty("algol-exit", col, noz, (0, 0, 0))
    exhaust.flame(e, col, nozzle_r=scout.EXIT_R[0], length=length, name="algol-flame")
    return e


def key_flame(e, f, k, width=1.3):
    e.scale = (width, width, max(k, 0.001))
    e.keyframe_insert("scale", frame=f)
    for c in e.children:
        c.hide_render = k < 0.01
        c.keyframe_insert("hide_render", frame=f)


def solid_smoke(at_of, pcol, mat, frames, n, name, rate=2, spread=1.0, size=1.0, down=None):
    """A solid motor's dense white smoke: puffs from `at_of(f)` (a world point), billowing."""
    rnd = random.Random(hash(name) % 1000)
    for f in frames:
        for j in range(rate):
            at = at_of(f)
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.2, 0.6))).normalized() * spread
            if down is not None:
                d = d + down
            puffs.emit(pcol, mat, f"{name}-{f:03d}-{j}", f, range(f, n + 1),
                       lambda age, at=at, d=d: at + d * (2.5 * (1 - math.exp(-age / 0.5))) + Vector((0.6, 0.2, 0.4)) * age,
                       lambda age: size * (0.6 + 2.2 * math.sqrt(min(age, 3.0) / 3.0)),
                       lambda age: min(1.0, age / 0.06) * max(0.0, 0.85 * (1 - age / 4.0)))


# --- preparations ----------------------------------------------------------------------------------

PREP_PATH = [
    (Vector((-30.0, -62.0, 3.0)), Vector((10.0, 8.0, 5.0)), 30.0),
    (Vector((-26.0, -44.0, 6.0)), Vector((4.0, 0.0, 8.0)), 32.0),
    (Vector((-18.0, -30.0, 9.0)), Vector((2.0, 0.0, 13.0)), 34.0),
]
SHED = (0.2, 1.8)
RAISE = (1.6, 3.4)
STALL = (2.9, 1.0)
P_FIRE, P_LIGHT = 3.3, 4.7


def build_prep(variant, n):
    pivot, root, cam = pad_scene(PREP_PATH[0])
    launch_prep_clip.PATH = PREP_PATH
    # the glitch's camera keeps moving through the boom's stall (the shared camera holds for a leak, and
    # everything stopping at once read as the video buffering: user, 2026-11-29)
    launch_prep_clip.camera(cam, "success" if variant == "glitch" else variant, n)
    wallops.roll_shelter(SHED[0], SHED[1], n, parked=False)
    wallops.raise_boom(pivot, RAISE[0], RAISE[1], n, hold=STALL if variant == "glitch" else None)
    if variant == "failure":
        pcol = common.collection("puffs")
        col = common.collection("exhaust")
        smoke, fire, white = mats()
        rnd = random.Random(5)
        r7_fx.pad_fire(Vector((1.5, -1.5, 0.6)), pcol, fire, n, int(round(P_FIRE * FPS)), n + 99, rnd, spread=2.0)
        e = algol_flame(col, length=10.0)
        fl = int(round(P_LIGHT * FPS))
        for f in range(n + 1):
            key_flame(e, f, 0.0 if f < fl else min(1.0, (f - fl) / 6) * (0.85 + 0.25 * rnd.random()), width=1.6)
        noz = bpy.data.objects["scout-stage1-chamber"]
        solid_smoke(lambda f: (bpy.context.scene.frame_set(f), noz.matrix_world.translation.copy())[1], pcol, white,
                    range(fl, n + 1), n, "stand-fire", rate=2, spread=1.4, size=1.6, down=Vector((0.6, 0.0, 0.0)))
    bpy.context.scene.render.use_motion_blur = True
    bpy.context.scene.render.motion_blur_shutter = 0.5


def prep_sidecar(variant):
    rev = launch_prep_clip.REVEAL
    cues = [dict(at=SHED[0], sound="servo"), dict(at=RAISE[0], sound="servo")]
    if variant == "success":
        cues.append(dict(at=rev["success"] + 0.05, sound="radio-go-for-launch"))
    if variant == "glitch":
        cues.append(dict(at=rev["glitch"] + 0.05, sound="radio-pad-glitch"))
        cues.append(dict(at=STALL[0] + STALL[1], sound="servo"))
    if variant == "failure":
        cues.append(dict(at=rev["failure"] + 0.05, sound="radio-pad-fire"))
        cues.append(dict(at=P_LIGHT, sound="rocket-roar", loop=True))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=launch_prep_clip.DURATION[variant], revealAt=rev[variant], cues=cues)


# --- countdown -----------------------------------------------------------------------------------

DROP = (3.4, 0.9)          # the umbilical drops (the glitch keeps it: the variants part here)
HOLD_C = 4.8
EARLY_C, BREAK_C = 5.0, 6.3
PLUG = ((Vector((-7.0, -10.0, 4.0)), Vector((0.0, -1.0, 5.5)), 32.0), (Vector((-7.2, -10.3, 4.1)), Vector((0.0, -1.0, 5.7)), 34.0))
NOSE = ((Vector((-6.0, -9.0, 22.5)), Vector((3.0, 0.0, 21.0)), 40.0), (Vector((-6.2, -9.3, 22.6)), Vector((3.0, 0.0, 21.2)), 42.0))
WIDE_SHOT = ((WIDE[0], WIDE[1], WIDE[2]), (WIDE[0], WIDE[1], WIDE[2]))
if scout.MODEL:     # the model's heat shield is higher: the nose shot follows (as framed on ours: 18.95 to 23.3 m). Its plug
    _tilt = Matrix.Rotation(math.radians(90 - wallops.ELEVATION), 3, "Y")      # is on its front, 9.6 m up: the umbilical
    _nose = _tilt @ Vector((0.0, 0.0, (scout.SHIELD[0] + scout.SHIELD[1] - 18.95 - 23.3) / 2))      # runs to it along our
    NOSE = tuple((a + _nose, b + _nose, lens) for a, b, lens in NOSE)        # line of sight, hidden by the boom: the plug
    PLUG = ((Vector((10.0, -2.5, 3.0)), Vector((0.54, -1.44, 9.94)), 28.0),  # shot looks up across it from the east, the
            (Vector((9.7, -2.4, 3.1)), Vector((0.54, -1.44, 10.1)), 30.0))   # boom behind the rocket, the cable on the sky,
    # the camera 4.7 m clear of the plane the cable falls through


def build_countdown(variant, n):
    pivot, root, cam = pad_scene(WIDE)
    countdown_clip.SHOTS = {"success": [(0.0, NOSE), (2.4, PLUG), (4.6, WIDE_SHOT)],
                            "glitch": [(0.0, NOSE), (2.4, PLUG), (5.8, WIDE_SHOT)],
                            "failure": [(0.0, NOSE), (2.4, PLUG), (4.6, WIDE_SHOT)]}
    countdown_clip.DURATION = DURATION_C
    countdown_clip.camera_shared(cam, variant, n)      # (the glitch's plug shot drifted faster: it forked early)
    wallops.roll_shelter(0, 1, n, parked=True)
    wallops.raise_boom(pivot, 0, 0, n)
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    plug = root.matrix_world @ Vector(scout.PLUG)
    u = wallops.umbilical(common.collection("wallops", clear=False), plug)
    base = u.rotation_euler.copy()
    bpy.context.view_layer.update()         # (a new object's matrix_world is identity until then: the model's cable stood
    m0 = u.matrix_world.copy()              # at the pad's origin, inside the rocket, and dropped from there)
    d = plug - wallops.UMBILICAL_FOOT
    side = Vector((d.x, d.y, 0.0)).normalized()     # the model's: it falls aside to the south-east, about its own line, to
    drop_at = DROP[0] if variant != "glitch" else HOLD_C     # the ground (its plug is high on the front: our Euler drop, or
    fall = math.radians(88 if scout.MODEL else 70)           # falling the other way, swung it through the boom)
    for f in range(n + 1):
        t = f / FPS
        k = smooth((t - drop_at) / DROP[1])
        if scout.MODEL:
            u.matrix_world = Matrix.Translation(m0.translation) @ Matrix.Rotation(fall * k, 4, side) \
                @ Matrix.Translation(-m0.translation) @ m0
        else:
            u.rotation_euler = (base.x - fall * k, base.y, base.z)
        u.keyframe_insert("rotation_euler", frame=f)
    if variant == "failure":
        col = common.collection("exhaust")
        pcol = common.collection("puffs")
        smoke, fire, white = mats()
        e = algol_flame(col)
        fe = int(round(EARLY_C * FPS))
        fb = int(round(BREAK_C * FPS))
        root.rotation_mode = "QUATERNION"
        base_m = root.matrix_basis.copy()

        def pose(f):
            t = f / FPS
            v = max(0.0, t - EARLY_C)
            tilt = math.radians(45) * smooth(v / 0.9)                  # off the rail at an angle
            return Matrix.Translation((2.0 * v * v, 0, 0.5 * 14.0 * v * v)) @ Matrix.Rotation(tilt, 4, "Y") @ base_m

        for f in range(n + 1):
            root.matrix_basis = pose(min(f, fb - 1))
            root.keyframe_insert("location", frame=f)
            root.keyframe_insert("rotation_quaternion", frame=f)
            key_flame(e, f, 0.0 if f < fe or f >= fb else min(1.0, (f - fe) / 4))
        noz = bpy.data.objects["scout-stage1-chamber"]
        solid_smoke(lambda f: (bpy.context.scene.frame_set(f), noz.matrix_world.translation.copy())[1], pcol, white,
                    range(fe, fb), n, "early", rate=2, spread=1.2, size=1.3)
        wreck.break_up(root, GROUPS, bpy.data.materials["scout-white"], wallops.COLLIDERS,
                       lambda f: pivot.matrix_world @ pose(f), fb, n, col, pcol, smoke, fire, blast_z=8.0, fireball=0.7,
                       shard_z=(2.0, 20.0), shard_r=0.6)
    bpy.context.scene.render.use_motion_blur = True
    bpy.context.scene.render.motion_blur_shutter = 0.5


DURATION_C = {"success": 7.0, "glitch": 7.8, "failure": 7.6}
REVEAL_C = {"success": 5.0, "glitch": 3.9, "failure": 5.15}


def countdown_sidecar(variant):
    cues = [dict(at=0.15, sound="radio-guidance-internal"), dict(at=DROP[0] if variant != "glitch" else HOLD_C, sound="decoupler")]
    if variant == "glitch":
        cues.append(dict(at=REVEAL_C["glitch"] + 0.05, sound="radio-countdown-hold"))
    if variant == "failure":
        cues.append(dict(at=EARLY_C, sound="rocket-roar", loop=True, until=BREAK_C, fade=0.1))
        cues.append(dict(at=BREAK_C, sound="explosion-debris"))
        cues.append(dict(at=REVEAL_C["failure"] + 0.05, sound="radio-cutoff"))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=DURATION_C[variant], revealAt=REVEAL_C[variant], cues=cues)


# --- launch ----------------------------------------------------------------------------------------

L_IGNITE, L_RELEASE, L_FORK = 0.85, 1.0, 3.0
GLITCH_L = (3.25, 4.7)
BREAK_L = 4.533
ACCEL_L = 16.0


def l_states(variant, n):
    """The Scout along its rail and on: (distance along its axis, tilt, thrust, rough)."""
    out = []
    s = v = 0.0
    tilt = spin = 0.0
    for f in range(n + 1):
        t = f / FPS
        thrust = 0.0 if t < L_IGNITE else min(1.0, (t - L_IGNITE) / 0.1)
        rough = 0.0
        if variant == "glitch" and GLITCH_L[0] <= t <= GLITCH_L[1]:
            rough = smooth((t - GLITCH_L[0]) / 0.15) * (1 - smooth((t - GLITCH_L[1] + 0.4) / 0.4))
        if variant == "failure" and t > L_FORK:
            spin += math.radians(140) / FPS
            tilt += spin / FPS
        wob = 0.0
        if variant == "glitch" and t > GLITCH_L[0] + 0.25:
            # the chuff knocks it off its line; it swings back (made plain: the dip alone didn't show: user)
            u = t - GLITCH_L[0] - 0.25
            wob = math.radians(6) * math.sin(2 * math.pi * 1.2 * u) * math.exp(-u / 0.9)
        if variant == "glitch" and GLITCH_L[0] + 0.05 <= t < GLITCH_L[0] + 0.3:
            thrust = 0.05                                   # the flame drops out
        a = (ACCEL_L * thrust * (1 - 0.6 * rough)) if t >= L_RELEASE else 0.0
        v += a / FPS
        s += v / FPS
        out.append((s, tilt + wob, thrust, rough))
    return out


def build_launch(variant, n):
    pivot, root, cam = pad_scene(WIDE)
    wallops.roll_shelter(0, 1, n, parked=True)
    wallops.raise_boom(pivot, 0, 0, n)
    col = common.collection("exhaust")
    pcol = common.collection("puffs")
    smoke, fire, white = mats()
    e = algol_flame(col)
    states = l_states(variant, n)
    root.rotation_mode = "QUATERNION"
    base_m = Matrix.Translation(MOUNT)
    if wallops.MODEL:                          # the clamps, the lower pin and the umbilical arms open as it starts up
        wallops.wallops_model.release(n, L_RELEASE)
    fb = int(round(BREAK_L * FPS))
    sidejet = common.empty("burn-through", col, bpy.data.objects["scout-stage1"], (0.5, 0, 4.0))
    sidejet.rotation_euler = (0, math.radians(-90), 0)
    exhaust.flame(sidejet, col, nozzle_r=0.12, length=4.0, name="side-jet")
    rnd = random.Random(7)

    def pose(f):
        s, tilt, _, _ = states[min(f, len(states) - 1)]
        cg = Vector((0, 0, s + scout.CG))
        return Matrix.Translation(cg) @ Matrix.Rotation(tilt, 4, "Y") @ Matrix.Translation(-Vector((0, 0, scout.CG))) @ base_m

    for f in range(n + 1):
        s, tilt, thrust, rough = states[f]
        whole = not (variant == "failure" and f >= fb)
        root.matrix_basis = pose(min(f, fb - 1) if variant == "failure" else f)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_quaternion", frame=f)
        k = thrust * (1 - 0.55 * rough * rnd.random()) * (1 + 0.05 * math.sin(f * 2.7)) if whole else 0.0
        key_flame(e, f, k)
        j = 1.0 if variant == "failure" and L_FORK <= f / FPS and whole else 0.0
        key_flame(sidejet, f, j * (0.8 + 0.3 * rnd.random()), width=1.0)
        # the camera tilts after the climb
        bpy.context.scene.frame_set(f)
        top = (pivot.matrix_world @ root.matrix_basis @ Vector((0, 0, 12.0))).to_3d() if whole else None
        aim = WIDE[1] if top is None else WIDE[1].lerp(top, smooth((f / FPS - 1.3) / 0.8))
        cam.rotation_euler = (aim - WIDE[0]).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = WIDE[2] - 6 * smooth((f / FPS - 2.5) / 2.0)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    noz = bpy.data.objects["scout-stage1-chamber"]
    fi = int(round(L_IGNITE * FPS))
    last = fb if variant == "failure" else n + 1
    solid_smoke(lambda f: (bpy.context.scene.frame_set(f), noz.matrix_world.translation.copy())[1], pcol, white,
                range(fi, last), n, "trail", rate=2, spread=0.9, size=1.3)
    # the launch cloud round the pad, lit from inside at first
    for j in range(16):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.0, 0.4))).normalized()
        f0 = fi + int(rnd.uniform(0, 10))
        puffs.emit(pcol, white, f"padcloud-{j}", f0, range(f0, n + 1),
                   lambda age, d=d: Vector((0, 0, 1.0)) + d * (14.0 * (1 - math.exp(-age / 0.8))) + Vector((0, 0, 0.8 * age)),
                   lambda age: 2.0 + 3.5 * math.sqrt(min(age, 3.0) / 3.0),
                   lambda age: min(1.0, age / 0.1) * max(0.0, 0.85 * (1 - age / 6.0)))
    if variant == "glitch":
        # the relight: a puff of dark smoke out of the nozzle
        fr = int(round((GLITCH_L[0] + 0.3) * FPS))
        bpy.context.scene.frame_set(fr)
        at = noz.matrix_world.translation.copy()
        for j in range(10):
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 0.2))).normalized()
            puffs.emit(pcol, smoke, f"chuff-{j}", fr, range(fr, n + 1),
                       lambda age, d=d: at + d * (3.0 * (1 - math.exp(-age / 0.3))) + Vector((0, 0, 0.5 * age)),
                       lambda age: 1.2 + 3.0 * math.sqrt(min(age, 1.5) / 1.5),
                       lambda age: min(1.0, age / 0.04) * max(0.0, 0.75 * (1 - age / 1.8)))
    if variant == "failure":
        wreck.break_up(root, GROUPS, bpy.data.materials["scout-white"], wallops.COLLIDERS,
                       lambda f: pivot.matrix_world @ pose(f), fb, n, col, pcol, smoke, fire, blast_z=8.0, fireball=0.8,
                       shard_z=(2.0, 20.0), shard_r=0.6)
    bpy.context.scene.render.use_motion_blur = True
    bpy.context.scene.render.motion_blur_shutter = 0.5


# --- ascent ---------------------------------------------------------------------------------------

A_DURATION = {"success": 8.8, "glitch": 9.0, "failure": 9.0}
A_REVEAL = {"success": 7.0, "glitch": 6.8, "failure": 6.6}
CUT_M = 2.4                # ground -> beside it at the second staging
# the Castor burns out; the heat shield goes; the Antares lights in its skirt; the Castor lets go (Scout's order, Vought's
# history: the shield went after the second stage burned out, the third lit shortly after, and the blast of its lighting
# broke the diaphragm holding the two together)
M_BURNOUT, M_SHIELD, M_FIRE, M_SEP = 2.95, 3.0, 3.4, 3.5
A_CUT, A_BURN3, A_SPIN, A_SEP, A_LIGHT, A_LATE = 4.4, 4.9, 5.2, 5.6, 6.1, 0.6   # A_LIGHT: the variants part
A_ELEV = math.radians(15)
A_AXIS = Vector((math.cos(A_ELEV), 0.0, math.sin(A_ELEV)))
M_ELEV = math.radians(32)  # (a minute and a half up: between the ground shot's climb and the high shot's)
M_AXIS = Vector((math.cos(M_ELEV), 0.0, math.sin(M_ELEV)))
M_CAM = (Vector((-5.0, -15.0, 3.5)), Vector((-0.6, 0.0, -1.2)), 30.0)   # the joint at the origin


def build_ascent(variant, n, shot):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    root = scout.build(common.collection("scout"))
    col = common.collection("exhaust")
    pcol = common.collection("puffs")
    smoke, fire, white = mats()
    sc = bpy.context.scene
    if shot == "ground":
        launch_clip.VOLUME_RANGE = (25.0, 200.0)
        wallops.build(common.collection("wallops"))
        style_tests.look_clean()
        o = bpy.data.objects.get("lox-vent")
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
        cam = style_tests.camera(location=tuple(ascent_clip.GROUND_CAM), target=tuple(ascent_clip.path(0)), lens=700)
        cam.data.clip_end = 40000
        # the Algol drops off at 1.4 s; the Castor lights
        s1, s2 = scout.stage(1), scout.stage(2)
        f1 = algol_flame(col, length=14.0)
        n2 = bpy.data.objects["scout-stage2-chamber"]
        e2 = common.empty("castor-exit", col, n2, (0, 0, 0))
        exhaust.flame(e2, col, nozzle_r=scout.EXIT_R[1], length=10.0, name="castor-flame")
        drop = 1.4
        for f in range(n + 1):
            t = f / FPS
            at = ascent_clip.path(t)
            root.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(ascent_clip.pitch(t), 4, "Y")
            root.keyframe_insert("location", frame=f)
            root.keyframe_insert("rotation_euler", frame=f)
            key_flame(f1, f, 1.0 if t < drop - 0.1 else 0.0, width=1.5)
            key_flame(e2, f, 0.0 if t < drop + 0.15 else min(1.0, (t - drop - 0.15) / 0.1), width=1.5)
            u = max(0.0, t - drop)
            s2.matrix_basis = Matrix.Translation((0, 0, scout.S2[0] - scout.S1[0] + 0.5 * 30.0 * u * u))
            s2.keyframe_insert("location", frame=f)
            lag = ascent_clip.path(max(0.0, t - 0.15)) + Vector((0, 0, 10))
            cam.rotation_euler = (lag - ascent_clip.GROUND_CAM).to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert("rotation_euler", frame=f)
        ascent_clip.trail(col, n)
        sc.render.use_motion_blur = True
        return cam
    if shot == "staging":
        return build_staging(root, n)
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    cam = style_tests.camera(location=(-4.0, -14.0, 2.6), target=(3.0, 0, 1.0), lens=30)
    earth.build(common.collection("orbit"), SUN, altitude=2.0e5, clouds=0.75, over=(30.0, -60.0))
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    # only the third and fourth stages are left: the third burning out
    for k in (1, 2):
        st = scout.stage(k)
        for o in list(st.children):
            if o.type == "MESH":
                bpy.data.objects.remove(o, do_unlink=True)
    rest = Matrix.Translation(-A_AXIS * scout.S4[0]) @ sputnik_ascent.upright(A_AXIS)
    root.matrix_world = rest
    bpy.context.view_layer.update()
    s3, s4 = scout.stage(3), scout.stage(4)
    for h in ("scout-shield-a", "scout-shield-b"):           # the heat shield went at the second staging
        h = bpy.data.objects[h]
        for o in [*h.children_recursive, h]:
            bpy.data.objects.remove(o, do_unlink=True)
    payload = ofo.build(common.collection("ofo"))[0]
    payload.parent = bpy.data.objects["scout-payload"]
    n3 = bpy.data.objects["scout-stage3-chamber"]
    e3 = common.empty("antares-exit", col, n3, (0, 0, 0))
    exhaust.flame(e3, col, nozzle_r=scout.EXIT_R[2], length=8.0, name="antares-flame")
    n4 = bpy.data.objects["scout-stage4-chamber"]
    e4 = common.empty("altair-exit", col, n4, (0, 0, 0))
    exhaust.flame(e4, col, nozzle_r=scout.EXIT_R[3], length=5.0, name="altair-flame")
    lit = A_LIGHT + (A_LATE if variant == "glitch" else 0.0)
    s3.rotation_mode = s4.rotation_mode = "QUATERNION"
    spin = 0.0
    for f in range(n + 1):
        t = f / FPS
        key_flame(e3, f, 1.0 if t < A_BURN3 - 0.2 else max(0.0, (A_BURN3 - t) / 0.2), width=W_ANTARES)
        on4 = variant != "failure" and t >= lit
        key_flame(e4, f, min(1.0, (t - lit) / 0.15) if on4 else 0.0, width=2.0)
        spin += 2 * math.pi * 2.5 * smooth((t - A_SPIN) / 0.5) / FPS
        # springs part the spun-up fourth stage from the third (in every variant): the third falls back, clear of the
        # fourth's nozzle (inside its spin table) before it lights; the frame rides with the fourth
        u = max(0.0, t - A_SEP)
        drop = 0.8 * u + 0.4 * u * u
        s3.matrix_basis = Matrix.Translation((0, 0, scout.S3[0] - scout.S2[0] - drop))
        s3.keyframe_insert("location", frame=f)
        s3.keyframe_insert("rotation_quaternion", frame=f)
        w = max(0.0, t - lit) if on4 else 0.0
        wob = Matrix()
        if variant == "glitch" and t > lit:
            wob = Matrix.Rotation(math.radians(6) * math.exp(-(t - lit) / 0.9) * math.sin(2 * math.pi * 1.4 * (t - lit)), 4, "X")
        tumble = Matrix()
        if variant == "failure" and t > A_LIGHT + 0.3:
            tumble = Matrix.Rotation(math.radians(25) * (t - A_LIGHT - 0.3), 4, Vector((0.3, 1, 0)).normalized())
        s4.matrix_basis = Matrix.Translation((0, 0, scout.S4[0] - scout.S3[0] + drop + 0.2 * u + 0.5 * 25.0 * w * w)) @ wob @ tumble \
            @ Matrix.Rotation(spin, 4, "Z")
        s4.keyframe_insert("location", frame=f)
        s4.keyframe_insert("rotation_quaternion", frame=f)
    for f in range(n + 1):
        t = f / FPS
        sc.frame_set(f)
        tgt = s4.matrix_world.translation.copy()
        aim = Vector((3.0, 0, 1.0)).lerp(tgt + A_AXIS * 1.5, smooth((t - A_LIGHT) / 1.2))
        cam.location = Vector((-4.0, -14.0, 2.6)) + Vector((1.0, 0.6, 0.3)) * (t - A_CUT)
        cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.3
    return cam


W_ANTARES = 1.3 if scout.MODEL else 2.0     # (the model's Antares fires from inside its 0.78 m skirt)


def shield_off(rest, axis, at, n, pcol):
    """The heat shield's halves swing off about their base edges (the model's; ours about the middle) and drift clear,
    free of the stack, from `at` s; `rest` is the stack's frame, `axis` its direction of flight."""
    sc = bpy.context.scene
    sc.frame_set(0)         # (not view_layer.update(): that left the stages at the last frame keyed, the halves 90 m on)
    for k, h in enumerate([bpy.data.objects["scout-shield-a"], bpy.data.objects["scout-shield-b"]]):
        h0 = h.matrix_world.copy()
        h.parent = None
        h.matrix_world = h0
        h.rotation_mode = "QUATERNION"
        sgn = 1 if k == 0 else -1
        side = rest.to_3x3() @ Vector((sgn, 0, 0))
        pivot_at = rest @ Vector((sgn * scout.SHIELD_HINGE_R, 0, scout.SHIELD[0]))
        for f in range(n + 1):
            u = max(0.0, f / FPS - at)
            turn = Matrix.Translation(pivot_at) @ Matrix.Rotation(math.radians(70) * u * sgn, 4,
                                                                 rest.to_3x3() @ Vector((0, 1, 0))) @ Matrix.Translation(-pivot_at)
            h.matrix_world = Matrix.Translation(side * 1.6 * u - axis * 0.6 * u) @ turn @ h0
            h.keyframe_insert("location", frame=f)
            h.keyframe_insert("rotation_quaternion", frame=f)
    space_fx.gas(pcol, "shield", rest @ Vector((0, 0, scout.SHIELD[0] + 0.5)), int(round(at * FPS)), n, count=8, reach=1.2, size=0.3)


def build_staging(root, n):
    """Beside the Scout at its second staging, in a frame that moves with it (the same in every variant): the Castor's
    flame dies; the heat shield's halves swing off; the Antares lights inside its own skirt (fire in the hole): gas
    bursts out of the joint, the spent Castor lets go and falls back, its top washed by the Antares's flame, which
    reaches to it."""
    launch_clip.VOLUME_RANGE = (0.5, 200.0)
    sc = bpy.context.scene
    earth.build(common.collection("orbit"), SUN, altitude=4.5e4, clouds=0.75, over=(37.5, -73.5))
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    for o in list(scout.stage(1).children):                  # the first stage is long gone
        if o.type == "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    rest = Matrix.Translation(-M_AXIS * scout.S3[0]) @ sputnik_ascent.upright(M_AXIS)
    root.matrix_world = rest
    bpy.context.view_layer.update()
    s2, s3 = scout.stage(2), scout.stage(3)
    m3 = s3.matrix_world.copy()                              # the third stage on: free of the second
    s3.parent = root
    s3.matrix_world = m3
    col = common.collection("exhaust")
    pcol = common.collection("puffs")
    e2 = common.empty("castor-exit", col, bpy.data.objects["scout-stage2-chamber"], (0, 0, 0))
    exhaust.flame(e2, col, nozzle_r=scout.EXIT_R[1], length=10.0, name="castor-flame")
    e3 = common.empty("antares-exit", col, bpy.data.objects["scout-stage3-chamber"], (0, 0, 0))
    exhaust.flame(e3, col, nozzle_r=scout.EXIT_R[2], length=8.0, name="antares-flame")
    base2 = s2.matrix_basis.copy()
    s2.rotation_mode = "QUATERNION"
    tumble = Vector((0.2, 1.0, 0.1)).normalized()
    mid2 = Vector((0, 0, (scout.S3[0] - scout.S2[0]) / 2))     # (its middle, in its own frame)
    for f in range(n + 1):
        t = f / FPS
        key_flame(e2, f, 1.0 if t < M_BURNOUT - 0.3 else max(0.0, (M_BURNOUT - t) / 0.3), width=1.4)
        u = max(0.0, t - M_SEP)
        gap = 1.0 * u + 3.0 * u * u
        ang = math.radians(7) * u * u
        s2.matrix_basis = base2 @ Matrix.Translation((0, 0, -gap)) @ Matrix.Translation(mid2) \
            @ Quaternion(tumble, ang).to_matrix().to_4x4() @ Matrix.Translation(-mid2)
        s2.keyframe_insert("location", frame=f)
        s2.keyframe_insert("rotation_quaternion", frame=f)
        # the Antares's flame: lit in the skirt, reaching only as far as the spent stage's top until it's clear
        k = 0.0 if t < M_FIRE else min(1.0, max(0.04, (gap + 0.3) / 8.0)) * min(1.0, (t - M_FIRE) / 0.08)
        key_flame(e3, f, k, width=W_ANTARES)
    # the burst: the Antares's first gas out of the joint, all round
    for j in range(6):
        b = math.radians(30 + 60 * j)
        at = rest @ Vector((0.45 * math.cos(b), 0.45 * math.sin(b), scout.S3[0] - 0.02))
        space_fx.gas(pcol, f"hole{j}", at, int(round(M_FIRE * FPS)), n, count=4, reach=1.0, size=0.28, opacity=0.4, seed=41 + j,
                     along=rest.to_3x3() @ Vector((math.cos(b), math.sin(b), 0.0)))
    shield_off(rest, M_AXIS, M_SHIELD, n, pcol)
    cam = style_tests.camera(location=tuple(M_CAM[0]), target=tuple(M_CAM[1]), lens=M_CAM[2])
    cam.data.clip_end = 2.0e7
    for f in range(n + 1):
        t = f / FPS
        v = smooth((t - CUT_M) / (A_CUT - CUT_M))
        loc = M_CAM[0] + Vector((0.6, 0.8, -0.3)) * v
        aim = M_CAM[1] + Vector((-0.8, 0.0, -0.5)) * smooth((t - M_SEP) / 0.9)
        cam.location = loc
        cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.3
    return cam


def ascent_sidecar(variant):
    lit = A_LIGHT + (A_LATE if variant == "glitch" else 0.0)
    cues = [dict(at=0.0, sound="rocket-roar", loop=True, until=A_BURN3, fade=0.3), dict(at=0.3, sound="radio-max-q"),
            dict(at=M_SHIELD, sound="decoupler"), dict(at=M_FIRE, sound="decoupler"), dict(at=A_SEP, sound="decoupler")]
    if variant != "failure":
        cues.append(dict(at=lit, sound="rocket-roar", loop=True, until=A_DURATION[variant], fade=0.6))
    cues.append(dict(at=A_REVEAL[variant] + 0.05, sound={"success": "radio-staging", "glitch": "radio-second-stage-late",
                                                         "failure": "radio-tumbling"}[variant]))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=A_DURATION[variant], revealAt=A_REVEAL[variant], cues=cues)


# --- deployment ------------------------------------------------------------------------------------

D_DURATION = {"success": 7.0, "glitch": 7.4, "failure": 7.0}
D_REVEAL = {"success": 3.8, "glitch": 4.0, "failure": 3.4}
D_PUSH, D_YOYO, D_LET, D_BOOMS, D_LATE = 0.5, 1.4, 2.9, 3.3, 0.9     # D_LET: the variants part


def build_deploy(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    launch_clip.VOLUME_RANGE = (0.3, 120.0)
    sc = bpy.context.scene
    cam = style_tests.camera(location=(1.4, -4.2, 1.1), target=(0.3, 0, 0.0), lens=30)
    globe = earth.build(common.collection("orbit"), SUN, altitude=5.0e5, clouds=0.75, over=(35.0, -40.0))
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    root, booms, weights = ofo.build(common.collection("ofo"))
    # the spacecraft along +X; the spent Altair behind it
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
    sroot = scout.build(common.collection("scout"))
    for o in list(bpy.data.objects):                       # only the spent Altair is left
        if o.name.startswith("scout") and o.type == "MESH" and not o.name.startswith("scout-stage4-"):
            bpy.data.objects.remove(o, do_unlink=True)
    sroot.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -scout.S4[1]))
    bpy.context.view_layer.update()
    pcol = common.collection("puffs")
    root.rotation_mode = "QUATERNION"
    r0 = root.matrix_world.copy()
    cable_mat = common.material("yoyo-cable", (0.8, 0.8, 0.78), roughness=0.5)
    cables = []
    for k in range(2):
        c = bpy.data.objects.new(f"yoyo-cable{k}", bpy.data.meshes.new(f"yoyo-cable{k}"))
        import bmesh as _bm
        b = _bm.new()
        common.beam((0, 0, 0), (0, 0, 1.0), 0.008, b)
        b.to_mesh(c.data)
        b.free()
        c.data.materials.append(cable_mat)
        common.collection("ofo", clear=False).objects.link(c)
        cables.append(c)
    lets = [D_LET, D_LET + (D_LATE if variant == "glitch" else 0.0)]
    tumble = Vector((0.3, 1.0, 0.2)).normalized()
    spin = 0.0
    for f in range(n + 1):
        t = f / FPS
        rate = 2.0 if t < D_YOYO else 2.0 * (1 - 0.9 * smooth((t - D_YOYO) / (D_LET - D_YOYO)))
        if variant == "glitch" and D_LET < t < lets[1]:
            rate = 0.6
        spin += 2 * math.pi * rate / FPS
        u = max(0.0, t - D_PUSH)
        att = Matrix()
        if variant == "glitch" and t > lets[1]:
            att = Matrix.Rotation(math.radians(10) * math.exp(-(t - lets[1]) / 1.2) * math.sin(2 * math.pi * 1.2 * (t - lets[1])), 4, "Y")
        if variant == "failure" and t > D_LET:
            att = Matrix.Rotation(math.radians(80) * (t - D_LET), 4, tumble)
        m = Matrix.Translation((0.35 * u, 0, 0)) @ att @ r0 @ Matrix.Rotation(spin, 4, "Z")
        root.matrix_world = m
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_quaternion", frame=f)
        bpy.context.view_layer.update()
        for k, (w, c) in enumerate(zip(weights, cables)):
            let = lets[k]
            anchor = m @ Vector((ofo.YOYO[0] * math.cos(k * math.pi), ofo.YOYO[0] * math.sin(k * math.pi), ofo.YOYO[1]))
            if t < D_YOYO:
                at = anchor
            elif t < let or (variant == "failure" and k == 0):
                # unwinding: the weight swings out on its lengthening cable, round with the spin
                reach = 1.8 * smooth((t - D_YOYO) / (D_LET - D_YOYO))
                if variant == "failure" and k == 0 and t > D_LET:
                    reach = 1.8 - 1.3 * smooth((t - D_LET) / 0.6)          # it wraps back round
                ang = spin + (0.9 if k else 0.9 + math.pi)
                at = m.translation + (r0.to_3x3() @ Vector((0, 0, ofo.YOYO[1]))) \
                    + (r0.to_3x3() @ Vector((math.cos(ang), math.sin(ang), 0.0))) * (ofo.YOYO[0] + reach)
            else:
                # let go: away along its last swing
                v = t - let
                ang = spin + (0.9 if k else 0.9 + math.pi)
                out = r0.to_3x3() @ Vector((math.cos(ang), math.sin(ang), 0.0))
                at = m.translation + (r0.to_3x3() @ Vector((0, 0, ofo.YOYO[1]))) + out * (ofo.YOYO[0] + 1.8 + 3.0 * v)
            w.matrix_world = Matrix.Translation(at)
            w.keyframe_insert("location", frame=f)
            # the cable: from the anchor to the weight while held, gone once it lets go
            held = D_YOYO <= t < let or (variant == "failure" and k == 0 and t >= D_YOYO)
            d = at - anchor
            if d.length < 1e-3:
                d = Vector((0, 0, 1e-3))
            c.matrix_world = Matrix.Translation(anchor) @ Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4() \
                @ Matrix.Diagonal((1, 1, max(d.length, 0.001), 1))
            c.keyframe_insert("location", frame=f)
            c.keyframe_insert("rotation_euler", frame=f)
            c.keyframe_insert("scale", frame=f)
            c.hide_render = not held
            c.keyframe_insert("hide_render", frame=f)
        out = smooth((t - D_BOOMS) / 0.8) if variant != "failure" else 0.3 * smooth((t - D_BOOMS) / 0.8)
        ofo.fold(booms, f, out)
    space_fx.gas(pcol, "push", Vector((0.0, 0, 0)), int(round(D_PUSH * FPS)), n, count=8, reach=1.0, size=0.25)
    for f in range(n + 1):
        t = f / FPS
        sc.frame_set(f)
        tgt = root.matrix_world.translation.copy()
        cam.location = Vector((1.4, -4.2, 1.1)).lerp(Vector((1.0, -8.0, 2.4)), smooth((t - 2.0) / 3.0))
        aim = Vector((0.3, 0, 0)).lerp(tgt, 0.7)
        cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.25
    return cam


def deploy_sidecar(variant):
    cues = [dict(at=0.3, sound="radio-watching"), dict(at=D_PUSH, sound="decoupler"), dict(at=D_BOOMS, sound="deploy")]
    cues.append(dict(at=D_REVEAL[variant] + 0.05, sound={"success": "radio-payload-separation", "glitch": "radio-attitude-drift",
                                                         "failure": "radio-tumbling"}[variant]))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=D_DURATION[variant], revealAt=D_REVEAL[variant], cues=cues)


# --- earth orbit -------------------------------------------------------------------------------------

INSIDE = 1.8


def build_orbit(variant, n, shot):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    sc = bpy.context.scene
    if shot == "station":
        launch_clip.VOLUME_RANGE = (5.0, 6000.0)
        return earth_orbit_clip.build_station(variant, n)
    if shot == "inside":
        launch_clip.VOLUME_RANGE = (0.05, 20.0)
        root, rotor = ofo.package(common.collection("foep"))
        style_tests.render_settings(samples=24)
        world = bpy.data.worlds.get("lw-world") or bpy.data.worlds.new("lw-world")
        sc.world = world
        world.use_nodes = True
        bg = next(nd for nd in world.node_tree.nodes if nd.type == "BACKGROUND")
        bg.inputs["Color"].default_value = (0.008, 0.009, 0.011, 1)
        bg.inputs["Strength"].default_value = 1.0
        for name, at, energy in (("key", (0.8, -0.9, 0.9), 60.0), ("rim", (-0.7, 0.6, 0.5), 25.0)):
            L = bpy.data.lights.new(name, "AREA")
            L.energy = energy
            L.size = 0.6
            lo = bpy.data.objects.new(name, L)
            lo.location = at
            lo.rotation_euler = (Vector((0, 0, 0.23)) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
            sc.collection.objects.link(lo)
        cam = style_tests.camera(location=(0.55, -0.75, 0.42), target=(0, 0, 0.23), lens=35)
        cam.data.clip_start = 0.01
        for f in range(n + 1):
            t = f / FPS
            rotor.rotation_euler = (0, 0, 2 * math.pi * 0.9 * t)
            rotor.keyframe_insert("rotation_euler", frame=f)
            cam.location = Vector((0.55, -0.75, 0.42)).lerp(Vector((0.45, -0.62, 0.36)), smooth((t - INSIDE) / 1.2))
            cam.rotation_euler = (Vector((0, 0, 0.23)) - cam.location).to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
        sc.render.use_motion_blur = True
        return cam
    launch_clip.VOLUME_RANGE = (0.3, 120.0)
    low = False         # the failure's opening as the others' (a lower, glowing orbit gave it away from the first frame):
                        # the data's loss shows at the station
    cam = style_tests.camera(location=(2.2, -4.6, 0.8), target=(0.0, 0, 0.4), lens=30)
    globe = earth.build(common.collection("orbit"), SUN, altitude=1.3e5 if low else 5.0e5, clouds=0.7, over=(40.0, -20.0))
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    root, booms, weights = ofo.build(common.collection("ofo"))
    for w in weights:
        bpy.data.objects.remove(w.children[0], do_unlink=True)
    ofo.fold(booms, 0, 1.0)
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
    bpy.context.view_layer.update()
    base = root.matrix_world.copy()
    root.rotation_mode = "QUATERNION"
    for f in range(n + 1):
        root.matrix_world = Matrix.Rotation(math.radians(8) * f / FPS, 4, Vector((0.2, 0.3, 1)).normalized()) @ base \
            @ Matrix.Rotation(2 * math.pi * 0.2 * f / FPS, 4, "Z")      # (the spin the yo-yos left it, as the deployment ends)
        if f and root.rotation_quaternion.dot(prev) < 0:             # (kept continuous: a sign flip blurs through a whole turn)
            root.rotation_quaternion = -root.rotation_quaternion
        prev = root.rotation_quaternion.copy()
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_quaternion", frame=f)
    if low:
        earth_orbit_clip.heating(root, booms, n)
    for f in range(n + 1):
        t = f / FPS
        a = math.radians(-64 + 9 * t)
        cam.location = Vector((5.0 * math.cos(a), 5.0 * math.sin(a), 0.6))
        cam.rotation_euler = (Vector((0.0, 0, -0.9)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.3
    return cam


# --- entry -----------------------------------------------------------------------------------------

CLIP_OF = {"prep": f"{P}-launch-preparations", "countdown": f"{P}-countdown", "launch": f"{P}-launch", "ascent": f"{P}-ascent",
           "deploy": f"{P}-deployment", "orbit": f"{P}-earth-orbit"}


def duration(which, variant):
    return {"prep": launch_prep_clip.DURATION, "countdown": DURATION_C, "launch": launch_clip.DURATION, "ascent": A_DURATION,
            "deploy": D_DURATION, "orbit": earth_orbit_clip.DURATION}[which][variant]


def shots(which, variant):
    if which == "ascent":
        return [("ground", 0), ("staging", int(round(CUT_M * FPS))), ("high", int(round(A_CUT * FPS)))]
    if which == "orbit":
        # (the cutaway inside, the frogs' centrifuge, is cut: it didn't read: user, 2026-11-29)
        return [("orbit", 0), ("station", int(round(earth_orbit_clip.CUT[variant] * FPS)))]
    return [("one", 0)]


def build(which, variant, shot, n):
    vr = {"prep": (3.0, 300.0), "countdown": (2.0, 300.0), "launch": (15.0, 400.0)}
    if which in vr:
        launch_clip.VOLUME_RANGE = vr[which]
    return {"prep": lambda: build_prep(variant, n), "countdown": lambda: build_countdown(variant, n),
            "launch": lambda: build_launch(variant, n), "ascent": lambda: build_ascent(variant, n, shot),
            "deploy": lambda: build_deploy(variant, n), "orbit": lambda: build_orbit(variant, n, shot)}[which]()


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in ("success", "glitch", "failure"):
        orbit = earth_orbit_clip.sidecar(v)
        orbit["cues"] = [c for c in orbit["cues"] if c["sound"] != "reentry-plasma"]     # no re-entry: see build_orbit
        for which, d in (("prep", prep_sidecar(v)), ("countdown", countdown_sidecar(v)), ("ascent", ascent_sidecar(v)),
                         ("deploy", deploy_sidecar(v)), ("orbit", orbit)):
            p = CLIPS / f"{CLIP_OF[which]}-{v}.json"
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(duration(which, variant) * FPS))
    clip = CLIP_OF[which]
    sh = shots(which, variant)
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        f = int(round(t * FPS))
        shot = [s for s, f0 in sh if f0 <= f][-1]
        sc.frame_start, sc.frame_end = 0, n
        build(which, variant, shot, n)
        sc.frame_start, sc.frame_end = 0, n
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
        return
    nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
    first = nums[0] if nums else 0
    last = nums[1] if len(nums) > 1 else n
    for i, (shot, f0) in enumerate(sh):
        f1 = sh[i + 1][1] - 1 if i + 1 < len(sh) else n
        lo, hi = max(first, f0), min(last, f1)
        if lo > hi:
            continue
        sc.frame_start, sc.frame_end = 0, n
        build(which, variant, shot, n)
        sc.frame_start, sc.frame_end = 0, n
        launch_clip.render_frames(variant, lo, hi, clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
