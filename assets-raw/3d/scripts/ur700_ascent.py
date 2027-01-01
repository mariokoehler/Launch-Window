"""The UR-700's climb (`ur700-ascent`), four shots, cut: from the ground with a long lens; T+151 s, the three booster pairs
leave together while stage II burns on; T+193 s, the escape tower takes the nose cone along, the fairing's three panels go
and the LK-700 on its Moon stages is out; T+457 s, stage II drops and stage III's three engines light. The rocket never
flew: the order and the times are its design's, the parts' ways the model's (ur700.path). (shots/ur700.md)
- glitch: one pair hangs on for over a second, then goes; the rest 0.8 s later than the success's.
- failure: no pair lets go: the small separation motors fire, all six burnt-out modules stay on; stage II is shut down.

    blender -b --python assets-raw/3d/scripts/ur700_ascent.py -- <variant> [first last] [--still t[,t..]]
    blender -b --python assets-raw/3d/scripts/ur700_ascent.py -- --sidecars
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
import launch_clip  # noqa: E402
import n1_pad  # noqa: E402
import puffs  # noqa: E402
import space_fx  # noqa: E402
import sputnik_ascent  # noqa: E402
import style_tests  # noqa: E402
import ur700  # noqa: E402
import ur700_pad  # noqa: E402
import zond5_flight as z5  # noqa: E402

FPS = 30
CLIP = "ur700-ascent"
smooth = launch_clip.smooth
CUT, DEAD, SEP = 2.4, 4.15, 4.5                  # the cut up high; stage I burns out; its bolts fire
HANG = 1.25                                       # the glitch: one pair goes this much later
HUNG = "UR7_S1_A"                                 # (the one on the camera's side)
SHUT = 6.9                                        # the failure: stage II shut down
LAG = {"success": 0.0, "glitch": 0.8, "failure": 0.0}
HEAD_CUT, NOSE, PANELS = 6.8, 7.2, 8.0            # (the glitch's all LAG later)
STAGE_CUT, OUT2, SEP2, LIGHT3 = 9.8, 10.2, 10.5, 11.2
D = {"success": 12.8, "glitch": 13.6, "failure": 8.2}
REVEAL = {"success": 5.0, "glitch": 5.2, "failure": 5.4}


def axis(deg):
    return Vector((math.cos(math.radians(deg)), 0.0, math.sin(math.radians(deg))))


def rig(deg, mid, roll):
    """The rocket's place in a shot high up: its axis climbing at `deg`, its height `mid` at the origin, rolled."""
    a = axis(deg)
    return a, Matrix.Translation(-a * mid) @ sputnik_ascent.upright(a) @ Matrix.Rotation(math.radians(roll), 4, "Z")


def sky(altitude, over):
    globe, air = z5.space(altitude, over)
    return globe, air


def ground(variant, n):
    launch_clip.VOLUME_RANGE = (25.0, 140.0)
    root = ur700.build(common.collection("ur700"))
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    cam = style_tests.camera(location=tuple(ascent_clip.GROUND_CAM), target=tuple(ascent_clip.path(0)), lens=1000)
    cam.data.clip_end = 40000
    excol = common.collection("exhaust")
    plume = ur700_pad.Plume(excol, length=20.0, merged=75.0)
    for f in range(n + 1):
        t = f / FPS
        root.matrix_world = Matrix.Translation(ascent_clip.path(t)) @ Matrix.Rotation(ascent_clip.pitch(t), 4, "Y") @ Matrix.Rotation(math.radians(60), 4, "Z")
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        plume.key(f, 1.0, 1.3)
        lag = ascent_clip.path(max(0.0, t - 0.15)) + Vector((0, 0, 12))
        cam.rotation_euler = (lag - ascent_clip.GROUND_CAM).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("rotation_euler", frame=f)
    ascent_clip.trail(excol, n)


def start(cam, aim, lens, deg, mid, roll, only=None, payload=False, altitude=9.0e4, over=(10.0, 80.0)):
    root = ur700.build(common.collection("ur700"), only=only, payload=payload)
    c = style_tests.camera(location=tuple(cam), target=tuple(aim), lens=lens)
    sky(altitude, over)
    a, rest = rig(deg, mid, roll)
    root.matrix_world = rest
    bpy.context.view_layer.update()
    return root, c, a, rest


def leave(name, rest, f, s, more=None):
    """Keys a part (a child of the root) on its way off; `more` a push in the world."""
    o = bpy.data.objects[name]
    if "lw_home" not in o:
        o["lw_home"] = [x for row in o.matrix_basis for x in row]
    v = list(o["lw_home"])
    home = Matrix((v[0:4], v[4:8], v[8:12], v[12:16]))
    m = ur700.path(name, s) @ home
    if more is not None:
        m = Matrix.Translation(rest.to_3x3().inverted() @ more) @ m
    o.rotation_mode = "QUATERNION"
    o.matrix_basis = m
    o.keyframe_insert("location", frame=f)
    o.keyframe_insert("rotation_quaternion", frame=f)


def bolts(pcol, rest, name, t, n, az, r, zs, count=4, size=1.1):
    for k, z in enumerate(zs):
        a = math.radians(az)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        for side in (-1, 1):
            p = d * r + Vector((-d.y, d.x, 0.0)) * 5.0 * side + Vector((0, 0, z))
            space_fx.gas(pcol, f"{name}-{k}{side}", rest @ p, int(round(t * FPS)), n, count=count, reach=3.4 * size, size=1.5 * size,
                         along=rest.to_3x3() @ (Vector((-d.y, d.x, 0.0)) * side - d * 0.5).normalized(), seed=k + side + 3, opacity=0.8)


def pairs(variant, n):
    launch_clip.VOLUME_RANGE = (5.0, 500.0)
    c0, a0 = Vector((-34.0, -112.0, 30.0)), Vector((-4.0, 0.0, -2.0))
    root, cam, ax, rest = start(c0, a0, 30, 26.0, 36.0, PAIR_ROLL, altitude=7.0e4)
    excol, pcol = common.collection("exhaust"), common.collection("puffs")
    plume = ur700_pad.Plume(excol, length=24.0, merged=70.0)
    two = common.empty("ur7-merged2-at", excol, root, (0, 0, -3.0))
    two = ur700.flame(two, excol, 3.0, 52.0, "flame-merged2")
    fail = variant == "failure"
    small = {k: [ur700.flame(o, excol, 0.4, 7.0, f"flame-{o.name}") for o in bpy.data.objects if o.name.startswith(f"UR7_Exit_Sep_I_{k}")]
             for k in ur700.PAIRS}                                  # (the small motors that push the pairs off)
    for f in range(n + 1):
        t = f / FPS
        one = 1.0 if t < DEAD - 0.1 else max(0.0, (DEAD + 0.15 - t) / 0.25)
        on = 1.0 if not fail or t < SHUT else max(0.0, (SHUT + 0.2 - t) / 0.2)
        plume.key(f, 1.0, 1.4, kinds={"I": one, "II": on}, merged=one)
        ur700.key_flame(two, f, on * (1.0 + 0.04 * math.sin(f * 1.9)), 1.3)
        for name in ur700.STAGE1:
            go = SEP + (HANG if variant == "glitch" and name == HUNG else 0.0)
            u = 0.0 if fail else max(0.0, t - go)
            s = 0.30 * u * u + 0.22 * u                      # (pushed off gently, then left behind)
            leave(name, rest, f, s, -ax * (0.5 * 4.0 * max(0.0, u - 0.9) ** 2))
        for k, es in small.items():
            on = SEP <= t < SEP + 0.7 or (variant == "glitch" and f"UR7_S1_{k}" == HUNG and SEP + HANG <= t < SEP + HANG + 0.7)
            for i, e in enumerate(es):
                ur700.key_flame(e, f, (1.0 + 0.08 * math.sin(f * 3.1 + i)) if on else 0.0)
        k = smooth((t - SEP) / 2.3)
        z5.cam_keys(cam, f, c0 + Vector((-6.0, -14.0, 3.0)) * k, a0 + Vector((-5.0, 0, -4.0)) * k)
    for name, (az, _) in ur700.PAIRS.items():
        late = variant == "glitch" and f"UR7_S1_{name}" == HUNG
        bolts(pcol, rest, f"bolt{name}", SEP, n, az, 3.5, (12.0, 22.0, 31.0), count=4)
        if late:
            bolts(pcol, rest, f"again{name}", SEP + HANG, n, az, 3.5, (12.0, 22.0, 31.0), count=4)
    constant(cam)


PAIR_ROLL = 90.0


def head(variant, n):
    lag = LAG[variant]
    launch_clip.VOLUME_RANGE = (2.0, 300.0)
    c0, a0 = Vector((5.0, -42.0, 8.0)), Vector((1.0, 0.0, 0.5))
    gone = ur700.STAGE1
    root, cam, ax, rest = start(c0, a0, 30, 20.0, 60.0, HEAD_ROLL, payload=True, altitude=1.05e5, over=(14.0, 88.0),
                                only=("UR7_S2", "UR7_S3") + ur700.MOON + ur700.HEAD)
    excol, pcol = common.collection("exhaust"), common.collection("puffs")
    tow = [ur700.flame(o, excol, 0.15, 4.0, f"flame-{o.name}") for o in ur700.exits("SAS_Main")]
    nose = bpy.data.objects["UR7_SAS"]
    side = rest.to_3x3() @ Vector((1, 0, 0))
    for f in range(n + 1):
        t = f / FPS - lag
        v = max(0.0, t - NOSE)
        leave("UR7_SAS", rest, f, 0.5 * 30.0 * v * v / 12.0, Vector((0, 0, 1.0)) * 4.0 * max(0.0, v - 0.35) ** 2)
        for i, e in enumerate(tow):
            ur700.key_flame(e, f, (1.0 + 0.06 * math.sin(f * 3.1 + i)) if 0.0 <= v and t >= NOSE else 0.0, 1.0)
        for name in ur700.HEAD[:3]:
            u = max(0.0, t - PANELS)
            leave(name, rest, f, 0.20 * u + 0.30 * u * u, -ax * (0.5 * 3.0 * max(0.0, u - 0.9) ** 2))
        k = smooth((t - NOSE) / 2.4)
        z5.cam_keys(cam, f, c0 + Vector((3.0, 5.0, -1.0)) * k, a0 + Vector((1.5, 0, 0.5)) * k)
    for k in range(3):
        az = math.radians((330.0, 90.0, 210.0)[k])
        d = Vector((math.cos(az), math.sin(az), 0.0))
        for j, z in enumerate((55.5, 61.0)):
            space_fx.gas(pcol, f"panel{k}{j}", rest @ (d * 2.1 + Vector((0, 0, z))), int(round((PANELS + lag) * FPS)), n, count=3, reach=1.2,
                         size=0.5, along=rest.to_3x3() @ d, seed=k + j, opacity=0.4)
    constant(cam)


HEAD_ROLL = 90.0


def stage(variant, n):
    lag = LAG[variant]
    launch_clip.VOLUME_RANGE = (5.0, 400.0)
    c0, a0 = Vector((-16.0, -72.0, 12.0)), Vector((-2.0, 0.0, 0.0))
    root, cam, ax, rest = start(c0, a0, 30, 8.0, 36.0, 40.0, payload=True, altitude=1.7e5, over=(22.0, 104.0),
                                only=("UR7_S2", "UR7_S3") + ur700.MOON)
    excol, pcol = common.collection("exhaust"), common.collection("puffs")
    two = ur700_pad.Plume(excol, length=26.0, merged=56.0, kinds=("II",), root=bpy.data.objects["UR7_S2"])
    three = [ur700.flame(o, excol, 1.0, 24.0, f"flame-{o.name}") for o in ur700.exits("III")]
    for f in range(n + 1):
        t = f / FPS - lag
        two.key(f, 1.0 if t < OUT2 else max(0.0, (OUT2 + 0.2 - t) / 0.2), 1.6)
        u = max(0.0, t - SEP2)
        w = max(0.0, t - LIGHT3)
        gap = 2.4 * u + 0.5 * 2.5 * u * u + 0.5 * 5.0 * w * w
        leave("UR7_S2", rest, f, gap / 12.0)
        for i, e in enumerate(three):                                  # (as far as the falling stage leaves it room)
            ur700.key_flame(e, f, (min(1.0, w / 0.25) * min(1.0, (gap + 3.0) / 24.0) * (1 + 0.04 * math.sin(f * 2.9 + i))) if w > 0 else 0.0, 1.1)
        k = smooth((t - SEP2) / 2.2)
        z5.cam_keys(cam, f, c0 + Vector((-4.0, -10.0, 2.0)) * k, a0 + Vector((-3.0, 0, 0.0)) * k)
    for j in range(9):
        az = math.radians(40 * j)
        d = Vector((math.cos(az), math.sin(az), 0.0))
        space_fx.gas(pcol, f"sep2-{j}", rest @ (d * 3.4 + Vector((0, 0, 33.6))), int(round((SEP2 + lag) * FPS)), n, count=3, reach=1.8, size=0.8,
                     along=rest.to_3x3() @ d, seed=j, opacity=0.45)
    constant(cam)


def constant(cam):
    for owner in (cam, cam.data):
        for fc in puffs._fcurves(owner):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def shots(variant):
    s = [(ground, 0.0), (pairs, CUT)]
    if variant != "failure":
        s += [(head, HEAD_CUT + LAG[variant]), (stage, STAGE_CUT + LAG[variant])]
    return [(b, int(round(t * FPS))) for b, t in s]


def sidecar(v):
    lag = LAG[v]
    cues = [dict(at=0.0, sound="rocket-roar", loop=True, until=round(SHUT if v == "failure" else OUT2 + lag, 2), fade=0.3),
            dict(at=0.3, sound="radio-max-q"), dict(at=SEP, sound="decoupler"),
            dict(at=round(REVEAL[v] + 0.05, 2), sound={"success": "radio-staging", "glitch": "radio-separation-late", "failure": "radio-separation-failed"}[v])]
    if v == "glitch":
        cues.append(dict(at=SEP + HANG, sound="decoupler"))
    if v != "failure":
        cues += [dict(at=round(t + lag, 2), sound="decoupler") for t in (NOSE, PANELS, SEP2)]
        cues.append(dict(at=round(LIGHT3 + lag, 2), sound="rocket-roar", loop=True, until=D[v], fade=0.6))
    return dict(duration=D[v], revealAt=REVEAL[v], cues=sorted(cues, key=lambda c: c["at"]))


def write_sidecars():
    for v in ("success", "glitch", "failure"):
        p = z5.CLIPS / f"{CLIP}-{v}.json"
        p.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8", newline="\n")
        print("wrote", p)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(D[variant] * FPS))
    stills = [float(t) for t in argv[argv.index("--still") + 1].split(",")] if "--still" in argv else []
    nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()] if not stills else []
    first, last = (nums + [0, n][len(nums):])[:2]
    plan = shots(variant)
    for i, (build, f0) in enumerate(plan):
        f1 = plan[i + 1][1] - 1 if i + 1 < len(plan) else n
        lo, hi = max(first, f0), min(last, f1)
        mine = [t for t in stills if f0 <= int(round(t * FPS)) <= f1]
        if (stills and not mine) or lo > hi:
            continue
        sc.frame_start, sc.frame_end = 0, n
        z5.fresh()
        build(variant, n)
        n1_pad.blur()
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
