"""Explorer 1's launch preparations (`explorer-1-launch-preparations`), three variants, as frames.

    blender -b --python assets-raw/3d/scripts/launch_prep_clip.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/launch_prep_clip.py -- --sidecars

The story (SHOTS.md, step 1): liquid oxygen goes into the aft tank, and it shows the way it does on
a real rocket: the tank frosts over from the bottom up, cold vapour rolls off the frosted skin and
sinks, and once it's nearly full the vent starts to plume. The camera opens wide on the pad (the
rocket, the mast, the oxygen trailer and its hose) and cranes in and up the body to the vent.
- glitch: the fill line's coupling at the tail springs a leak: a white jet of oxygen spraying across
  the stand; the frost stops climbing; a valve shuts, the jet dies, and the filling resumes and
  finishes. The camera holds on the leak while it sprays.
- failure: the same leak, but the spill catches fire under the tail; the fire climbs, black smoke,
  the camera backs off; the tank bursts: the pad explosion (the launch failure's breakup, on the
  stand, Bullet for the pieces).
Sidecars (length, reveal, sound cues) are written by `--sidecars` to assets-raw/3d/clips/.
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
import juno1  # noqa: E402
import launch_clip  # noqa: E402
import puffs  # noqa: E402
import style_tests  # noqa: E402

CLIP = "explorer-1-launch-preparations"
FRAMES = launch_clip.FRAMES
CLIPS = Path(__file__).resolve().parents[1] / "clips"
FPS = 30
DURATION = {"success": 7.0, "glitch": 7.6, "failure": 7.8}
REVEAL = {"success": 3.7, "glitch": 3.2, "failure": 3.6}

FILL = (0.5, 3.0)      # the filling starts, and takes this long to the top
LEAK = 2.85            # the coupling leaks (glitch and failure)
VALVE = 3.8            # the glitch: the valve shuts, the jet dies
RESUME = 4.3           # the glitch: the filling picks up again
IGNITE = 3.3           # the failure: the spill catches fire
BURST = 4.7            # the failure: the tank bursts
VENT_AT = 0.8          # the vent starts once the tank is this full

ROCKET_TURN = math.radians(-21)
launch_clip.VOLUME_RANGE = (3.0, 100.0)    # the camera comes within 15 m of the vent


class Standing:
    """The rocket on the stand, as `launch_clip.break_up` reads a flight."""

    def __init__(self, n):
        self.states = [dict(vel=Vector((0, 0, 0)))] * (n + 1)

    def matrix(self, f, lift):
        return Matrix.Translation((0, 0, lift)) @ Matrix.Rotation(ROCKET_TURN, 4, "Z")


def smooth(x):
    return launch_clip.smooth(x)


def fill(variant, t):
    """How full the tank is (0..1) at t: the frost line's progress."""
    rate = 1 / FILL[1]
    if variant == "success" or t < LEAK:
        return max(0.0, min(1.0, (t - FILL[0]) * rate))
    at_leak = (LEAK - FILL[0]) * rate
    if variant == "failure" or t < RESUME:
        return at_leak
    return min(1.0, at_leak + (t - RESUME) * rate)


def vent_start(variant):
    t = 0.0
    while fill(variant, t) < VENT_AT and t < 20:
        t += 1 / FPS
    return t if fill(variant, t) >= VENT_AT else None


def leaking(variant, t):
    if variant == "glitch":
        return LEAK <= t < VALVE
    return variant == "failure" and LEAK <= t < BURST


# --- the camera: wide on the pad, craning in and up to the vent --------------------------------

PATH = [  # (location, aim, lens) at progress 0, 0.5, 1
    (Vector((-34.0, -50.0, 2.2)), Vector((3.0, -3.0, 7.0)), 30.0),
    (Vector((-17.0, -25.0, 4.5)), Vector((0.5, -0.5, 7.5)), 40.0),
    (Vector((-10.0, -16.0, 8.0)), Vector((-0.5, 0.0, 9.8)), 42.0),
]


def along(p):
    """A point on the camera's path, a quadratic curve through the three keys."""
    (a, aa, la), (b, ba, lb), (c, ca, lc) = PATH
    q = 1 - p
    loc = a * q * q + b * 2 * q * p + c * p * p
    aim = aa * q * q + ba * 2 * q * p + ca * p * p
    return loc, aim, la * q * q + lb * 2 * q * p + lc * p * p


def progress(variant, t):
    """How far along its path the camera is: steady over the clip; the glitch holds while the leak
    sprays; the failure backs off from the fire."""
    end = 6.2

    def plain(tt):
        return smooth(tt / end) * 0.7 + 0.3 * min(1.0, tt / end)
    if variant == "glitch":
        if t < LEAK + 0.2:
            return plain(t)
        held = plain(LEAK + 0.2)
        if t < VALVE + 0.3:
            return held
        return min(1.0, held + (plain(t - (VALVE + 0.1 - LEAK)) - held))
    if variant == "failure" and t >= IGNITE:
        at = plain(IGNITE)
        back = smooth((t - IGNITE) / 1.6)
        return max(0.08, at - 0.4 * back)
    return plain(t)


def camera(cam, variant, n):
    rnd = random.Random(4)
    for f in range(n + 1):
        t = f / FPS
        loc, aim, lens = along(progress(variant, t))
        if variant == "failure" and t >= BURST:
            # the blast's shock on the camera: a jolt, settling
            k = math.exp(-(t - BURST) / 0.35)
            loc = loc + Vector((rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1))) * 0.25 * k
        cam.location = loc
        cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)


# --- building ---------------------------------------------------------------------------------

def build(variant):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    root, lamps = style_tests.build_scene()
    lift = root.location.z
    style_tests.look_clean()
    old_vent = bpy.data.objects.get("lox-vent")
    if old_vent:
        bpy.data.objects.remove(old_vent, do_unlink=True)     # puffs here, not the old volume
    cam = style_tests.camera(location=tuple(PATH[0][0]), target=tuple(PATH[0][1]), lens=PATH[0][2])
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(DURATION[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    camera(cam, variant, n)

    rest = root.matrix_world.copy()
    bottom, top = juno1.LOX_TANK
    level = bpy.data.materials["juno1-paint"].node_tree.nodes["frost_level"].outputs[0]
    for f in range(n + 1):
        t = f / FPS
        level.default_value = bottom - 0.4 + (top - bottom + 0.4) * fill(variant, t)
        level.keyframe_insert("default_value", frame=f)

    pcol = common.collection("puffs")
    vapour = puffs.material("puff-vapour", density=1.6, noise_scale=1.8)
    jet = puffs.material("puff-jet", density=7.0)
    smoke = puffs.material("puff-smoke", density=3.0, white=(0.55, 0.52, 0.48), dark=(0.05, 0.045, 0.04))
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.3, 0.03))
    rnd = random.Random(21)
    wind = Vector((0.7, 0.25, 0.0))
    cam_dir = (PATH[0][0] - Vector((0, 0, 0))).normalized()
    cam_angle = math.atan2(cam_dir.y, cam_dir.x)

    # vapour rolling off the frosted skin, sinking (on the camera's side, where it's seen)
    for f in range(n + 1):
        t = f / FPS
        lvl = bottom + (top - bottom) * fill(variant, t)
        if lvl - bottom < 0.4 or (variant == "failure" and t >= BURST):
            continue
        for _ in range(1):
            a = cam_angle - ROCKET_TURN + rnd.uniform(-1.9, 1.9)
            z = rnd.uniform(bottom, lvl)
            local = Vector((math.cos(a) * juno1.BODY_R * 1.02, math.sin(a) * juno1.BODY_R * 1.02, z))
            at = rest @ local
            out = (at - rest.translation)
            out.z = 0
            out.normalize()
            puffs.emit(pcol, vapour, f"skin-{f:03d}-{_}", f, range(f, n + 1),
                       lambda age, at=at, out=out: at + out * (0.25 * age + 0.1) + Vector((0, 0, -0.7 * age)) + wind * 0.2 * age,
                       lambda age: 0.18 + 0.55 * math.sqrt(min(age, 1.6) / 1.6),
                       lambda age: min(1.0, age / 0.15) * max(0.0, 0.4 * (1 - age / 1.6)))

    # the vent, once the tank's nearly full: a plume out of the side, drooping as it cools the air
    vs = vent_start(variant)
    vent = rest @ Vector((-0.88, -0.25, 8.0))
    vent_dir = (rest.to_3x3() @ Vector((-1.0, -0.3, 0.0))).normalized()
    if vs is not None:
        for f in range(int(vs * FPS), n + 1):
            if variant == "failure" and f / FPS >= BURST:
                break
            ramp = min(1.0, (f / FPS - vs) / 0.6)
            puffs.emit(pcol, vapour, f"vent-{f:03d}", f, range(f, n + 1),
                       lambda age, d=vent_dir: vent + d * (2.4 * (1 - math.exp(-age / 0.35))) + Vector((0, 0, -0.45 * age * age)) + wind * 0.5 * age,
                       lambda age: 0.18 + 1.0 * math.sqrt(min(age, 2.5) / 2.5),
                       lambda age, r=ramp: r * min(1.0, age / 0.08) * max(0.0, 0.8 * (1 - age / 2.2)))

    # the leak: a jet of oxygen out of the coupling, across the stand, spreading as it falls
    coupling = bpy.data.objects["pad-lox-coupling"].location.copy()   # (no parent; its matrix may be stale)
    away = Vector((coupling.x, coupling.y, 0)).normalized()
    across = Vector((-away.y, away.x, 0))
    for f in range(n + 1):
        t = f / FPS
        if not leaking(variant, t):
            continue
        strength = min(1.0, (t - LEAK) / 0.15)
        if variant == "glitch":
            strength *= max(0.0, min(1.0, (VALVE - t) / 0.2))        # the valve shutting
        for k in range(5):
            # a jet: small puffs shot out fast and far in a narrow cone, slowing, spreading and
            # sinking as the cold gas mixes into the air
            d = (away * 0.85 + across * rnd.uniform(-0.12, 0.12) + Vector((0, 0, rnd.uniform(-0.05, 0.12)))).normalized()
            reach = 7.0 * strength * rnd.uniform(0.8, 1.1)
            sub = k / 5 / FPS                       # spread through the frame, not in a clump
            puffs.emit(pcol, jet, f"leak-{f:03d}-{k}", f, range(f, n + 1),
                       lambda age, d=d, r=reach, sub=sub: _ground(coupling + d * (r * (1 - math.exp(-(age + sub) / 0.35))) + Vector((0, 0, -0.5 * age * age)) + wind * 0.3 * age),
                       lambda age: 0.07 + 1.1 * math.sqrt(min(age, 1.6) / 1.6),
                       lambda age, s=strength: s * min(1.0, age / 0.03) * max(0.0, 0.85 * (1 - age / 1.6)))

    if variant == "failure":
        pad_fire(rest, coupling, away, pcol, fire, smoke, n, rnd)
        fb = int(round(BURST * FPS))
        launch_clip.break_up(Standing(n), root, lift, common.collection("exhaust"), pcol, smoke, fire, n,
                             fb=fb, rise=0.9, blast_y=1000)

    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    return root


def _ground(p):
    if p.z < 0.25:
        p = p.copy()
        p.z = 0.25
    return p


def pad_fire(rest, coupling, away, pcol, fire, smoke, n, rnd):
    """The spill burning under the tail: flames on the pool, climbing the tail, black smoke; its
    light flickering on the rocket and the stand."""
    light = bpy.data.lights.new("pad-fire-light", "POINT")
    light.color = (1.0, 0.45, 0.12)
    light.shadow_soft_size = 1.0
    light.volume_factor = 0.2
    lo = bpy.data.objects.new("pad-fire-light", light)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = coupling + Vector((0, 0, 1.0)) + away * 1.0
    f0 = int(round(IGNITE * FPS))
    fb = int(round(BURST * FPS))
    for f in range(n + 1):
        t = f / FPS
        grow = 0.0 if f < f0 else min(1.0, (t - IGNITE) / 1.0)
        light.energy = 0 if f < f0 else 30000 * grow * (0.8 + 0.4 * rnd.random()) if f < fb else 9000 * (0.8 + 0.4 * rnd.random())
        light.keyframe_insert("energy", frame=f)
        if f < f0:
            continue
        for k in range(1 + int(3 * grow)):
            # on the pool, spreading from the coupling; some licking up the tail
            r = rnd.uniform(0, 0.6 + 2.6 * grow)
            a = rnd.uniform(0, 2 * math.pi)
            base = coupling + away * 0.8 + Vector((math.cos(a) * r, math.sin(a) * r, -coupling.z + 0.3))
            if f < fb and rnd.random() < 0.35 * grow:
                base = rest @ Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.4, 3.0) * grow))
            rise = rnd.uniform(2.0, 3.5)
            puffs.emit(pcol, fire, f"padfire-{f:03d}-{k}", f, range(f, n + 1),
                       lambda age, b=base, r=rise: b + Vector((0.3 * age, 0.1 * age, r * age)),
                       lambda age: 0.35 + 1.2 * math.sqrt(min(age, 1.5) / 1.5),
                       lambda age: min(1.0, age / 0.05) * max(0.0, 0.85 * (1 - age / 2.2)),
                       lambda age: min(0.85, age / 0.7),
                       lambda age: max(0.0, 1.0 - age / 0.55))


# --- sidecars and rendering ------------------------------------------------------------------

def sidecar(variant):
    vs = vent_start(variant)
    cues = [dict(at=FILL[0], sound="fueling", loop=True,
                 until=round(LEAK if variant != "success" else FILL[0] + FILL[1], 2), fade=0.4)]
    if variant == "success":
        cues.append(dict(at=REVEAL["success"] + 0.05, sound="radio-go-for-launch"))
    if variant == "glitch":
        cues.append(dict(at=REVEAL["glitch"] + 0.05, sound="radio-pad-glitch"))
        done = RESUME + (1 - fill("glitch", RESUME - 0.01)) * FILL[1]
        cues.append(dict(at=RESUME, sound="fueling", loop=True, until=round(done, 2), fade=0.4))
    if variant == "failure":
        cues.append(dict(at=REVEAL["failure"] + 0.05, sound="radio-pad-fire"))
        cues.append(dict(at=BURST, sound="explosion-debris"))
    if vs is not None and variant != "failure":
        cues.append(dict(at=round(vs, 2), sound="vent", loop=True))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=DURATION[variant], revealAt=REVEAL[variant], cues=cues)


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in DURATION:
        path = CLIPS / f"{CLIP}-{v}.json"
        path.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8")
        print("wrote", path)


def render_frames(variant, first=None, last=None):
    launch_clip.render_frames(variant, first, last, clip=CLIP)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--sidecars" in argv:
        write_sidecars()
        sys.exit(0)
    variant = argv[0] if argv else "success"
    build(variant)
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, FRAMES.parent / "previews" / "prep" / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        render_frames(variant, *(nums + [None, None])[:2])
