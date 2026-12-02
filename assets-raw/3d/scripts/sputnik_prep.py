"""Sputnik 1's launch preparations (`sputnik-1-launch-preparations`), three variants, as frames.

    blender -b --python assets-raw/3d/scripts/sputnik_prep.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/sputnik_prep.py -- --sidecars

The story (shots/sputnik-1.md, step 1), told as Explorer's was: liquid oxygen goes into all five
blocks' tanks and they frost over from the bottom of each tank up (the strap-ons' cones, the core's
wide upper part), vapour rolls off the frosted skin and sinks, and once they're nearly full the vents
plume. Morning on the pad, the service masts still up beside the rocket. The camera opens wide on
the pad and cranes in and up a strap-on's flank to its vent.
- glitch: a fill-line fitting at the edge of the opening sprays a white jet of oxygen across the
  platform; the frost stops climbing; a valve shuts, the jet dies, the filling resumes.
- failure: the same leak catches fire on the platform; the fire spreads under the strap-ons, the
  camera backs off; a tank bursts: the pad explosion (`r7_fx.break_up`).
"""
import json
import os
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import launch_clip  # noqa: E402
import launch_prep_clip  # noqa: E402
import puffs  # noqa: E402
import r7_fx  # noqa: E402

CLIP = os.environ.get("LW_CLIP", "sputnik-1-launch-preparations")      # another R-7 mission's clip: vostok_pad.py
CLIPS = launch_prep_clip.CLIPS
FPS = 30
DURATION = launch_prep_clip.DURATION
REVEAL = launch_prep_clip.REVEAL
FILL, LEAK, VALVE, RESUME = launch_prep_clip.FILL, launch_prep_clip.LEAK, launch_prep_clip.VALVE, launch_prep_clip.RESUME
IGNITE, BURST = launch_prep_clip.IGNITE, launch_prep_clip.BURST
COUPLING = Vector((1.6, -6.4, 0.7))     # the fill line's fitting at the opening's edge, by strap-on 3
launch_clip.VOLUME_RANGE = (4.0, 220.0)

fill = launch_prep_clip.fill
leaking = launch_prep_clip.leaking
vent_start = launch_prep_clip.vent_start
smooth = launch_clip.smooth

PATH = [
    (Vector((-58.0, -84.0, 2.5)), Vector((4.0, -2.0, 11.0)), 30.0),
    (Vector((-27.0, -42.0, 7.0)), Vector((1.0, -1.0, 11.5)), 36.0),
    (Vector((-14.0, -25.0, 13.0)), Vector((0.0, -1.2, 13.0)), 38.0),
]
if r7_fx.site1.MODEL:          # the Baikonur model's flood towers (x -20, y +-32) stood in that path: round their right
    PATH = [
        (Vector((-34.0, -92.0, 2.5)), Vector((3.0, -2.0, 11.0)), 30.0),
        (Vector((-12.0, -46.0, 7.0)), Vector((1.0, -1.0, 11.5)), 36.0),
        (Vector((-7.0, -27.0, 13.0)), Vector((0.0, -1.2, 13.0)), 38.0),
    ]


def camera(cam, variant, n):
    launch_prep_clip.PATH = PATH
    launch_prep_clip.camera(cam, variant, n)


def build(variant):
    root, lift, cam = r7_fx.scene(PATH[0][0], PATH[0][1], PATH[0][2])
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(DURATION[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    camera(cam, variant, n)

    rest = root.matrix_world.copy()
    for socket, (bottom, top) in r7_fx.frost_levels():
        for f in range(n + 1):
            socket.default_value = launch_prep_clip.frost_at(bottom, top, fill(variant, f / FPS))
            socket.keyframe_insert("default_value", frame=f)

    pcol = common.collection("puffs")
    vapour = puffs.material("puff-vapour", density=1.6, noise_scale=1.8)
    jet = puffs.material("puff-jet", density=7.0)
    smoke = puffs.material("puff-smoke", density=3.0, white=(0.55, 0.52, 0.48), dark=(0.05, 0.045, 0.04))
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.3, 0.03))
    rnd = random.Random(21)
    wind = Vector((0.7, 0.25, 0.0))
    gone = (lambda t: t >= BURST) if variant == "failure" else (lambda t: False)
    r7_fx.skin_vapour(rest, pcol, vapour, n, lambda t: None if gone(t) else 0.75 + 0.25 * fill(variant, t), PATH[0][0])
    vs = vent_start(variant)
    r7_fx.vents(rest, pcol, vapour, n, lambda t: 0.0 if vs is None or t < vs or gone(t) else min(1.0, (t - vs) / 0.6))

    away = Vector((0.15, -1.0, 0)).normalized()
    across = Vector((-away.y, away.x, 0))
    for f in range(n + 1):
        t = f / FPS
        if not leaking(variant, t):
            continue
        strength = min(1.0, (t - LEAK) / 0.15)
        if variant == "glitch":
            strength *= max(0.0, min(1.0, (VALVE - t) / 0.2))
        for k in range(5):
            d = (away * 0.85 + across * rnd.uniform(-0.12, 0.12) + Vector((0, 0, rnd.uniform(0.0, 0.15)))).normalized()
            reach = 12.0 * strength * rnd.uniform(0.8, 1.1)
            sub = k / 5 / FPS
            puffs.emit(pcol, jet, f"leak-{f:03d}-{k}", f, range(f, n + 1),
                       lambda age, d=d, r=reach, sub=sub: _deck(COUPLING + d * (r * (1 - math.exp(-(age + sub) / 0.35)))
                                                               + Vector((0, 0, -0.5 * age * age)) + wind * 0.3 * age),
                       lambda age: 0.12 + 1.9 * math.sqrt(min(age, 1.6) / 1.6),
                       lambda age, s=strength: s * min(1.0, age / 0.03) * max(0.0, 0.85 * (1 - age / 1.6)))

    if variant == "failure":
        fb = int(round(BURST * FPS))
        r7_fx.pad_fire(COUPLING + Vector((0.5, -1.0, -0.6)), pcol, fire, n, int(round(IGNITE * FPS)), fb, rnd)
        r7_fx.break_up(root, r7_fx.Standing(lift), fb, n, common.collection("exhaust"), pcol, smoke, fire,
                       rise=0.9, blast_z=8.0)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    return root


def _deck(p):
    if p.z < 0.25:
        p = p.copy()
        p.z = 0.25
    return p


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in DURATION:
        path = CLIPS / f"{CLIP}-{v}.json"
        path.write_text(json.dumps(launch_prep_clip.sidecar(v), indent=1) + "\n", encoding="utf-8")
        print("wrote", path)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--sidecars" in argv:
        write_sidecars()
        sys.exit(0)
    variant = argv[0] if argv else "success"
    build(variant)
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / "sputnik-prep" / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=CLIP)
