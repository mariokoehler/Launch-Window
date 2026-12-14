"""The Proton's pad clips at Site 81 (Zond 5's: `soyuz-l1-launch-preparations`, `-countdown`, `-launch`;
the other Proton missions' through `PREFIX`). Morning daylight. (shots/zond-5.md)
- preparations: the service tower is gone; the Proton stands in its supports, the mast's arms in;
  fuelling with storable propellants: nothing frosts, the vents breathe thin reddish-brown wisps (the
  oxidizer's nitrogen dioxide). Glitch: a leak at a fill coupling, a brown jet, the valve shut.
  Failure: the leak reaches the fuel: a hypergolic fire, the pad explosion, a brown cloud.
- countdown: the mast swings back from the rocket; close on the six engines; the wide shot.
  Glitch: the mast stops part way, then goes on. Failure: a rough early start, the pad explosion.
- launch: the six engines light, the cloud pours out of the pit's far end, reddish; it climbs.
  Glitch: a thrust hiccup. Failure: the engines die, it coasts and turns, range safety.

    blender -b --python assets-raw/3d/scripts/proton_<prep|countdown|launch>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/proton_pad.py -- --sidecars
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
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import launch_prep_clip  # noqa: E402
import proton  # noqa: E402
import puffs  # noqa: E402
import r7_fx  # noqa: E402
import site81  # noqa: E402
import sputnik_launch  # noqa: E402
import style_tests  # noqa: E402
import wreck  # noqa: E402

FPS = 30
CLIPS = launch_prep_clip.CLIPS
PREFIX = os.environ.get("LW_PREFIX", "soyuz-l1")
WIDE = (Vector((-60.0, -112.0, 4.0)), Vector((8.0, 0.0, 26.0)), 30.0)
GROUPS = (("s1", ("proton-s1",), 9000), ("s2", ("proton-s2",), 5000), ("s3", ("proton-s3",), 2500),
          ("top", ("proton-blockd", "proton-fairing", "proton-sas", "soyuz"), 1500))


def mats():
    no2 = puffs.material("puff-no2", density=1.4, white=(0.62, 0.36, 0.2), dark=(0.35, 0.18, 0.1), noise_scale=1.6)
    jet = puffs.material("puff-no2-jet", density=5.0, white=(0.6, 0.33, 0.18), dark=(0.35, 0.18, 0.1))
    smoke = puffs.material("puff-smoke", density=3.0, white=(0.5, 0.36, 0.28), dark=(0.12, 0.07, 0.05))
    fire = puffs.material("puff-fire", density=4.0, white=(0.25, 0.15, 0.1), dark=(0.06, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.35, 0.05))
    return no2, jet, smoke, fire


def scene(cam):
    proton.PLAIN = "model"                          # (no payload on the pad: the model's own planetary fairing)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    lift = site81.build(common.collection("site81"))
    root = proton.build(common.collection("proton"))
    root.location.z = lift
    style_tests.look_clean()
    old = bpy.data.objects.get("lox-vent")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    c = style_tests.camera(location=tuple(cam[0]), target=tuple(cam[1]), lens=cam[2])
    c.data.clip_end = site81.site81_model.CLIP_END if site81.MODEL else 6000
    bpy.context.view_layer.update()
    return root, lift, c


def vent_points(rest):
    pts = []
    for a, z in ((math.radians(-60), proton.S2[1] - 1.0), (math.radians(120), proton.S3[1] - 0.8), (math.radians(-110), 19.0)):
        out = Vector((math.cos(a), math.sin(a), 0.0))
        r = proton.CORE_R + 0.05 if z > 20 else proton.OUT_AT + proton.OUT_R
        pts.append((rest @ Vector((r * math.cos(a), r * math.sin(a), z)), (rest.to_3x3() @ out).normalized()))
    return pts


def vents(rest, col, mat, n, strength, fps=30, seed=4):
    rnd = random.Random(seed)
    for i, (at, d) in enumerate(vent_points(rest)):
        for f in range(n + 1):
            s = strength(f / fps)
            if s <= 0 or (f + i) % 3:
                continue
            j = Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.1, 0.1)))
            puffs.emit(col, mat, f"no2-{i}-{f:03d}", f, range(f, n + 1),
                       lambda age, at=at, d=d, j=j: at + (d + j) * (1.8 * (1 - math.exp(-age / 0.4))) + Vector((0.6, 0.25, 0.3)) * age,
                       lambda age: 0.2 + 0.8 * math.sqrt(min(age, 2.5) / 2.5),
                       lambda age, s=min(s, 1.4): s * min(1.0, age / 0.1) * max(0.0, 0.45 * (1 - age / 2.6)))


def flames(col, length=16.0):
    out = []
    for obj in proton.first_stage_exits():
        e = common.empty(f"{obj.name}-exit", col, obj, (0, 0, 0))
        exhaust.flame(e, col, nozzle_r=0.62, length=length, name=f"flame-{obj.name}")
        out.append(e)
    return out


def key_flames(exits, f, length):
    for k, e in enumerate(exits):
        l = length * (1 + 0.04 * math.sin(f * 1.7 + k))
        e.scale = (1.0, 1.0, max(l, 0.001))
        e.keyframe_insert("scale", frame=f)
        for c in e.children:
            c.hide_render = l < 0.01
            c.keyframe_insert("hide_render", frame=f)


class Standing:
    def __init__(self, lift):
        self.lift = lift

    def __call__(self, f):
        return Matrix.Translation((0, 0, self.lift))


# --- preparations --------------------------------------------------------------------------------

PREP_PATH = [
    (Vector((-62.0, -96.0, 3.0)), Vector((6.0, 0.0, 22.0)), 30.0),
    (Vector((-30.0, -48.0, 12.0)), Vector((2.0, 0.0, 28.0)), 34.0),
    (Vector((-16.0, -26.0, 34.0)), Vector((0.0, 0.0, 36.0)), 36.0),
]
LEAK_AT = Vector((3.4, -3.2, 2.4))


def build_prep(variant, n):
    root, lift, cam = scene(PREP_PATH[0])
    launch_prep_clip.PATH = PREP_PATH
    launch_prep_clip.camera(cam, variant, n)
    rest = root.matrix_world.copy()
    pcol = common.collection("puffs")
    no2, jet, smoke, fire = mats()
    burst = launch_prep_clip.BURST
    gone = (lambda t: t >= burst) if variant == "failure" else (lambda t: False)
    fill = launch_prep_clip.fill
    vents(rest, pcol, no2, n, lambda t: 0.0 if gone(t) else 0.3 + 0.9 * fill(variant, t))
    rnd = random.Random(21)
    away = Vector((0.4, -1.0, 0.1)).normalized()
    for f in range(n + 1):
        t = f / FPS
        if not launch_prep_clip.leaking(variant, t):
            continue
        s = min(1.0, (t - launch_prep_clip.LEAK) / 0.15)
        if variant == "glitch":
            s *= max(0.0, min(1.0, (launch_prep_clip.VALVE - t) / 0.2))
        for k in range(4):
            d = (away + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), rnd.uniform(-0.05, 0.1)))).normalized()
            sub = k / 4 / FPS
            puffs.emit(pcol, jet, f"leak-{f:03d}-{k}", f, range(f, n + 1),
                       lambda age, d=d, sub=sub, s=s: LEAK_AT + d * (8.0 * s * (1 - math.exp(-(age + sub) / 0.35))) + Vector((0, 0, -0.5 * age * age)),
                       lambda age: 0.1 + 1.4 * math.sqrt(min(age, 1.6) / 1.6),
                       lambda age, s=s: s * min(1.0, age / 0.03) * max(0.0, 0.8 * (1 - age / 1.6)))
    if variant == "failure":
        fb = int(round(burst * FPS))
        r7_fx.pad_fire(LEAK_AT + Vector((0, 0, -2.0)), pcol, fire, n, int(round(launch_prep_clip.IGNITE * FPS)), fb, rnd, spread=4.0)
        wreck.break_up(root, GROUPS, bpy.data.materials["proton-grey"], site81.COLLIDERS, Standing(lift), fb, n,
                       common.collection("exhaust"), pcol, smoke, fire, blast_z=10.0, rise=0.9, fireball=1.6,
                       shard_z=(4.0, 40.0), shard_r=2.2)
    bpy.context.scene.render.use_motion_blur = True
    bpy.context.scene.render.motion_blur_shutter = 0.5


def prep_sidecar(v):
    d = launch_prep_clip.sidecar(v)
    d["cues"] = [c for c in d["cues"] if c["sound"] != "vent"]           # no white venting roar: thin brown wisps
    return d


# --- countdown -----------------------------------------------------------------------------------

DURATION_C, REVEAL_C = countdown_clip.DURATION, countdown_clip.REVEAL
MAST = (0.5, 4.6)                 # slow enough that the glitch's stall (3.4 s) catches it at about 70%
HOLD = (3.4, 1.8)
EARLY, HARD = countdown_clip.EARLY, countdown_clip.HARD
MAST_SHOT = ((Vector((20.0, -20.0, 6.0)), Vector((6.0, -4.0, 30.0)), 28.0), (Vector((20.5, -20.5, 6.2)), Vector((5.5, -4.0, 30.0)), 30.0))
ENGINES = ((Vector((-9.0, -11.0, 0.5)), Vector((0.0, 0.0, 3.0)), 30.0), (Vector((-9.3, -11.4, 0.6)), Vector((0.0, 0.0, 3.2)), 32.0))
WIDE_SHOT = ((WIDE[0], WIDE[1], WIDE[2]), (WIDE[0], WIDE[1], WIDE[2]))


def build_countdown(variant, n):
    root, lift, cam = scene(WIDE)
    countdown_clip.SHOTS = {"success": [(0.0, MAST_SHOT), (2.6, ENGINES), (4.6, WIDE_SHOT)],
                            "glitch": [(0.0, MAST_SHOT), (2.6, ENGINES), (3.6, MAST_SHOT), (5.8, WIDE_SHOT)],
                            "failure": [(0.0, MAST_SHOT), (2.6, ENGINES), (4.6, WIDE_SHOT)]}
    countdown_clip.DURATION = DURATION_C
    countdown_clip.camera_shared(cam, variant, n)
    site81.swing_mast(MAST[0], MAST[1], n, hold=HOLD if variant == "glitch" else None)
    rest = root.matrix_world.copy()
    pcol = common.collection("puffs")
    no2, jet, smoke, fire = mats()
    blown = (lambda t: t >= HARD) if variant == "failure" else (lambda t: False)
    vents(rest, pcol, no2, n, lambda t: 0.0 if blown(t) else 1.0)
    if variant == "failure":
        col = common.collection("exhaust")
        exits = flames(col, length=8.0)
        rnd = random.Random(9)
        fe, fh = int(round(EARLY * FPS)), int(round(HARD * FPS))
        for f in range(n + 1):
            key_flames(exits, f, rnd.uniform(0.1, 0.9) if fe <= f < fh else 0.0)
        for f in range(fe, fh + 6):
            for side in range(3):
                a = rnd.uniform(0, 2 * math.pi)
                d = Vector((math.cos(a), math.sin(a), 0.2)).normalized()
                puffs.emit(pcol, fire if side == 0 else smoke, f"early-{f:03d}-{side}", f, range(f, n + 1),
                           lambda age, d=d: Vector((0, 0, 1.0)) + d * (8.0 * (1 - math.exp(-age / 0.5))) + Vector((0, 0, 1.0 * age)),
                           lambda age: 0.9 + 2.4 * math.sqrt(min(age, 2.0) / 2.0),
                           lambda age: min(1.0, age / 0.06) * max(0.0, 0.8 * (1 - age / 2.4)),
                           (lambda age: min(0.8, age / 0.8)) if side == 0 else (lambda age: 0.55),
                           (lambda age: max(0.0, 1.0 - age / 0.5)) if side == 0 else None)
        wreck.break_up(root, GROUPS, bpy.data.materials["proton-grey"], site81.COLLIDERS, Standing(lift), fh, n, col, pcol,
                       smoke, fire, blast_z=4.0, rise=0.9, fireball=1.6, shard_z=(4.0, 40.0), shard_r=2.2)
    bpy.context.scene.render.use_motion_blur = True
    bpy.context.scene.render.motion_blur_shutter = 0.5


def countdown_sidecar(v):
    cues = [dict(at=0.15, sound="radio-guidance-internal"), dict(at=MAST[0], sound="servo")]
    if v == "glitch":
        cues += [dict(at=REVEAL_C["glitch"] + 0.05, sound="radio-countdown-hold"), dict(at=HOLD[0] + HOLD[1], sound="servo")]
    if v == "failure":
        cues += [dict(at=HARD, sound="explosion-debris"), dict(at=HARD + 0.15, sound="radio-cutoff")]
    return dict(duration=DURATION_C[v], revealAt=REVEAL_C[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- launch --------------------------------------------------------------------------------------

def build_launch(variant, n):
    root, lift, cam = scene(WIDE)
    site81.swing_mast(0.0, 0.0, n)
    launch_clip.CG = proton.CG
    launch_clip.ACCEL = 4.5
    across = tuple(cam.matrix_world.to_3x3().col[0])[:2]
    flight = sputnik_launch.Flight(variant, across)
    col = common.collection("exhaust")
    exits = flames(col)
    light = bpy.data.lights.new("flame-light", "POINT")
    light.color = (1.0, 0.5, 0.18)
    light.shadow_soft_size = 3.0
    light.volume_factor = 0.25
    lo = bpy.data.objects.new("flame-light", light)
    col.objects.link(lo)
    lo.parent = root
    lo.location = (0, 0, -3.0)
    cloud = r7_fx.pit_cloud(col)
    cmat = cloud.data.materials[0]
    for nd in cmat.node_tree.nodes:
        if nd.type == "TEX_NOISE":
            nd.noise_dimensions = "4D"
    noises = [nd for nd in cmat.node_tree.nodes if nd.type == "TEX_NOISE"]
    glow_in = next(nd for nd in cmat.node_tree.nodes if nd.type == "MAP_RANGE" and abs(nd.inputs["To Min"].default_value - 2.2) < 1e-6)
    # the Proton's exhaust cloud has a reddish cast
    for nd in cmat.node_tree.nodes:
        if nd.type == "VOLUME_PRINCIPLED" or nd.type == "PRINCIPLED_VOLUME":
            nd.inputs["Color"].default_value = (0.9, 0.78, 0.68, 1)
    no2, jet, smoke, fire = mats()
    steam = puffs.material("puff-steam-red", density=5.0, white=(0.88, 0.76, 0.66))
    pcol = common.collection("puffs")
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
        key_flames(exits, f, length)
        light.energy = 5.0e5 * (s["thrust"] if whole else 0.0) * flick
        light.keyframe_insert("energy", frame=f)
        grow = 0.0 if t < launch_clip.IGNITE else 0.15 + 0.85 * (1 - math.exp(-(t - launch_clip.IGNITE) / 1.4))
        cloud.scale = (max(grow, 0.001),) * 3
        cloud.keyframe_insert("scale", frame=f)
        cloud.hide_render = grow < 0.01
        cloud.keyframe_insert("hide_render", frame=f)
        for nd in noises:
            launch_clip.key_node_input(nd.inputs["W"], t * 0.3, f)
        launch_clip.key_node_input(glow_in.inputs["To Min"], 2.2 * s["thrust"] * max(0.1, 1 - s["base"].z / 20) if whole else 0.0, f)
        follow = launch_clip.smooth((t - launch_clip.RELEASE - 0.3) / 1.4)
        aim = WIDE[1] + Vector((0, 0, 0.8 * s["base"].z * follow))
        cam.rotation_euler = (aim - WIDE[0]).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = WIDE[2] + 6 * launch_clip.smooth((t - 3.0) / 3.0)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    exit_ = common.empty("proton-exit", col, root, (0, 0, -1.0))
    if variant == "failure":
        fb = int(round(launch_clip.BREAKUP * FPS))
        wreck_at = wreck.break_up(root, GROUPS, bpy.data.materials["proton-grey"], site81.COLLIDERS,
                                  lambda f: flight.matrix(f, lift), fb, n, col, pcol, smoke, fire, blast_z=18.0, fireball=1.8,
                                  shard_z=(4.0, 40.0), shard_r=2.2)
        sputnik_launch.CAM_AT, sputnik_launch.CAM_AIM = WIDE[0], WIDE[1]
        sputnik_launch.follow_wreckage(flight, cam, wreck_at, n, fb)
    launch_clip.trail(flight, exit_, pcol, steam, n, soot=smoke)
    if site81.MODEL:                                      # (the user's pad: its parts at lift-off, the cloud out of both trenches)
        site81.site81_model.key_liftoff(lambda f: flight.matrix(f, lift).translation.z - lift, n)
        site81.site81_model.trench_clouds(cloud)
    for fc in puffs._fcurves(root) + puffs._fcurves(cam):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    bpy.context.scene.render.use_motion_blur = True
    bpy.context.scene.render.motion_blur_shutter = 0.5


# --- sidecars, entry -----------------------------------------------------------------------------

def write_sidecars(prefix=PREFIX):
    CLIPS.mkdir(parents=True, exist_ok=True)
    repo = Path(__file__).resolve().parents[3]
    for v in ("success", "glitch", "failure"):
        out = {f"{prefix}-launch-preparations": prep_sidecar(v), f"{prefix}-countdown": countdown_sidecar(v)}
        game = repo / "assets-raw" / "replay" / "drawn-sidecars" / f"{prefix}-launch-{v}.json"
        if not game.exists():
            game = repo / "assets-raw" / "replay" / "drawn-sidecars" / f"launch-{v}.json"
        out[f"{prefix}-launch"] = json.loads(game.read_text(encoding="utf-8"))
        for name, d in out.items():
            p = CLIPS / f"{name}-{v}.json"
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    durations = {"launch-preparations": launch_prep_clip.DURATION, "countdown": DURATION_C, "launch": launch_clip.DURATION}
    builders = {"launch-preparations": (build_prep, (3.0, 400.0)), "countdown": (build_countdown, (2.0, 400.0)),
                "launch": (build_launch, (20.0, 400.0))}
    build, vr = builders[which]
    launch_clip.VOLUME_RANGE = vr
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(durations[which][variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    build(variant, n)
    sc.frame_start, sc.frame_end = 0, n
    clip = f"{PREFIX}-{which}"
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
