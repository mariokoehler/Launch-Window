"""The N1's pad clips at Site 110 (`n1-launch-preparations`, `-countdown`, `-launch`), for the 7K-L3's Moon flights, which
flew on the Proton's pictures before (the user, 2027-01-01). Daylight. (shots/n1.md)
- preparations: the service tower at the rocket, its floors out; kerosene and liquid oxygen: white vapour from the vents.
  Glitch: a leak at a filling coupling on Block B, the valve shut. Failure: it catches fire, the rocket blows up.
- countdown: the 145 m tower turning away (slowly: a cut, and it's parked); the base; the wide shot.
  Glitch: the tower stops, then goes on. Failure: a rough early start, the explosion.
- launch: the thirty engines, the cloud out of the three trenches. Glitch: a thrust hiccup. Failure: the engines are shut
  down, it sinks back leaning onto the pad and blows up (as vehicle 5L did on 3 July 1969).

    blender -b --python assets-raw/3d/scripts/n1_<prep|countdown|launch>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/n1_pad.py -- --sidecars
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
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import launch_prep_clip  # noqa: E402
import n1  # noqa: E402
import puffs  # noqa: E402
import r7_fx  # noqa: E402
import site110  # noqa: E402
import sputnik_launch  # noqa: E402
import style_tests  # noqa: E402
import wreck  # noqa: E402

FPS = 30
CLIPS = launch_prep_clip.CLIPS
PREFIX = "n1"
WIDE = (Vector((-212.0, -96.0, 7.0)), Vector((4.0, 8.0, 59.0)), 31.0)
WIND = Vector((1.2, -0.3, 0.35))
ACCEL = 3.8


def mats():
    vapour = puffs.material("puff-vapour", density=2.2, noise_scale=1.4)
    jet = puffs.material("puff-vapour-jet", density=3.0)
    smoke = puffs.material("puff-smoke", density=2.0, white=(0.5, 0.47, 0.44), dark=(0.06, 0.055, 0.05))
    fire = puffs.material("puff-fire", density=3.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.33, 0.04))
    return vapour, jet, smoke, fire


def scene(cam, turn=site110.AWAY, fronts=1.0):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    site110.build(common.collection("site110"))
    site110.tower(turn, fronts)
    root = n1.build(common.collection("n1"))
    style_tests.look_clean()
    old = bpy.data.objects.get("lox-vent")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    c = style_tests.camera(location=tuple(cam[0]), target=tuple(cam[1]), lens=cam[2])
    c.data.clip_start = 0.5
    c.data.clip_end = site110.CLIP_END
    bpy.context.view_layer.update()
    return root, c


VENTS = ((200.0, 7.05, 16.0), (262.0, 5.9, 22.5), (215.0, 4.6, 45.5), (250.0, 3.5, 61.2))      # (azimuth, radius, height)


def vents(col, mat, n, strength, seed=4):
    rnd = random.Random(seed)
    for i, (az, r, z) in enumerate(VENTS):
        a = math.radians(az)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        at = d * r + Vector((0, 0, z))
        big = 1.0 if i < 2 else 0.7
        for f in range(n + 1):
            s = strength(f / FPS)
            if s <= 0:
                continue
            j = Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), rnd.uniform(-0.12, 0.12)))
            puffs.emit(col, mat, f"lox-{i}-{f:03d}", f, range(f, n + 1),
                       lambda age, at=at, d=d, j=j, b=big: at + (d + j) * (5.5 * b * (1 - math.exp(-age / 0.4))) + WIND * age
                       + Vector((0, 0, -0.7 * age * age)),
                       lambda age, b=big: b * (0.3 + 1.9 * math.sqrt(min(age, 2.5) / 2.5)),
                       lambda age, s=min(s, 1.3): s * min(1.0, age / 0.1) * max(0.0, 0.6 * (1 - age / 2.6)))


class Plume:
    """A flame on each of Block A's thirty engines, and the one long flame they merge into below."""

    def __init__(self, col, length=17.0, merged=62.0, parent=None):
        self.each = []
        for o in n1.exits("A"):
            e = common.empty(f"{o.name}-flame", col, o, (0, 0, 0))
            exhaust.flame(e, col, nozzle_r=0.55, length=length, name=f"flame-{o.name}")
            self.each.append(e)
        e = common.empty("n1-merged", col, parent or bpy.data.objects["N1_BlockA"], (0, 0, -5.0))
        exhaust.flame(e, col, nozzle_r=5.2, length=merged, name="flame-merged")
        self.all = self.each + [e]

    def key(self, f, k, width=1.0):
        for i, e in enumerate(self.all):
            l = k * (1 + 0.05 * math.sin(f * 1.7 + i))
            e.scale = (width, width, max(l, 0.001))
            e.keyframe_insert("scale", frame=f)
            for c in e.children:
                c.hide_render = l < 0.01
                c.keyframe_insert("hide_render", frame=f)


def blow_up(root, flight_matrix, fb, n, pcol, smoke, fire, blast_z):
    # (a collection of its own: common.collection empties one that exists, and "exhaust" holds the flames and the cloud)
    skin = common.material("n1-shard", (0.8, 0.8, 0.78), roughness=0.5)
    return wreck.break_up(root, n1.GROUPS, skin, site110.COLLIDERS, flight_matrix, fb, n, common.collection("wreck"), pcol,
                          smoke, fire, blast_z=blast_z, rise=0.6, fireball=4.0, shard_z=(6.0, 70.0), shard_r=5.0)


def more_fire(at, pcol, fire, smoke, fb, n, seed=31):
    """Two thousand tonnes of kerosene and oxygen: the fireball wreck.break_up draws is a small rocket's, so a bigger one
    rolls up round it and out over the deck."""
    rnd = random.Random(seed)
    for j in range(46):
        a = rnd.uniform(0, 2 * math.pi)
        up = rnd.uniform(0.0, 1.0)
        d = Vector((math.cos(a) * (1 - 0.6 * up), math.sin(a) * (1 - 0.6 * up), 0.15 + 1.1 * up))
        reach = rnd.uniform(14.0, 40.0)
        size = rnd.uniform(6.0, 11.0)
        born = fb + int(rnd.uniform(0, 7))
        puffs.emit(pcol, fire, f"big-{j:02d}", born, range(born, n + 1),
                   lambda age, d=d, r=reach: at + d * r * (1 - math.exp(-age / 0.55)) + Vector((0, 0, 7.0 * age)),
                   lambda age, s=size: s * (0.35 + 0.9 * (1 - math.exp(-age / 0.5))) + 1.5 * age,
                   lambda age: min(1.0, 0.5 + age / 0.08) * max(0.0, 1.0 - 0.16 * age),
                   lambda age: min(0.85, age / 1.8), lambda age: max(0.0, 1.0 - age / 1.5))


def blur():
    bpy.context.scene.render.use_motion_blur = True
    bpy.context.scene.render.motion_blur_shutter = 0.5


# --- preparations --------------------------------------------------------------------------------

PREP_PATH = [
    (Vector((-118.0, -168.0, 7.0)), Vector((4.0, 14.0, 62.0)), 25.0),
    (Vector((-66.0, -92.0, 16.0)), Vector((2.0, 6.0, 46.0)), 29.0),
    (Vector((-36.0, -52.0, 30.0)), Vector((0.0, 2.0, 40.0)), 30.0),
]
LEAK_AT = Vector((2.1, -4.9, 38.5))             # (a filling coupling on Block B, in the middle of the picture when it leaks)


def build_prep(variant, n):
    root, cam = scene(PREP_PATH[0], turn=0.0, fronts=0.0)
    launch_prep_clip.PATH = PREP_PATH
    launch_prep_clip.camera(cam, variant, n)
    pcol = common.collection("puffs")
    vapour, jet, smoke, fire = mats()
    burst = launch_prep_clip.BURST
    gone = (lambda t: t >= burst) if variant == "failure" else (lambda t: False)
    vents(pcol, vapour, n, lambda t: 0.0 if gone(t) else 0.35 + 0.9 * launch_prep_clip.fill(variant, t))
    rnd = random.Random(21)
    away = Vector((0.72, -0.69, 0.05)).normalized()
    for f in range(n + 1):
        t = f / FPS
        if not launch_prep_clip.leaking(variant, t):
            continue
        s = min(1.0, (t - launch_prep_clip.LEAK) / 0.15)
        if variant == "glitch":
            s *= max(0.0, min(1.0, (launch_prep_clip.VALVE - t) / 0.2))
        for k in range(4):
            d = (away + Vector((rnd.uniform(-0.14, 0.14), rnd.uniform(-0.14, 0.14), rnd.uniform(-0.05, 0.12)))).normalized()
            sub = k / 4 / FPS
            puffs.emit(pcol, jet, f"leak-{f:03d}-{k}", f, range(f, n + 1),
                       lambda age, d=d, sub=sub, s=s: LEAK_AT + d * (23.0 * s * (1 - math.exp(-(age + sub) / 0.4))) + Vector((0, 0, -1.2 * age * age)),
                       lambda age: 0.4 + 4.6 * math.sqrt(min(age, 1.6) / 1.6),
                       lambda age, s=s: s * min(1.0, age / 0.03) * max(0.0, 0.85 * (1 - age / 1.6)))
    if variant == "failure":
        fb = int(round(burst * FPS))
        fi = int(round(launch_prep_clip.IGNITE * FPS))
        for f in range(fi, fb + 8):                       # the jet catches fire, and the fire climbs the side
            k = min(1.0, (f - fi) / 20)
            for j in range(3):
                off = Vector((rnd.uniform(-1.5, 2.5), rnd.uniform(-1.6, 0.4), rnd.uniform(-2.5, 2.0))) * (0.5 + k)
                puffs.emit(pcol, fire, f"jetfire-{f:03d}-{j}", f, range(f, n + 1),
                           lambda age, off=off: LEAK_AT + away * 1.5 + off + away * 4.0 * age + Vector((0, 0, 7.0 * age)),
                           lambda age, k=k: (0.8 + 1.0 * k) + 2.2 * math.sqrt(min(age, 1.5) / 1.5),
                           lambda age: min(1.0, age / 0.06) * max(0.0, 0.95 - 0.6 * age),
                           lambda age: min(0.9, age / 0.9), lambda age: max(0.0, 1.0 - age / 0.7))
        blow_up(root, lambda f: Matrix(), fb, n, pcol, smoke, fire, 22.0)
        more_fire(Vector((0, 0, 20)), pcol, fire, smoke, fb, n)
    blur()


# --- countdown -----------------------------------------------------------------------------------

DURATION_C, REVEAL_C = countdown_clip.DURATION, countdown_clip.REVEAL
HOLD = (3.4, 1.8)                 # the glitch: the tower stops, for this long
EARLY, HARD = countdown_clip.EARLY, countdown_clip.HARD
TURN_FROM, TURN_RATE = 40.0, 3.4  # degrees, degrees a second (the column runs on a circle of 60 m: 3.6 m/s)
TOWER_SHOT = ((Vector((-34.0, -196.0, 6.0)), Vector((12.0, 10.0, 62.0)), 27.0), (Vector((-37.0, -193.0, 6.5)), Vector((13.0, 10.0, 62.0)), 27.5))
BASE_SHOT = ((Vector((-27.0, -22.0, 5.0)), Vector((0.0, 0.0, 9.0)), 27.0), (Vector((-26.0, -23.5, 5.2)), Vector((0.0, 0.0, 9.3)), 28.5))
WIDE_SHOT = (WIDE, WIDE)


def build_countdown(variant, n):
    root, cam = scene(WIDE)
    wide = 5.8 if variant == "glitch" else 4.6
    countdown_clip.SHOTS = {"success": [(0.0, TOWER_SHOT), (2.6, BASE_SHOT), (4.6, WIDE_SHOT)],
                            "glitch": [(0.0, TOWER_SHOT), (2.6, BASE_SHOT), (3.6, TOWER_SHOT), (5.8, WIDE_SHOT)],
                            "failure": [(0.0, TOWER_SHOT), (2.6, BASE_SHOT), (4.6, WIDE_SHOT)]}
    countdown_clip.camera_shared(cam, variant, n)
    fw = int(round(wide * FPS))
    for f in range(n + 1):
        t = f / FPS
        if variant == "glitch" and t > HOLD[0]:
            t = max(HOLD[0], t - HOLD[1])
        site110.tower(site110.AWAY if f >= fw else TURN_FROM + TURN_RATE * t, 1.0, frame=f)
    for fc in puffs._fcurves(bpy.data.objects["S110_Tower"]):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"                 # (a cut in time at the wide shot: no blur across it)
    pcol = common.collection("puffs")
    vapour, jet, smoke, fire = mats()
    blown = (lambda t: t >= HARD) if variant == "failure" else (lambda t: False)
    vents(pcol, vapour, n, lambda t: 0.0 if blown(t) else 1.0)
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
                           lambda age, d=d: Vector((0, 0, 2.0)) + d * (8.5 + 14.0 * (1 - math.exp(-age / 0.5))) + Vector((0, 0, 2.5 * age)),
                           lambda age: 1.8 + 5.0 * math.sqrt(min(age, 2.0) / 2.0),
                           lambda age: min(1.0, age / 0.06) * max(0.0, 0.8 * (1 - age / 2.4)),
                           (lambda age: min(0.8, age / 0.8)) if side < 2 else (lambda age: 0.55),
                           (lambda age: max(0.0, 1.0 - age / 0.5)) if side < 2 else None)
        blow_up(root, lambda f: Matrix(), fh, n, pcol, smoke, fire, 6.0)
        more_fire(Vector((0, 0, 10)), pcol, fire, smoke, fh, n)
    blur()


def countdown_sidecar(v):
    cues = [dict(at=0.15, sound="radio-guidance-internal"), dict(at=0.0, sound="servo")]
    if v == "glitch":
        cues += [dict(at=REVEAL_C["glitch"] + 0.05, sound="radio-countdown-hold"), dict(at=HOLD[0] + HOLD[1], sound="servo")]
    if v == "failure":
        cues += [dict(at=HARD, sound="explosion-debris"), dict(at=HARD + 0.15, sound="radio-cutoff")]
    return dict(duration=DURATION_C[v], revealAt=REVEAL_C[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- launch --------------------------------------------------------------------------------------

def build_launch(variant, n):
    root, cam = scene(WIDE)
    launch_clip.CG, launch_clip.ACCEL = n1.CG, ACCEL
    launch_clip.DRIFT = (1.2, 2.6)                     # (the dead rocket leans, slowly: it's 105 m tall)
    across = tuple(cam.matrix_world.to_3x3().col[0])[:2]
    flight = sputnik_launch.Flight(variant, across)
    col = common.collection("exhaust")
    plume = Plume(col)
    light = bpy.data.lights.new("flame-light", "POINT")
    light.color = (1.0, 0.5, 0.18)
    light.shadow_soft_size = 8.0
    light.volume_factor = 0.25
    lo = bpy.data.objects.new("flame-light", light)
    col.objects.link(lo)
    lo.parent = root
    lo.location = (0, 0, -9.0)
    k = 1.55
    cloud = exhaust.pad_cloud(col, r7_fx.pit_lobes(k), density=1.5, size=(380 * k, 90 * k, 84 * k), center=(80 * k, 0, 12 * k),
                              glow_at=(0, 0, -5.0), glow_radius=26.0, glow=2.2, noise_scale=0.2, billow=1.1)
    cmat = cloud.data.materials[0]
    noises = [nd for nd in cmat.node_tree.nodes if nd.type == "TEX_NOISE"]
    for nd in noises:
        nd.noise_dimensions = "4D"
    glow_in = next(nd for nd in cmat.node_tree.nodes if nd.type == "MAP_RANGE" and abs(nd.inputs["To Min"].default_value - 2.2) < 1e-6)
    streams = site110.clouds(cloud)
    vapour, jet, smoke, fire = mats()
    steam = puffs.material("puff-steam", density=3.0, white=(0.86, 0.82, 0.76))
    pcol = common.collection("puffs")
    vents(pcol, vapour, n, lambda t: 1.0 if t < 1.2 else 0.0)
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
        light.energy = 3.0e6 * (s["thrust"] if whole else 0.0) * flick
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
        follow = launch_clip.smooth((t - launch_clip.RELEASE - 0.3) / 1.4)
        aim = WIDE[1] + Vector((0, 0, 0.55 * s["base"].z * follow))
        cam.rotation_euler = (aim - WIDE[0]).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("rotation_euler", frame=f)
    if variant == "failure":
        fb = int(round(launch_clip.BREAKUP * FPS))
        blow_up(root, lambda f: flight.matrix(f, 0.0), fb, n, pcol, smoke, fire, 8.0)
        more_fire(Vector((0, 0, 12)), pcol, fire, smoke, fb, n)
    trail(flight, pcol, steam, smoke, n)
    for fc in puffs._fcurves(root) + puffs._fcurves(cam):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    blur()


def trail(flight, col, steam, smoke, n):
    """What hangs under the climbing rocket: pale exhaust from the merged flame's end; dark once the engines die."""
    rnd = random.Random(11)
    for f, s in enumerate(flight.states[:n + 1]):
        dead = flight.variant == "failure" and s["t"] >= launch_clip.FORK
        if not s["whole"] or s["t"] < launch_clip.RELEASE or (dead and s["rough"] <= 0):
            continue
        at = flight.matrix(f, 0.0) @ Vector((0, 0, -16.0))
        if dead:
            at = flight.matrix(f, 0.0) @ Vector((rnd.uniform(-5, 5), rnd.uniform(-5, 5), 0.5))
        elif at.z < 6.0:
            continue
        j = Vector((rnd.uniform(-2, 2), rnd.uniform(-2, 2), 0))
        puffs.emit(col, smoke if dead else steam, f"trail-{f:03d}", f, range(f, n + 1),
                   lambda age, at=at, j=j: at + j * (1 + age) + WIND * age + Vector((0, 0, -12.0 * (1 - math.exp(-age / 0.4)))),
                   lambda age: 3.5 + 7.0 * math.sqrt(min(age, 4.0) / 4.0),
                   lambda age: min(1.0, age / 0.1) * (0.8 - 0.4 * min(1.0, age / 3.5)),
                   (lambda age: 0.9) if dead else None)


# --- sidecars, entry -----------------------------------------------------------------------------

def write_sidecars():
    """The drawn clips' timing, as every other rocket's (the Proton's launch: the same beats)."""
    for v in ("success", "glitch", "failure"):
        launch = json.loads((CLIPS / f"soyuz-l1-launch-{v}.json").read_text(encoding="utf-8"))
        for which, d in (("launch-preparations", launch_prep_clip.sidecar(v)), ("countdown", countdown_sidecar(v)), ("launch", launch)):
            p = CLIPS / f"{PREFIX}-{which}-{v}.json"
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
            print("wrote", p)


def main(which):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    durations = {"launch-preparations": launch_prep_clip.DURATION, "countdown": DURATION_C, "launch": launch_clip.DURATION}
    build, vr = {"launch-preparations": (build_prep, (5.0, 500.0)), "countdown": (build_countdown, (5.0, 600.0)),
                 "launch": (build_launch, (40.0, 650.0))}[which]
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
