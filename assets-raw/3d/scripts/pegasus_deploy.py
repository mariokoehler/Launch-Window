"""Pegasus's deployment (`pegasus-deployment`), three variants, as frames.

    blender -b --python assets-raw/3d/scripts/pegasus_deploy.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/pegasus_deploy.py -- --sidecars

The story (shots/pegasus.md, step 5), as AS-103 did it: in orbit over the sunlit Earth, the boilerplate
CSM separates from the spent S-IV and drifts off; Pegasus, folded in its place on the adapter, opens
its two wings, a motor driving them out panel by panel to 96 ft; the camera pulls back to take in the
span. Pegasus stays on the S-IV.
- glitch: one wing stalls half open, then completes.
- failure: the boilerplate, not clear, drifts back into the opening wings: they jam and buckle.
In a frame that falls with the stage: no gravity, the Earth turning slowly beneath.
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
import deployment_clip  # noqa: E402
import earth  # noqa: E402
import launch_clip  # noqa: E402
import pegasus_sat  # noqa: E402
import puffs  # noqa: E402
import saturn1  # noqa: E402
import style_tests  # noqa: E402

CLIP = "pegasus-deployment"
CLIPS = deployment_clip.CLIPS
FPS = 30
DURATION = {"success": 7.2, "glitch": 7.6, "failure": 7.0}
REVEAL = {"success": 3.6, "glitch": 3.6, "failure": 3.3}
SHROUD = 0.6             # the boilerplate separates
OPEN = (2.0, 3.6)        # the wings start, and take this long
STALL = (2.9, 4.3)       # the glitch: the -X wing stops, and goes on
BACK = 2.6               # the failure: the boilerplate reaches the wings
ALTITUDE = 5.0e5
SUN = Vector((0.3, -0.5, 0.82))
ORBIT_RATE = math.radians(0.06)
launch_clip.VOLUME_RANGE = (0.5, 400.0)


def smooth(x):
    return launch_clip.smooth(x)


def stack(col):
    """The S-IV, its instrument unit and adapter, the boilerplate on top with Pegasus folded inside,
    along +X (its way round), Pegasus's base at the origin. Returns (root, csm, wings)."""
    root = saturn1.build(common.collection("sat1"))
    for o in list(bpy.data.objects):
        if o.name.startswith("sat1-s1") or o.name.startswith("sat1-les"):
            bpy.data.objects.remove(o, do_unlink=True)
    for socket, (bottom, top) in saturn1.lox_levels():
        socket.default_value = bottom - 1.0
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -saturn1.ADAPTER[1]))
    bpy.context.view_layer.update()
    s4 = bpy.data.objects["sat1-s4-stage"]
    _, wings = pegasus_sat.build(common.collection("pegasus"), s4, saturn1.ADAPTER[1])
    return root, bpy.data.objects["sat1-csm"], wings


def build(variant):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(DURATION[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    cam = style_tests.camera(location=(4.0, -16.0, 5.0), target=(2.0, 0, 0), lens=30)
    globe = earth.build(common.collection("orbit"), SUN, altitude=ALTITUDE, clouds=0.75, over=(25.0, -60.0))
    air = bpy.data.objects["earth-atmosphere"]
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    root, csm, wings = stack(common.collection("pegasus"))
    base_g, base_a = globe.matrix_world.copy(), air.matrix_world.copy()
    centre = globe.matrix_world.translation.copy()
    for f in range(n + 1):
        tr = Matrix.Translation(centre) @ Matrix.Rotation(-ORBIT_RATE * f / FPS, 4, "Y") @ Matrix.Translation(-centre)
        for o, b in ((globe, base_g), (air, base_a)):
            o.matrix_world = tr @ b
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)

    # the boilerplate: springs push it off along the stage's way, turning a little; in the failure it
    # slows, stops and drifts back into the wings
    csm.parent = None
    c0 = csm.matrix_world.copy() if False else (Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -saturn1.ADAPTER[1])))
    csm.matrix_world = c0
    csm.rotation_mode = "QUATERNION"
    turn_axis = Vector((0, 0.4, 1)).normalized()
    fb = int(round(BACK * FPS))
    for f in range(n + 1):
        t = f / FPS
        u = max(0.0, t - SHROUD)
        if variant == "failure":
            x = 1.4 * u - 0.5 * 0.9 * u * u if t < BACK else 1.4 * (BACK - SHROUD) - 0.45 * (BACK - SHROUD) ** 2 - 0.25 * (t - BACK)
            ang = math.radians(8) * u + (math.radians(35) * smooth((t - BACK) / 0.8) if t > BACK else 0.0)
        else:
            x = 1.4 * u
            ang = math.radians(8) * u
        csm.matrix_world = Matrix.Translation((x, 0, 0.12 * u)) @ Matrix.Translation((saturn1.SM[0] - saturn1.ADAPTER[1] + 2.0, 0, 0)) \
            @ Matrix.Rotation(ang, 4, turn_axis) @ Matrix.Translation(-Vector((saturn1.SM[0] - saturn1.ADAPTER[1] + 2.0, 0, 0))) @ c0
        csm.keyframe_insert("location", frame=f)
        csm.keyframe_insert("rotation_quaternion", frame=f)
    # springs and gas at the separation
    pcol = common.collection("puffs")
    gas = puffs.material("puff-bits", density=3.0, white=(0.85, 0.85, 0.83))
    rnd = random.Random(4)
    f0 = int(round(SHROUD * FPS))
    for k in range(10):
        d = Vector((rnd.uniform(0.0, 0.5), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        puffs.emit(pcol, gas, f"shroud-{k}", f0, range(f0, n + 1),
                   lambda age, d=d: Vector((0.2, 0, 0)) + d * (3.0 * (1 - math.exp(-age / 0.3))),
                   lambda age: 0.1 + 0.6 * math.sqrt(min(age, 0.6) / 0.6),
                   lambda age: min(1.0, age / 0.02) * max(0.0, 0.3 * (1 - age / 0.7)))

    # the wings
    def u_of(w, t):
        u = smooth((t - OPEN[0]) / OPEN[1])
        if variant == "glitch" and w == 1 and t > STALL[0]:
            t2 = STALL[0] if t < STALL[1] else t - (STALL[1] - STALL[0])
            u = smooth((t2 - OPEN[0]) / OPEN[1])
        if variant == "failure":
            u = min(u, smooth((BACK + 0.1 - OPEN[0]) / OPEN[1]))       # jammed where they were hit
        return u

    for f in range(n + 1):
        t = f / FPS
        pegasus_sat.unfold(wings, lambda w, t=t: u_of(w, t), f)
    if variant == "failure":
        # buckled: the hit panels bent out of line
        for w, pivots in enumerate(wings):
            for i, p in enumerate(pivots[:3]):
                for f in range(fb, n + 1):
                    bend = math.radians(18 + 9 * i) * smooth((f - fb) / (0.5 * FPS)) * (1 if w == 0 else -1)
                    p.rotation_euler.x = bend
                    p.keyframe_insert("rotation_euler", frame=f)
        bits = puffs.material("puff-bits", density=3.0, white=(0.8, 0.8, 0.78))
        bpy.context.scene.frame_set(fb)
        at = csm.matrix_world.translation.copy()
        for k in range(12):
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
            puffs.emit(pcol, bits, f"knock-{k}", fb, range(fb, n + 1),
                       lambda age, d=d: at + d * (2.5 * (1 - math.exp(-age / 0.3))),
                       lambda age: 0.08 + 0.5 * math.sqrt(min(age, 0.6) / 0.6),
                       lambda age: min(1.0, age / 0.02) * max(0.0, 0.4 * (1 - age / 0.7)))
    camera(cam, variant, n)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.3


def camera(cam, variant, n):
    """Close on the boilerplate leaving, then pulling back to take in the wings' span."""
    a = (Vector((3.0, -14.0, 4.0)), Vector((1.5, 0.0, 0.0)), 30.0)
    b = (Vector((-14.0, -58.0, 8.0)), Vector((-1.0, 0.0, 0.0)), 30.0)
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - 1.6) / (DURATION[variant] - 1.6))
        if variant == "failure":
            u = min(u, 0.5)
        cam.location = a[0].lerp(b[0], u)
        aim = a[1].lerp(b[1], u)
        cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = a[2]
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)


def sidecar(variant):
    cues = [dict(at=0.2, sound="radio-watching"), dict(at=SHROUD, sound="decoupler"), dict(at=OPEN[0], sound="deploy")]
    if variant == "success":
        cues.append(dict(at=REVEAL["success"] + 0.05, sound="radio-payload-separation"))
    if variant == "glitch":
        cues.append(dict(at=REVEAL["glitch"] + 0.05, sound="radio-separation-late"))
        cues.append(dict(at=STALL[1], sound="deploy"))
    if variant == "failure":
        cues.append(dict(at=BACK, sound="decoupler"))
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
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / CLIP / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=CLIP)
