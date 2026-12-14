"""The Atlas-Agena's pad clips at LC-12 (`atlas-agena-launch-preparations`, `-countdown`, `-launch`; the
look's rules give them to Ranger 3 and the family's other missions). Daylight; the stories as Explorer's
and the Delta's (shots/ranger-3.md, steps 1-3):
- preparations: the service tower rolls back; the Atlas's oxygen tank (its upper part) frosts, vapour
  rolls off it, the boil-off valve near the top plumes. Glitch: a leak at the tail's oxygen coupling,
  the valve shut, the filling on. Failure: the spill burns under the tail; the pad explosion.
- countdown: no clock: the valve's plume, close on the tail (the boosters, sustainer and verniers),
  then the wide shot the launch opens on. Glitch: a hold. Failure: a rough early start, the explosion.
- launch: all three engines and the verniers light; it climbs past the mast. Glitch: a thrust hiccup.
  Failure: the engines die, range safety.

    blender -b --python assets-raw/3d/scripts/atlas_<prep|countdown|launch>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/atlas_pad.py -- --sidecars
"""
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import countdown_clip  # noqa: E402
import atlas  # noqa: E402
import atlas_fx  # noqa: E402
import launch_clip  # noqa: E402
import launch_prep_clip  # noqa: E402
import lc12  # noqa: E402
import puffs  # noqa: E402
import sputnik_launch  # noqa: E402

FPS = 30
CLIPS = launch_prep_clip.CLIPS
WIDE = (Vector((-44.0, -76.0, 3.0)), Vector((3.0, 4.0, 14.5)), 36.0)
PREFIX = "atlas-agena"


def _materials():
    vapour = puffs.material("puff-vapour", density=1.6, noise_scale=1.8)
    jet = puffs.material("puff-jet", density=7.0)
    smoke = puffs.material("puff-smoke", density=3.0, white=(0.55, 0.52, 0.48), dark=(0.05, 0.045, 0.04))
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.3, 0.03))
    return vapour, jet, smoke, fire


# --- launch preparations ------------------------------------------------------------------------

PREP_PATH = [
    (Vector((-56.0, -82.0, 2.4)), Vector((4.0, 6.0, 14.0)), 30.0),
    (Vector((-26.0, -40.0, 7.0)), Vector((0.5, 0.0, 12.0)), 36.0),
    (Vector((-13.0, -21.0, 15.5)), Vector((0.0, 0.0, 16.5)), 38.0),
]
COUPLING = Vector((-1.2, -1.2, 0.6))
if atlas.KIND == "centaur":                     # six metres taller: the wide shots back a fifth, aimed higher
    WIDE = (WIDE[0] * 1.2, WIDE[1] + Vector((0, 0, 3.0)), WIDE[2])
    PREP_PATH = [(p * 1.2, a + Vector((0, 0, 3.0)), lens) for p, a, lens in PREP_PATH]
if atlas.KIND == "titan":                       # the Titan IIIE: half again as tall, and wide with its solids
    WIDE = (WIDE[0] * 1.55, WIDE[1] + Vector((0, 0, 9.0)), WIDE[2])
    PREP_PATH = [(p * 1.55, a + Vector((0, 0, 9.0 if i < 2 else 22.0)), lens) for i, (p, a, lens) in enumerate(PREP_PATH)]
    VENT_SHOT = None                            # (set below, after the defaults)
LC19 = atlas_fx.PAD.__name__ == "lc19"
if LC19:                                        # LC-19 (2026-12-02): its stand 3.8 m higher than LC-12's; from the front, the
    WIDE = (Vector((-14.0, -104.0, 5.0)), Vector((0.0, 0.0, 19.0)), 36.0)        # lowered erector to the left (lc19-3)
    PREP_PATH = [(Vector((-22.0, -118.0, 4.0)), Vector((-4.0, 0.0, 18.0)), 30.0),
                 (Vector((-12.0, -56.0, 11.0)), Vector((0.0, 0.0, 17.0)), 36.0),
                 (Vector((-18.0, -62.0, 26.0)), Vector((0.0, 0.0, 26.0)), 38.0)]


def build_prep(variant):
    root, lift, cam = atlas_fx.scene(*PREP_PATH[0])
    sc = bpy.context.scene
    n = int(round(launch_prep_clip.DURATION[variant] * FPS))
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n
    launch_prep_clip.PATH = PREP_PATH
    launch_prep_clip.camera(cam, variant, n)
    atlas_fx.PAD.roll_gantry(0.0, 6.0, n, last=8.0)
    fill = launch_prep_clip.fill
    for socket, (bottom, top) in ([] if STORABLE else atlas.lox_levels()):
        for f in range(n + 1):
            socket.default_value = launch_prep_clip.frost_at(bottom, top, fill(variant, f / FPS))
            socket.keyframe_insert("default_value", frame=f)
    rest = root.matrix_world.copy()
    pcol = common.collection("puffs")
    vapour, jet, smoke, fire = _materials()
    burst = launch_prep_clip.BURST
    gone = (lambda t: t >= burst) if variant == "failure" else (lambda t: False)
    vs = launch_prep_clip.vent_start(variant)
    if not STORABLE:
        atlas_fx.skin_vapour(rest, pcol, vapour, n, lambda t: None if gone(t) else 0.75 + 0.25 * fill(variant, t), PREP_PATH[0][0])
        atlas_fx.vents(rest, pcol, vapour, n, lambda t: 0.0 if vs is None or t < vs or gone(t) else min(1.0, (t - vs) / 0.6))
    at = COUPLING + Vector((0, 0, lift + 0.4))
    away = Vector((-0.6, -0.8, 0.0)).normalized()
    rnd = random.Random(21)
    for f in range(n + 1):
        t = f / FPS
        if not launch_prep_clip.leaking(variant, t):
            continue
        strength = min(1.0, (t - launch_prep_clip.LEAK) / 0.15)
        if variant == "glitch":
            strength *= max(0.0, min(1.0, (launch_prep_clip.VALVE - t) / 0.2))
        for k in range(5):
            d = (away + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), rnd.uniform(-0.05, 0.12)))).normalized()
            reach = 7.0 * strength * rnd.uniform(0.8, 1.1)
            sub = k / 5 / FPS
            puffs.emit(pcol, jet, f"leak-{f:03d}-{k}", f, range(f, n + 1),
                       lambda age, d=d, r=reach, sub=sub: _low(at + d * (r * (1 - math.exp(-(age + sub) / 0.35)))
                                                               + Vector((0, 0, -0.5 * age * age)) + atlas_fx.WIND * 0.3 * age),
                       lambda age: 0.07 + 1.1 * math.sqrt(min(age, 1.6) / 1.6),
                       lambda age, s=strength: s * min(1.0, age / 0.03) * max(0.0, 0.85 * (1 - age / 1.6)))
    if variant == "failure":
        import r7_fx
        fb = int(round(burst * FPS))
        r7_fx.pad_fire(at + away * 1.0 - Vector((0, 0, at.z - 0.3)), pcol, fire, n, int(round(launch_prep_clip.IGNITE * FPS)),
                       fb, rnd, spread=2.6)
        atlas_fx.break_up(root, atlas_fx.Standing(lift), fb, n, common.collection("exhaust"), pcol, smoke, fire,
                          blast_z=5.0, rise=0.9)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5


def _low(p):
    if p.z < 0.25:
        p = p.copy()
        p.z = 0.25
    return p


# --- countdown ----------------------------------------------------------------------------------

DURATION_C = countdown_clip.DURATION
EARLY, HARD = countdown_clip.EARLY, countdown_clip.HARD
VENT_SHOT = ((Vector((-7.0, -13.0, 22.0)), Vector((0.5, -1.2, 21.0)), 40.0),
             (Vector((-7.5, -13.4, 22.4)), Vector((0.5, -1.2, 21.1)), 42.0))
TAIL_SHOT = ((Vector((-7.0, -10.5, 2.2)), Vector((0.4, 0.0, 4.8)), 30.0),
             (Vector((-7.3, -10.9, 2.3)), Vector((0.4, 0.0, 4.9)), 32.0))
WIDE_SHOT = ((WIDE[0], WIDE[1], WIDE[2]), (WIDE[0], WIDE[1], WIDE[2]))
HOLD = (3.4, 5.2)
STORABLE = atlas.KIND == "gemini" or atlas.TOP != "centaur"   # the Titans II and IIIC: no frost, no vapour, no venting
if atlas.KIND == "redstone":                    # the Redstone's oxygen vent low down (its aft tank), its finned tail
    VENT_SHOT = ((Vector((-6.0, -11.0, 9.4)), Vector((0.4, -0.8, 8.8)), 40.0),
                 (Vector((-6.4, -11.4, 9.7)), Vector((0.4, -0.8, 8.9)), 42.0))
    TAIL_SHOT = ((Vector((-6.0, -8.5, 1.8)), Vector((0.3, 0.0, 2.2)), 30.0),
                 (Vector((-6.3, -8.9, 1.9)), Vector((0.3, 0.0, 2.3)), 32.0))
if atlas.KIND == "titan":                       # the vent high on the shroud, the tail between the solids
    VENT_SHOT = ((Vector((-14.0, -26.0, 39.0)), Vector((1.0, -1.5, 37.5)), 40.0),
                 (Vector((-14.5, -26.6, 39.4)), Vector((1.0, -1.5, 37.6)), 42.0))
    TAIL_SHOT = ((Vector((-11.0, -14.0, 2.5)), Vector((0.4, 0.0, 4.0)), 28.0),
                 (Vector((-11.4, -14.5, 2.6)), Vector((0.4, 0.0, 4.1)), 30.0))


if LC19:                                        # the tail above the deck, the upper stack among the arms
    VENT_SHOT = ((Vector((-10.0, -19.0, 36.0)), Vector((0.5, -0.5, 33.5)), 40.0),
                 (Vector((-10.4, -19.4, 36.4)), Vector((0.5, -0.5, 33.6)), 42.0))
    TAIL_SHOT = ((Vector((2.0, -10.5, 8.8)), Vector((0.0, 0.0, 9.8)), 28.0),     # (clear of the small tower on -X)
                 (Vector((2.1, -10.9, 8.9)), Vector((0.0, 0.0, 9.9)), 30.0))


if atlas_fx.PAD.__name__ == "lc12" and atlas_fx.PAD.MODEL:   # the user's LC-12: the rocket stands higher, every shot with it
    _DZ = Vector((0.0, 0.0, atlas_fx.PAD.lc12_model.LIFT - atlas_fx.PAD.STAND_TOP))
    _up = lambda s: tuple((c + _DZ, a + _DZ, lens) for c, a, lens in s)
    PREP_PATH = list(_up(PREP_PATH))
    WIDE = (WIDE[0] + _DZ + Vector((0.0, 0.0, 5.0)), WIDE[1] + _DZ, WIDE[2])     # (5 m higher: over the LOX dewar)
    VENT_SHOT, TAIL_SHOT = _up(VENT_SHOT), _up(TAIL_SHOT)
    WIDE_SHOT = (WIDE, WIDE)


if atlas_fx.PAD.__name__ == "lc41":            # the user's LC-41: the Titan higher, on its raised pad
    _DZ = Vector((0.0, 0.0, atlas_fx.PAD.lc41_model.LIFT - lc12.STAND_TOP))
    _q = Matrix.Rotation(math.radians(-90.0), 3, "Z")   # (seen from the other side: the rocket before its umbilical
    _up = lambda s: tuple((_q @ c + _DZ, _q @ a + _DZ, lens) for c, a, lens in s)    # tower, the service tower aside)
    PREP_PATH = list(_up(PREP_PATH))
    WIDE = (_q @ WIDE[0] + _DZ, _q @ WIDE[1] + _DZ, WIDE[2])
    VENT_SHOT, TAIL_SHOT, WIDE_SHOT = _up(VENT_SHOT), _up(TAIL_SHOT), (WIDE, WIDE)
    _L = atlas_fx.PAD.lc41_model.LIFT                 # the tail from the transporter's deck, over its railing
    TAIL_SHOT = tuple((Vector((c.x, c.y, _L + 3.6 + k * 0.1)), Vector((a.x, a.y, _L + 3.2 + k * 0.1)), lens)
                      for k, (c, a, lens) in enumerate(TAIL_SHOT))
if atlas_fx.PAD.__name__ == "lc26":            # the user's LC-26: the Redstone on its table, lower than lc12's stand
    _DZ = Vector((0.0, 0.0, atlas_fx.PAD.lc26_model.GROUND - lc12.STAND_TOP))
    _up = lambda s: tuple((c + _DZ, a + _DZ, lens) for c, a, lens in s)
    PREP_PATH = list(_up(PREP_PATH))
    WIDE = (WIDE[0] + _DZ, WIDE[1] + _DZ, WIDE[2])
    _mx = lambda v: Vector((-v.x, v.y, v.z))        # the tail from the other side (the deluge block stands on this one)
    TAIL_SHOT = tuple((_mx(c), _mx(a), lens) for c, a, lens in TAIL_SHOT)
    VENT_SHOT, TAIL_SHOT, WIDE_SHOT = _up(VENT_SHOT), _up(TAIL_SHOT), (WIDE, WIDE)


def build_countdown(variant):
    root, lift, cam = atlas_fx.scene(*WIDE)
    sc = bpy.context.scene
    n = int(round(DURATION_C[variant] * FPS))
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n
    countdown_clip.SHOTS = {"success": [(0.0, VENT_SHOT), (2.6, TAIL_SHOT), (4.6, WIDE_SHOT)],
                            "glitch": [(0.0, VENT_SHOT), (2.6, TAIL_SHOT), (3.4, VENT_SHOT), (5.8, WIDE_SHOT)],
                            "failure": [(0.0, VENT_SHOT), (2.6, TAIL_SHOT), (4.6, WIDE_SHOT)]}
    countdown_clip.DURATION = DURATION_C
    countdown_clip.camera_shared(cam, variant, n)
    atlas_fx.PAD.roll_gantry(0.0, 1.0, n, from_pad=False)
    rest = root.matrix_world.copy()
    pcol = common.collection("puffs")
    vapour, jet, smoke, fire = _materials()
    blown = (lambda t: t >= HARD) if variant == "failure" else (lambda t: False)
    held = (lambda t: HOLD[0] + 0.2 <= t < HOLD[1]) if variant == "glitch" else (lambda t: False)
    if not STORABLE:
        atlas_fx.skin_vapour(rest, pcol, vapour, n, lambda t: None if blown(t) else 1.0, WIDE[0])
        atlas_fx.skin_vapour(rest, pcol, vapour, n, lambda t: None if blown(t) else 1.0, VENT_SHOT[0][0], seed=22, name="atlas-skin-near")
        atlas_fx.vents(rest, pcol, vapour, n,
                       lambda t: 0.0 if blown(t) or held(t) else 1.0 + 0.35 * launch_clip.smooth((t - 2.6) / 1.5))
    if variant == "failure":
        col = common.collection("exhaust")
        main, solids = atlas_fx.flames(col)
        if atlas.KIND == "titan":                 # (only the solids at the start)
            atlas_fx.key([main[0]], 0, 0.0)
            main = main[1:]
        rnd = random.Random(9)
        fe, fh = int(round(EARLY * FPS)), int(round(HARD * FPS))
        for f in range(n + 1):
            on = fe <= f < fh
            atlas_fx.key(main, f, rnd.uniform(0.15, 0.8) if on else 0.0)
            atlas_fx.key(solids, f, 0.0)
        for f in range(fe, fh + 6):
            for side in (1, -1):
                d = (Vector((0.93, -0.36, 0)) * side + Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 0.1))).normalized()
                puffs.emit(pcol, smoke if f % 2 else fire, f"early-{f:03d}-{side}", f, range(f, n + 1),
                           lambda age, d=d: Vector((0, 0, lift)) + d * (6.0 * (1 - math.exp(-age / 0.5))) + Vector((0, 0, 0.6 * age)),
                           lambda age: 0.5 + 1.6 * math.sqrt(min(age, 2.0) / 2.0),
                           lambda age: min(1.0, age / 0.06) * max(0.0, 0.8 * (1 - age / 2.4)),
                           lambda age: 0.55, None if f % 2 else (lambda age: max(0.0, 1.0 - age / 0.5)))
        atlas_fx.break_up(root, atlas_fx.Standing(lift), fh, n, col, pcol, smoke, fire, blast_z=2.0, rise=0.9)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5


def countdown_sidecar(variant):
    """The vent (stopped through the glitch's hold), the call-outs; nothing turns, so no servo."""
    rev = countdown_clip.REVEAL
    if STORABLE:
        cues = []
    elif variant == "glitch":
        cues = [dict(at=0.0, sound="vent", loop=True, until=HOLD[0] + 0.2, fade=0.2), dict(at=HOLD[1], sound="vent", loop=True)]
    else:
        cues = [dict(at=0.0, sound="vent", loop=True)]
    cues.append(dict(at=0.15, sound="radio-guidance-internal"))
    if variant == "glitch":
        cues.append(dict(at=rev["glitch"] + 0.05, sound="radio-countdown-hold"))
    if variant == "failure":
        cues.append(dict(at=HARD, sound="explosion-debris"))
        cues.append(dict(at=HARD + 0.15, sound="radio-cutoff"))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=DURATION_C[variant], revealAt=rev[variant], cues=cues)


# --- launch -------------------------------------------------------------------------------------

def build_launch(variant):
    root, lift, cam = atlas_fx.scene(*WIDE)
    sc = bpy.context.scene
    n = int(round(launch_clip.DURATION[variant] * FPS))
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n
    launch_clip.CG = atlas.CG
    launch_clip.ACCEL = 4.5
    across = tuple(cam.matrix_world.to_3x3().col[0])[:2]
    flight = sputnik_launch.Flight(variant, across)
    atlas_fx.PAD.roll_gantry(0.0, 1.0, n, from_pad=False)
    if atlas_fx.PAD.__name__ == "lc19":                # the swing arms away as it lifts
        atlas_fx.PAD.release_arms(n, launch_clip.RELEASE)
    if atlas_fx.PAD.__name__ == "lc41":           # the booms swing open, the supports drop, before it rises
        atlas_fx.PAD.lc41_model.release(n, launch_clip.RELEASE)
    if atlas_fx.PAD.__name__ == "lc26":           # the masts and the tail coupling drop as it rises
        _z0 = flight.matrix(0, lift).translation.z
        atlas_fx.PAD.lc26_model.release(n, lambda g: flight.matrix(g, lift).translation.z - _z0)
    if atlas_fx.PAD.__name__ == "lc12" and atlas_fx.PAD.MODEL:   # the pins swing clear, the boom tilts back
        atlas_fx.PAD.lc12_model.release(n, launch_clip.RELEASE)
    col = common.collection("exhaust")
    main, solids = atlas_fx.flames(col)
    if atlas.KIND == "titan":                     # the Titan IIIE's core lights near the solids' burnout: at liftoff only they burn
        atlas_fx.key([main[0]], 0, 0.0)
        main = main[1:]
    light = bpy.data.lights.new("flame-light", "POINT")
    light.color = (1.0, 0.5, 0.18)
    light.shadow_soft_size = 1.5
    light.volume_factor = 0.25
    lo = bpy.data.objects.new("flame-light", light)
    col.objects.link(lo)
    lo.parent = root
    lo.location = (0, 0, -2.5)
    cloud = atlas_fx.pad_cloud(col, across)
    cmat = cloud.data.materials[0]
    noises = [nd for nd in cmat.node_tree.nodes if nd.type == "TEX_NOISE"]
    for nd in noises:
        nd.noise_dimensions = "4D"
    glow_in = next(nd for nd in cmat.node_tree.nodes if nd.type == "MAP_RANGE"
                   and abs(nd.inputs["To Min"].default_value - 2.0) < 1e-6)
    vapour, jet, smoke, fire = _materials()
    steam = puffs.material("puff-steam", density=5.0)
    pcol = common.collection("puffs")
    rest = flight.matrix(0, lift)
    if not STORABLE:
        atlas_fx.vents(rest, pcol, vapour, n, lambda t: 1.0 if t < 0.9 else 0.0)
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
        atlas_fx.key(main, f, length)
        solid = (launch_clip.smooth((t - launch_clip.IGNITE) / 0.15) * min(1.0, 1.5 * s["thrust"]) * (1 + 0.05 * math.sin(f * 3.1))) if whole else 0.0   # the verniers, with the engines
        atlas_fx.key(solids, f, solid)
        light.energy = 2.0e5 * (s["thrust"] if whole else 0.0) * flick
        light.keyframe_insert("energy", frame=f)
        grow = 0.0 if t < launch_clip.IGNITE else 0.2 + 0.8 * (1 - math.exp(-(t - launch_clip.IGNITE) / 0.9))
        cloud.scale = (max(grow, 0.001),) * 3
        cloud.keyframe_insert("scale", frame=f)
        cloud.hide_render = grow < 0.01
        cloud.keyframe_insert("hide_render", frame=f)
        for nd in noises:
            launch_clip.key_node_input(nd.inputs["W"], t * 0.35, f)
        height = s["base"].z
        launch_clip.key_node_input(glow_in.inputs["To Min"], 2.0 * s["thrust"] * max(0.15, 1 - height / 12) if whole else 0.0, f)
        follow = launch_clip.smooth((t - launch_clip.RELEASE - 0.3) / 1.2)
        aim = WIDE[1] + Vector((0, 0, 0.8 * height * follow))
        cam.rotation_euler = (aim - WIDE[0]).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = WIDE[2] + 6 * launch_clip.smooth((t - 3.0) / 3.0)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    exit_ = common.empty("atlas-exit", col, root, (0, 0, -0.5))
    if variant == "failure":
        fb = int(round(launch_clip.BREAKUP * FPS))
        wreck = atlas_fx.break_up(root, lambda f: flight.matrix(f, lift), fb, n, col, pcol, smoke, fire)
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

def write_sidecars(prefix=PREFIX):
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in ("success", "glitch", "failure"):
        prep = launch_prep_clip.sidecar(v)
        if STORABLE:                                              # (nothing vents)
            prep = dict(prep, cues=[c for c in prep["cues"] if c["sound"] != "vent"])
        out = {f"{prefix}-launch-preparations": prep, f"{prefix}-countdown": countdown_sidecar(v)}
        generic = Path(__file__).resolve().parents[2] / "replay" / "drawn-sidecars" / f"launch-{v}.json"     # the launch: the game's own timing
        out[f"{prefix}-launch"] = json.loads(generic.read_text(encoding="utf-8"))
        for name, d in out.items():
            p = CLIPS / f"{name}-{v}.json"
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which, prefix=PREFIX):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    builders = {"launch-preparations": (build_prep, (3.0, 220.0)), "countdown": (build_countdown, (2.0, 220.0)),
                "launch": (build_launch, (20.0, 220.0))}
    build, vr = builders[which]
    launch_clip.VOLUME_RANGE = vr
    build(variant)
    clip = f"{prefix}-{which}"
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
