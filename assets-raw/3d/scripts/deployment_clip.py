"""Explorer 1's deployment (`explorer-1-deployment`), three variants, as frames.

    blender -b --python assets-raw/3d/scripts/deployment_clip.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/deployment_clip.py -- --sidecars

The story (shots/explorer-1.md, step 5), as Explorer 1 did it: no separation, the satellite was its last
stage's casing with the instruments on top. In orbit over the Earth, close beside it: the fourth
stage's motor burns out, the spent third stage (a ring of three motors) drifting away behind; spun
at 750 rpm, the four flexible whips of its turnstile antenna swing out and the spin holds them
there (NASA's description); the camera pulls back, the satellite small over the Earth.
- glitch: what really happened to Explorer 1: the whips flex and drain the spin's energy, and the
  spin about its long axis turns into a growing wobble (it ended in a flat tumble); the radio
  reports the attitude drifting.
- failure: the spent third stage, its motors tailing off, drifts back into the satellite: a
  knock, and it tumbles away.
In a frame that falls with the satellite: no gravity, the Earth turning slowly beneath.
"""
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import craft_models  # noqa: E402
import earth  # noqa: E402
import exhaust  # noqa: E402
import juno1  # noqa: E402
import launch_clip  # noqa: E402
import launch_prep_clip  # noqa: E402
import puffs  # noqa: E402
import style_tests  # noqa: E402

CLIP = "explorer-1-deployment"
CLIPS = launch_prep_clip.CLIPS
FPS = 30
DURATION = {"success": 6.6, "glitch": 7.0, "failure": 7.0}
REVEAL = {"success": 2.8, "glitch": 3.3, "failure": 2.6}
BURNOUT = 1.1
WHIPS = (1.3, 2.4)       # the whips swing out
HIT = 2.3                # failure: the third stage reaches the satellite
SPIN = 750 / 60
ALTITUDE = 3.6e5
SUN = Vector((0.3, -0.45, 0.85))
ORBIT_RATE = math.radians(0.065)   # the Earth's apparent turn beneath (rad/s): 7.6 km/s at 6,700 km
WHIP_LEN = 0.56
WHIP_AT = 1.05           # metres up the satellite from its base: where the whips are hinged

launch_clip.VOLUME_RANGE = (0.5, 120.0)


def smooth(x):
    return launch_clip.smooth(x)


def build_satellite(col):
    """Explorer 1 alone (the satellite and its spent motor), its axis along +X (its way round),
    with the four whips on hinges, and the third stage's ring of three motors behind it."""
    root = juno1.build(common.collection("juno1"))
    bpy.context.view_layer.update()
    explorer = bpy.data.objects["juno1-explorer"]
    m = explorer.matrix_world.copy()
    explorer.parent = None
    explorer.matrix_world = m
    s3 = craft_models.juno1_stage3() if juno1.MODEL else None     # (the model's stage 3, kept for the cluster below)
    keep = {explorer} | set(explorer.children_recursive)
    for o in list(bpy.data.objects):
        if o.name.startswith("juno1") and o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    explorer.rotation_mode = "QUATERNION"
    explorer.matrix_world = Matrix.Rotation(math.pi / 2, 4, "Y")       # +Z (its nose) along +X
    steel = bpy.data.materials["juno1-steel"]
    hinges = []
    for k in range(4):
        a = k * math.pi / 2
        h = common.empty(f"whip-hinge{k}", col, explorer)
        h.location = (0.077 * math.cos(a), 0.077 * math.sin(a), WHIP_AT)
        h.rotation_mode = "XYZ"
        h.rotation_euler = (0, 0, a)
        rod = common.lathe([(0.0, 0.0), (0.004, 0.0), (0.003, WHIP_LEN), (0.0, WHIP_LEN)], 8)
        r = common.mesh_object(f"whip{k}", rod, col, steel, h)
        hinges.append(h)
    # the third stage: three motor tubes in a ring with two collars, a little behind the base
    cluster = common.empty("stage3", col)
    case = common.material("stage3-case", (0.55, 0.55, 0.53), roughness=0.4, metallic=0.85)
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 6
        tube = common.lathe([(0.0, 0.0), (0.075, 0.0), (0.075, 1.15), (0.06, 1.25), (0.0, 1.25)], 24)
        t = common.mesh_object(f"stage3-tube{k}", tube, col, case, cluster, smooth_angle=40)
        t.location = (0.17 * math.cos(a), 0.17 * math.sin(a), 0.0)
        bell = common.lathe([(0.03, 0.0), (0.05, -0.12), (0.045, -0.12), (0.025, 0.0)], 16)
        common.mesh_object(f"stage3-bell{k}", bell, col, bpy.data.materials["juno1-nozzle"], t)
    for zc in (0.15, 1.0):
        ring = common.lathe([(0.24, zc), (0.27, zc), (0.27, zc + 0.08), (0.24, zc + 0.08)], 32)
        common.mesh_object(f"stage3-collar{zc}", ring, col, case, cluster)
    cluster.rotation_mode = "QUATERNION"
    cluster.matrix_world = Matrix.Translation((-1.45, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    if juno1.MODEL:
        craft_models.juno1_satellite(explorer, hinges, cluster, s3)
    return explorer, hinges, cluster


def build(variant):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(DURATION[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    col = common.collection("deploy")
    cam = style_tests.camera(location=(1.3, -3.2, 0.7), target=(0.1, 0, 0), lens=35)
    globe = earth.build(common.collection("orbit"), SUN, altitude=ALTITUDE, clouds=0.8, over=(18.0, -48.0))
    air = bpy.data.objects["earth-atmosphere"]
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    explorer, hinges, cluster = build_satellite(col)

    # the Earth turning slowly beneath (the satellite going round)
    base_g, base_a = globe.matrix_world.copy(), air.matrix_world.copy()
    centre = globe.matrix_world.translation.copy()
    for f in range(n + 1):
        turn = Matrix.Translation(centre) @ Matrix.Rotation(-ORBIT_RATE * f / FPS, 4, "Y") @ Matrix.Translation(-centre)
        for o, b in ((globe, base_g), (air, base_a)):
            o.matrix_world = turn @ b
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)

    # the satellite: spinning; in the glitch the spin turns into a widening wobble, in the failure
    # the knock sets it tumbling
    rnd = random.Random(5)
    base = explorer.matrix_world.copy()
    fh = int(round(HIT * FPS))
    spin = 0.0
    tumble_axis = Vector((0.2, 0.6, 1.0)).normalized()
    drift = Vector((0, 0, 0))
    for f in range(n + 1):
        t = f / FPS
        spin += 2 * math.pi * SPIN / FPS
        att = Matrix()
        if variant == "glitch" and t > WHIPS[1]:
            u = t - WHIPS[1]
            cone = math.radians(22.0) * smooth(u / 3.5)
            prec = Quaternion(Vector((1, 0, 0)), 2 * math.pi * 0.9 * u)
            att = (prec @ Quaternion(Vector((0, 0, 1)), cone)).to_matrix().to_4x4()
        if variant == "failure" and f >= fh:
            u = t - HIT
            att = Quaternion(tumble_axis, math.radians(140.0) * u).to_matrix().to_4x4()
            drift = Vector((0.9 * u, 0.35 * u, 0.25 * u))
        cg = Vector((0.9, 0.0, 0.0))                # it turns about its centre of mass
        m = Matrix.Translation(drift + cg) @ att @ Matrix.Translation(-cg) @ base @ Matrix.Rotation(spin, 4, "Z")
        explorer.matrix_world = m
        explorer.keyframe_insert("location", frame=f)
        explorer.keyframe_insert("rotation_quaternion", frame=f)
        # the whips: folded back along the motor case, swinging out under the spin, a little
        # overshoot, then held straight out
        u = (t - WHIPS[0]) / (WHIPS[1] - WHIPS[0])
        out = smooth(u)
        ring = 0.12 * math.sin(max(0.0, u - 0.7) * 14.0) * math.exp(-max(0.0, u - 0.7) * 3.0) if u > 0.7 else 0.0
        bend = math.radians(172.0) * (1 - out) + math.radians(90.0) * out + ring
        if variant == "failure" and f >= fh:
            bend += math.radians(25.0) * min(1.0, (t - HIT) / 0.2)       # two bent by the knock
        for k, h in enumerate(hinges):
            h.rotation_euler = (0, bend if (k < 2 or variant != "failure" or f < fh) else bend - math.radians(40), k * math.pi / 2)
            h.keyframe_insert("rotation_euler", frame=f)

    # the fourth stage burning out: a small flame from the satellite's base
    excol = common.collection("exhaust")
    ex = common.empty("s4-exit", excol, explorer, (0, 0, -0.02))
    outer, core = exhaust.flame(ex, excol, nozzle_r=0.05, length=1.4, name="s4-flame")
    for f in range(n + 1):
        t = f / FPS
        k = 1.0 if t < BURNOUT - 0.15 else max(0.0, (BURNOUT - t) / 0.15)
        ex.scale = (1.0, 1.0, max(k, 0.001))
        ex.keyframe_insert("scale", frame=f)
        for o in (outer, core):
            o.hide_render = k < 0.01
            o.keyframe_insert("hide_render", frame=f)

    # the spent third stage: drifting back and turning slowly; in the failure, its motors still
    # tailing off, it comes forward into the satellite and bounces off
    c0 = cluster.matrix_world.copy()
    for f in range(n + 1):
        t = f / FPS
        if variant == "failure":
            if f < fh:
                x = -0.25 * t + 0.5 * 0.55 * max(0.0, t - 0.8) ** 2      # pushed forward
            else:
                xh = -0.25 * HIT + 0.5 * 0.55 * (HIT - 0.8) ** 2
                x = xh - 0.5 * (t - HIT)
        else:
            x = -0.35 * t
        rot = Quaternion(Vector((0, 1, 0.3)).normalized(), math.radians(9.0) * t).to_matrix().to_4x4()
        cluster.matrix_world = Matrix.Translation((x, 0.05 * t, 0)) @ Matrix.Translation(c0.translation) @ rot @ Matrix.Translation(-c0.translation) @ c0
        cluster.keyframe_insert("location", frame=f)
        cluster.keyframe_insert("rotation_quaternion", frame=f)
    if variant == "failure":
        # the knock: a puff of debris and gas at the contact
        pcol = common.collection("puffs")
        bits = puffs.material("puff-bits", density=3.0, white=(0.8, 0.8, 0.78))
        at = Vector((-0.1, 0, 0))
        for k in range(10):
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
            puffs.emit(pcol, bits, f"knock-{k}", fh, range(fh, n + 1),
                       lambda age, d=d: at + d * (1.5 * (1 - math.exp(-age / 0.3))),
                       lambda age: 0.05 + 0.35 * math.sqrt(min(age, 0.6) / 0.6),
                       lambda age: min(1.0, age / 0.02) * max(0.0, 0.4 * (1 - age / 0.7)))

    camera(cam, variant, n, explorer)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.3       # the spin blurs, the whips stay readable
    return explorer


def camera(cam, variant, n, explorer):
    """Close beside it, then pulling back slowly to show it small over the Earth; in the failure,
    turning to keep the tumbling satellite in frame."""
    a = (Vector((1.3, -3.2, 0.7)), Vector((0.1, 0.0, 0.0)), 35.0)
    b = (Vector((6.0, -17.0, 5.5)), Vector((0.2, 0.0, -0.3)), 40.0)
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - 2.0) / (DURATION[variant] - 2.0))
        loc = a[0].lerp(b[0], u)
        aim = a[1].lerp(b[1], u)
        if variant == "failure" and t > HIT:
            bpy.context.scene.frame_set(f)
            aim = aim.lerp(explorer.matrix_world.translation, smooth((t - HIT) / 0.6))
        cam.location = loc
        cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = a[2] + (b[2] - a[2]) * u
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)


def sidecar(variant):
    cues = [dict(at=0.0, sound="rocket-roar", loop=True, until=BURNOUT, fade=0.3),
            dict(at=0.3, sound="radio-watching"), dict(at=WHIPS[0], sound="deploy")]
    if variant == "success":
        cues.append(dict(at=REVEAL["success"] + 0.05, sound="radio-orbit-insertion"))
    if variant == "glitch":
        cues.append(dict(at=REVEAL["glitch"] + 0.05, sound="radio-attitude-drift"))
    if variant == "failure":
        cues.append(dict(at=HIT, sound="decoupler"))
        cues.append(dict(at=REVEAL["failure"] + 0.05, sound="radio-collision"))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=DURATION[variant], revealAt=REVEAL[variant], cues=cues)


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in DURATION:
        p = CLIPS / f"{CLIP}-{v}.json"
        p.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8")
        print("wrote", p)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--sidecars" in argv:
        write_sidecars()
        sys.exit(0)
    variant = argv[0] if argv else "success"
    build(variant)
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / "deploy" / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=CLIP)
