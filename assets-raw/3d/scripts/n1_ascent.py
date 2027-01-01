"""The N1's climb (`n1-ascent`): from the ground with a long lens, then high up: Block B's eight engines light, Block A falls
away, Block B's skirt parts in three, the escape tower takes the head of the fairing with it. The Proton's climb's timing
(zond5_flight.py). No N1 got this far: the staging is as planned. (shots/n1.md)
- glitch: Block B lights late, a wobble. Failure: it breaks up at the staging.

    blender -b --python assets-raw/3d/scripts/n1_ascent.py -- <variant> [first last] [--still t[,t..]]
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ascent_clip  # noqa: E402
import common  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import n1  # noqa: E402
import n1_pad  # noqa: E402
import puffs  # noqa: E402
import space_fx  # noqa: E402
import sputnik_ascent  # noqa: E402
import style_tests  # noqa: E402
import zond5_flight as z5  # noqa: E402

FPS = 30
CLIP = "n1-ascent"
AXIS = z5.A_AXIS
CUT, LIGHT, SEP, LATE, BREAK = z5.A_CUT, z5.A_LIGHT, z5.A_SEP, z5.A_LATE, z5.A_BREAK
SKIRT, TOWER = 0.75, 1.5                     # seconds after Block B lights
CAM = Vector((-26.0, -158.0, 27.0))
AIM = Vector((-6.0, 0.0, 0.0))


def ground(n):
    launch_clip.VOLUME_RANGE = (25.0, 140.0)
    root = n1.build(common.collection("n1"), ring=False)
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    cam = style_tests.camera(location=tuple(ascent_clip.GROUND_CAM), target=tuple(ascent_clip.path(0)), lens=620)
    cam.data.clip_end = 40000
    excol = common.collection("exhaust")
    plume = n1_pad.Plume(excol, length=20.0, merged=105.0)
    for f in range(n + 1):
        t = f / FPS
        root.matrix_world = Matrix.Translation(ascent_clip.path(t)) @ Matrix.Rotation(ascent_clip.pitch(t), 4, "Y")
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        plume.key(f, 1.0, 1.35)
        lag = ascent_clip.path(max(0.0, t - 0.15)) + Vector((0, 0, 30))
        cam.rotation_euler = (lag - ascent_clip.GROUND_CAM).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("rotation_euler", frame=f)
    ascent_clip.trail(excol, n)


def loose(o):
    """Out of its parent, its place kept."""
    m = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = m
    o.rotation_mode = "QUATERNION"
    return m


def high(variant, n):
    launch_clip.VOLUME_RANGE = (5.0, 500.0)
    root = n1.build(common.collection("n1"), ring=False)
    cam = style_tests.camera(location=tuple(CAM), target=tuple(AIM), lens=30)
    z5.space(9.0e4, (10.0, 80.0))
    rest = Matrix.Translation(-AXIS * 48.0) @ sputnik_ascent.upright(AXIS)
    root.matrix_world = rest
    bpy.context.view_layer.update()
    excol, pcol = common.collection("exhaust"), common.collection("puffs")
    plume = n1_pad.Plume(excol, length=22.0, merged=95.0)
    e2 = []
    for o in n1.exits("B"):
        e = common.empty(f"{o.name}-flame", excol, o, (0, 0, 0))
        exhaust.flame(e, excol, nozzle_r=0.8, length=26.0, name=f"flame-{o.name}")
        e2.append(e)
    lit = LIGHT + (LATE if variant == "glitch" else 0.0)
    fail = variant == "failure"
    fb = int(round(BREAK * FPS))
    sep = SEP if variant != "glitch" else lit + 0.2
    a0 = loose(bpy.data.objects["N1_BlockA"])
    skirts = [(o, loose(o)) for o in (bpy.data.objects[f"N1_BlockB_Skirt_{k}"] for k in (1, 2, 3))]
    shroud = bpy.data.objects["L3_HeadShroud"]
    h0 = loose(shroud)
    for o in bpy.data.objects:                       # (the roll engines hang on the root: they belong to Block A)
        if o.name.startswith("N1_Roll") and o.parent == root:
            m = o.matrix_world.copy()
            o.parent = bpy.data.objects["N1_BlockA"]
            o.matrix_world = m
    root.rotation_mode = "QUATERNION"
    tumble = Vector((0.2, 1.0, 0.3)).normalized()
    turn = rest.to_3x3()
    pivot = Matrix.Translation(rest @ Vector((0, 0, 48.0)))
    for f in range(n + 1):
        t = f / FPS
        plume.key(f, 1.0 if t < LIGHT - 0.1 else max(0.0, (LIGHT + 0.05 - t) / 0.15), 1.35)
        k2 = 0.0 if t < lit or (fail and f >= fb) else min(1.0, (t - lit) / 0.15)
        w = 0.0 if fail else max(0.0, t - lit)
        gap = 2.0 * w * w + 8.0 * max(0.0, t - sep) ** 2 if not fail else 0.0
        for e in e2:                                 # (they reach as far as Block A's top while it's there)
            z5.key_flame(e, f, k2 * min(1.0, (4.5 + gap) / 26.0) * (1 + 0.04 * math.sin(f * 2.9)), 1.3)
        push = Matrix.Translation(AXIS * 0.5 * 4.0 * w * w)
        wob = Matrix()
        if variant == "glitch" and t > lit:
            a = math.radians(2.2) * math.exp(-(t - lit) / 0.9) * math.sin(2 * math.pi * 0.8 * (t - lit))
            wob = pivot @ Matrix.Rotation(a, 4, "Y") @ pivot.inverted()
        z5.keyed(root, f, push @ wob @ rest)
        u = max(0.0, t - sep)
        u = min(u, 0.1) if fail else u
        mid = Matrix.Translation(rest @ Vector((0, 0, 14.0)))
        z5.keyed(bpy.data.objects["N1_BlockA"], f, Matrix.Translation(-AXIS * 0.5 * 16.0 * u * u) @ mid @ Matrix.Rotation(math.radians(2.0) * u, 4, tumble)
                 @ mid.inverted() @ a0)
        for (o, m0), phi in zip(skirts, (23, 143, 263)):
            v = 0.0 if fail else max(0.0, t - (lit + SKIRT))
            mid_phi = math.radians(phi + 60)
            out = turn @ Vector((math.cos(mid_phi), math.sin(mid_phi), 0.0))
            at = Matrix.Translation(rest @ Vector((4.5 * math.cos(mid_phi), 4.5 * math.sin(mid_phi), 33.0)))
            ride = push if v <= 0 else Matrix.Translation(AXIS * (0.5 * 4.0 * (lit + SKIRT - lit) ** 2 + 4.0 * SKIRT * v - 5.0 * v * v))
            spin = Matrix.Rotation(math.radians(38) * v, 4, out.cross(AXIS).normalized())
            z5.keyed(o, f, ride @ Matrix.Translation(out * 6.5 * v) @ at @ spin @ at.inverted() @ (wob @ m0 if v <= 0 else m0))
        v = 0.0 if fail else max(0.0, t - (lit + TOWER))
        z5.keyed(shroud, f, push @ Matrix.Translation(AXIS * (0.5 * 42.0 * v * v) + Vector((0, 0, 1.0)) * 5.0 * v * v) @ wob @ h0)
        c = launch_clip.smooth((t - CUT) / (z5.A_D["success"] - CUT))
        z5.cam_keys(cam, f, CAM + Vector((12.0, 10.0, 4.0)) * c, AIM + Vector((20.0, 0, 9.0)) * launch_clip.smooth((t - lit) / 2.2))
    for o in [o for o in bpy.data.objects if o.name.startswith("L3_Exit_Escape_Main")]:
        e = common.empty(f"{o.name}-flame", excol, o, (0, 0, 0))
        exhaust.flame(e, excol, nozzle_r=0.16, length=5.0, name=f"flame-{o.name}")
        for f in range(n + 1):
            z5.key_flame(e, f, 1.0 if not fail and 0.0 <= f / FPS - (lit + TOWER) < 2.0 else 0.0, 1.0)
    space_fx.gas(pcol, "hot-staging", rest @ Vector((0, 0, 30.5)), int(round(lit * FPS)), n, count=18, reach=12.0, size=3.2, opacity=0.4)
    if fail:
        groups = {k: [o for o in bpy.data.objects if o.type == "MESH" and any(o.name.startswith(p) for p in pre)] for k, pre, _ in n1.GROUPS}
        space_fx.break_apart(groups, rest @ Vector((0, 0, 33.0)), fb, n, excol, pcol, speed=(7.0, 14.0), flash=1.9)
    for owner in (cam, cam.data):
        for fc in puffs._fcurves(owner):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def build(variant, n, shot):
    z5.fresh()
    ground(n) if shot == "ground" else high(variant, n)
    n1_pad.blur()


def write_sidecars():
    for v in ("success", "glitch", "failure"):
        p = z5.CLIPS / f"{CLIP}-{v}.json"
        p.write_text(json.dumps(z5.ascent_sidecar(v), indent=1) + "\n", encoding="utf-8", newline="\n")
        print("wrote", p)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(z5.A_D[variant] * FPS))
    cut = int(round(CUT * FPS))
    stills = [float(t) for t in argv[argv.index("--still") + 1].split(",")] if "--still" in argv else []
    nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()] if not stills else []
    first, last = (nums + [0, n][len(nums):])[:2]
    for shot, f0, f1 in (("ground", 0, cut - 1), ("high", cut, n)):
        lo, hi = max(first, f0), min(last, f1)
        mine = [t for t in stills if f0 <= int(round(t * FPS)) <= f1]
        if (stills and not mine) or lo > hi:
            continue
        sc.frame_start, sc.frame_end = 0, n
        build(variant, n, shot)
        sc.frame_start, sc.frame_end = 0, n
        for t in mine:
            launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / CLIP / f"{variant}-{t:.2f}.png")
        if not stills:
            launch_clip.render_frames(variant, lo, hi, clip=CLIP)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
    else:
        main()
