"""The UR-700's head in space for the LK-700's Moon flights (shots/ur700.md), one set for all its missions:
- `ur700-deployment`: in orbit: the LK-700 on its Moon stages (Block II, the three Blocks I) off stage III, whose strut rings stay with it;
- `ur700-parking-orbit`: the same stack circling;
- `ur700-tli`: the three Blocks I burn together for the Moon; burnt out, they leave Block II, which goes on with the LK-700.
The timings are those of the clips they replace (the Proton's Block D's), the injection longer for the Blocks I's leaving.

    blender -b --python assets-raw/3d/scripts/ur700_<deploy|orbit|tli>.py -- <variant> [first last] [--still t[,t..]]
    blender -b --python assets-raw/3d/scripts/ur700_space.py -- --sidecars
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biosat_return  # noqa: E402
import common  # noqa: E402
import earth  # noqa: E402
import launch_clip  # noqa: E402
import mercury_space as ms  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402
import ur700  # noqa: E402
import zond5_flight as z5  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
LAY = Matrix.Rotation(math.radians(90), 4, "Y")              # the rocket's +Z along +X
CLIPS = {"deploy": "ur700-deployment", "orbit": "ur700-parking-orbit", "tli": "ur700-tli"}
TLI_LEAVE = 5.2


def moon_stack(col, mid, stage3=False):
    """`UR7_Root` with the Moon stages and the LK-700, its height `mid` at the root's place once laid along X."""
    root = ur700.build(col, only=ur700.MOON + (("UR7_S3",) if stage3 else ()), payload=True)
    root.matrix_world = LAY @ Matrix.Translation((0, 0, -mid))
    bpy.context.view_layer.update()
    return root


def loose(o):
    m = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = m
    return m


def build_deploy(variant, n):
    z5.fresh()
    launch_clip.VOLUME_RANGE = (1.0, 300.0)
    c0, a0 = Vector((7.0, -30.0, 5.5)), Vector((-1.0, 0.0, 0.3))
    c1, a1 = Vector((3.0, -42.0, 9.0)), Vector((-3.0, 0.0, -0.8))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=30)
    globe, air = z5.space(2.0e5, (5.0, 90.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    root = moon_stack(common.collection("ur700"), ur700.Z_HEAD + 1.0, stage3=True)
    s3 = bpy.data.objects["UR7_S3"]
    s0 = loose(s3)
    r0 = root.matrix_world.copy()
    pcol = common.collection("puffs")
    start = z5.DS_RETRY if variant == "glitch" else z5.DS_SEP
    for f in range(n + 1):
        t = f / FPS
        u = 0.0 if variant == "failure" else max(0.0, t - start)          # (it never parts: the bolts fire, nothing moves)
        z5.keyed(root, f, Matrix.Translation((0.8 * u, 0, 0)) @ r0)
        b = 0.0 if variant == "failure" else max(0.0, t - start - 0.25)
        z5.keyed(s3, f, Matrix.Translation((-0.7 * b, 0, 0)) @ s0)
        k = smooth((t - 2.0) / (z5.DS_D["success"] - 2.0))
        z5.cam_keys(cam, f, c0.lerp(c1, k), a0.lerp(a1, k))
    for k in range(12):                                                    # round the strut rings' joints
        a = math.radians(30 * k + 20)
        d = Vector((0, math.cos(a), math.sin(a)))
        weak = variant == "failure"
        space_fx.gas(pcol, f"sep-{k}", Vector((1.2, 0, 0)) + d * 3.6, int(round(start * FPS)), n, count=2 if weak else 4,
                     reach=0.5 if weak else 1.0, size=0.5 if weak else 0.9, along=d, seed=k)
    z5.blur()


ORBIT_MID = 60.5


def craft(col, name="ur7"):
    holder = common.empty("ur7-mid", col)
    root = ur700.build(col, only=ur700.MOON, payload=True)
    root.parent = holder
    root.matrix_basis = Matrix.Translation((0, 0, -ORBIT_MID)) @ Matrix.Rotation(math.radians(25), 4, "Z")
    bpy.context.view_layer.update()
    return holder


def build_orbit(variant, n):
    ms.CRAFT = craft

    def extra(cap, pcol, n):
        if variant == "failure":                                           # a tank of a Block I gives way: a burst at its side
            fb = int(round(4.433 * FPS))
            bpy.context.scene.frame_set(fb)
            at = cap.matrix_world @ Vector((0, 0, 58.0 - ORBIT_MID)) + Vector((0, -3.6, 0.6))
            space_fx.gas(pcol, "burst", at, fb, n, count=14, reach=2.4, size=1.3, along=Vector((0, -0.6, 0.5)), opacity=0.6)
    steady = ms.hold(ms.NOSE_UP, wob_from=2.9, settle=4.4, drift=math.radians(12))

    def attitude(v, t):                                                    # (a 15 m stack: it turns slowly, faster after the burst)
        if v != "failure" or t <= 2.5:
            return steady(v, t)
        a = math.radians(15) * (t - 2.5) * smooth((t - 2.5) / 1.2) + math.radians(12) * max(0.0, t - 4.433)
        return Matrix.Rotation(a, 4, Vector((0.4, 1, 0.3)).normalized()) @ ms.NOSE_UP
    ms.orbit_clip(variant, n, attitude, {}, extra=extra, cam=(Vector((-9.0, -24.0, 6.0)), Vector((0.0, 0.0, 0.6))))
    launch_clip.VOLUME_RANGE = (1.0, 300.0)


def build_tli(variant, n):
    z5.fresh()
    launch_clip.VOLUME_RANGE = (1.0, 300.0)
    c0, a0 = Vector((-9.0, -25.0, 6.5)), Vector((-0.5, 0.0, 0.0))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=30)
    globe, air = z5.space(2.0e5, (0.0, 100.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    root = moon_stack(common.collection("ur700"), 60.5)
    excol, pcol = common.collection("exhaust"), common.collection("puffs")
    es = [ur700.flame(o, excol, 0.6, 11.0, f"flame-{o.name}") for o in ur700.exits("BlockI")]
    fired = variant != "failure"
    fire, end = z5.TL_FIRE, z5.TL_SHORT if variant == "glitch" else z5.TL_END
    r0 = root.matrix_world.copy()
    base = (globe.matrix_world.copy(), air.matrix_world.copy())
    blocks = [bpy.data.objects[b] for b in ur700.MOON[1:]]
    home = [o.matrix_basis.copy() for o in blocks]
    for f in range(n + 1):
        t = f / FPS
        on = fired and fire <= t < end
        for i, e in enumerate(es):
            ur700.key_flame(e, f, (min(1.0, (t - fire) / 0.15) * (1 + 0.05 * math.sin(f * 3.3 + i))) if on else 0.0, 1.1)
        b = max(0.0, min(t, end) - fire) if fired else 0.0
        push = 0.5 * 3.0 * b * b + (3.0 * (end - fire) * max(0.0, t - end) if fired and t > end else 0.0)
        dx = push * 0.3
        z5.keyed(root, f, Matrix.Translation((dx, 0, 0)) @ r0)
        earth.key_moved(globe, air, Vector((0, 0, -2.0e4 * b * b)), f, base)
        v = max(0.0, t - TLI_LEAVE) if fired else 0.0
        for o, h in zip(blocks, home):                                     # (pushed off slowly, straight out, then back)
            o.rotation_mode = "QUATERNION"
            o.matrix_basis = ur700.path(o.name, _block_way(v)) @ h
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_quaternion", frame=f)
        w = smooth((t - end) / 2.5) if fired else 0.0
        z5.cam_keys(cam, f, c0 + Vector((dx * 0.97, 0, 0)) + Vector((2.0, -5.0, 1.0)) * w, a0 + Vector((dx, 0, 0)))
    if fired:
        for k, o in enumerate(blocks):
            bpy.context.scene.frame_set(int(round(TLI_LEAVE * FPS)))
            out = (root.matrix_world.to_3x3() @ Vector((o["travel_dir"][0], o["travel_dir"][1], 0))).normalized()
            for z in (56.8, 60.0):
                at = Vector((root.matrix_world.translation.x + z, 0, 0)) + out * 1.5
                space_fx.gas(pcol, f"leave{k}-{z:.0f}", at, int(round(TLI_LEAVE * FPS)), n, count=3, reach=0.7, size=0.5, along=out, seed=k, opacity=0.4)
    z5.blur()


def _block_way(v):
    """The Blocks I's way off (ur700.path's `s`) `v` seconds after the let-go: 0.55 m/s out at first, then a little more."""
    first = 0.25 * min(1.0, v / 0.9)
    return first + (0.16 * (v - 0.9) if v > 0.9 else 0.0)


BUILD = {"deploy": build_deploy, "orbit": build_orbit, "tli": build_tli}


R = {"deploy": ((6.4, 2.9), (6.8, 3.2), (6.8, 3.6)), "orbit": ((6.0, 2.1), (6.0, 3.4), (6.5, 3.0)), "tli": ((8.4, 2.0), (8.4, 3.2), (6.4, 3.0))}
CUES = {                                                    # (success, glitch, failure)
    "deploy": ([(0.2, "radio-watching"), (2.4, "decoupler"), (2.95, "radio-payload-separation")],
               [(0.2, "radio-watching"), (3.25, "radio-separation-late"), (3.4, "decoupler")],
               [(0.2, "radio-watching"), (2.4, "decoupler"), (3.65, "radio-separation-failed")]),
    "orbit": ([(2.15, "radio-signal-good")], [(3.45, "radio-telemetry-lost")],
              [(3.05, "radio-data-lost"), (4.433, "explosion", dict(volume=0.5))]),
    "tli": ([(1.5, "rocket-roar", dict(loop=True, until=4.4, fade=0.3)), (2.05, "radio-tli-good"), (TLI_LEAVE, "decoupler")],
            [(1.5, "rocket-roar", dict(loop=True, until=2.7, fade=0.3)), (3.25, "radio-burn-short"), (TLI_LEAVE, "decoupler")],
            [(1.5, "hold-click"), (3.05, "radio-burn-failed")]),
}


def sidecar(which, v):
    i = ("success", "glitch", "failure").index(v)
    d, r = R[which][i]
    return dict(duration=d, revealAt=r, cues=[dict(at=c[0], sound=c[1], **(c[2] if len(c) > 2 else {})) for c in CUES[which][i]])


def main(which):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    clip = CLIPS[which]
    d = json.loads((z5.CLIPS / f"{clip}-{variant}.json").read_text(encoding="utf-8"))["duration"]
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(d * FPS))
    sc.frame_start, sc.frame_end = 0, n
    BUILD[which](variant, n)
    sc.frame_start, sc.frame_end = 0, n
    if "--still" in argv:
        for t in argv[argv.index("--still") + 1].split(","):
            launch_clip.render_still(variant, float(t), launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{float(t):.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        for w, c in CLIPS.items():
            for v in ("success", "glitch", "failure"):
                (z5.CLIPS / f"{c}-{v}.json").write_text(json.dumps(sidecar(w, v), indent=1) + "\n", encoding="utf-8", newline="\n")
                print("wrote", c, v)
