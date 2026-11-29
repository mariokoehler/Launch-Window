"""Sputnik 1's countdown (`sputnik-1-countdown`), three variants, as frames.

    blender -b --python assets-raw/3d/scripts/sputnik_countdown.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/sputnik_countdown.py -- --sidecars

The story (shots/sputnik-1.md, step 2): the count told by the pad emptying, no clock. Three shots,
cut:
1. up the core from beside a service mast: the mast's arms pull back from the rocket and the mast
   starts down;
2. the vents at the strap-ons' tops, pluming harder;
3. wide, the launch clip's own opening framing (the masts down, the rocket alone, venting), so the
   cut to the launch is a straight cut.
- glitch (a hold): the masts stop part-way down; everything waits, venting; then they go on.
- failure: in the wide shot, the engines light early and rough: puffs of fire in the opening, a
  hard start, and the pad explosion (`r7_fx.break_up`).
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
import countdown_clip  # noqa: E402
import launch_clip  # noqa: E402
import puffs  # noqa: E402
import r7_fx  # noqa: E402
import site1  # noqa: E402
import sputnik_launch  # noqa: E402

CLIP = os.environ.get("LW_CLIP", "sputnik-1-countdown")      # another R-7 mission's clip: vostok_pad.py
CLIPS = countdown_clip.CLIPS
FPS = 30
DURATION = {"success": 7.0, "glitch": 7.8, "failure": 7.6}
REVEAL = {"success": 5.0, "glitch": 3.9, "failure": 5.15}
MASTS = (0.5, 3.4)      # the masts start down, and take this long
HOLD = (3.4, 1.8)       # the glitch: at 3.4 s they stop (half a second before the reveal), for 1.8 s
EARLY, HARD = 5.0, 5.45
launch_clip.VOLUME_RANGE = (3.0, 220.0)

MAST = ((Vector((7.5, -15.5, 3.0)), Vector((0.5, -1.0, 16.0)), 30.0),
        (Vector((7.8, -16.0, 3.3)), Vector((1.5, -2.0, 15.0)), 32.0))
VENT = ((Vector((-9.0, -15.0, 10.0)), Vector((0.0, -1.9, 12.6)), 45.0),
        (Vector((-9.6, -15.4, 10.5)), Vector((0.0, -1.9, 12.6)), 47.0))
WIDE = ((sputnik_launch.CAM_AT.copy(), sputnik_launch.CAM_AIM.copy(), 40.0),
        (sputnik_launch.CAM_AT.copy(), sputnik_launch.CAM_AIM.copy(), 40.0))
SHOTS = {
    "success": [(0.0, MAST), (2.6, VENT), (4.6, WIDE)],
    "glitch": [(0.0, MAST), (2.6, VENT), (3.6, MAST), (5.8, WIDE)],
    "failure": [(0.0, MAST), (2.6, VENT), (4.6, WIDE)],
}


def build(variant):
    root, lift, cam = r7_fx.scene()
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(DURATION[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    countdown_clip.SHOTS = SHOTS
    countdown_clip.DURATION = DURATION
    countdown_clip.camera_shared(cam, variant, n)
    site1.lower_masts(site1.masts(), MASTS[0], MASTS[1], hold=HOLD if variant == "glitch" else None, n=n)

    rest = root.matrix_world.copy()
    pcol = common.collection("puffs")
    vapour = puffs.material("puff-vapour", density=1.6, noise_scale=1.8)
    blown = (lambda t: t >= HARD) if variant == "failure" else (lambda t: False)
    r7_fx.skin_vapour(rest, pcol, vapour, n, lambda t: None if blown(t) else 1.0, WIDE[0][0])
    r7_fx.skin_vapour(rest, pcol, vapour, n, lambda t: None if blown(t) else 1.0, VENT[0][0], seed=22,
                      name="r7-skin-near")
    r7_fx.vents(rest, pcol, vapour, n, lambda t: 0.0 if blown(t) else 1.0 + 0.35 * launch_clip.smooth((t - 2.6) / 1.5))
    if variant == "failure":
        early_start(root, lift, pcol, n)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    return root


def early_start(root, lift, pcol, n):
    """The engines light early and rough: the flames flicker in the opening, fire and smoke boil
    out round the rocket's foot, then the hard start blows the tail out."""
    col = common.collection("exhaust")
    exits = r7_fx.flames(col, length=6.0)
    light = bpy.data.lights.new("early-light", "POINT")
    light.color = (1.0, 0.45, 0.15)
    light.volume_factor = 0.2
    lo = bpy.data.objects.new("early-light", light)
    col.objects.link(lo)
    lo.location = (0, 0, lift - 1.0)
    rnd = random.Random(9)
    fe, fh = int(round(EARLY * FPS)), int(round(HARD * FPS))
    for f in range(n + 1):
        on = fe <= f < fh
        for block, es in exits.items():
            k = rnd.uniform(0.1, 1.0) if on and rnd.random() < 0.8 else 0.0
            for e in es:
                e.scale = (1.0, 1.0, max(k, 0.001))
                e.keyframe_insert("scale", frame=f)
                for c in e.children:
                    c.hide_render = k < 0.01
                    c.keyframe_insert("hide_render", frame=f)
        light.energy = 2.0e5 * (rnd.uniform(0.2, 1.0) if on else 0.0)
        light.keyframe_insert("energy", frame=f)
    smoke = puffs.material("puff-smoke", density=3.0, white=(0.55, 0.52, 0.48), dark=(0.05, 0.045, 0.04))
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.3, 0.03))
    for f in range(fe, fh + 6):
        for side in range(3):
            a = rnd.uniform(0, 2 * math.pi)
            d = Vector((math.cos(a), math.sin(a), 0.25)).normalized()
            puffs.emit(pcol, fire if side == 0 else smoke, f"early-{f:03d}-{side}", f, range(f, n + 1),
                       lambda age, d=d: Vector((0, 0, 0.8)) + d * (6.5 * (1 - math.exp(-age / 0.5))) + Vector((0, 0, 0.9 * age)),
                       lambda age: 0.7 + 1.9 * math.sqrt(min(age, 2.0) / 2.0),
                       lambda age: min(1.0, age / 0.06) * max(0.0, 0.8 * (1 - age / 2.4)),
                       (lambda age: min(0.8, age / 0.8)) if side == 0 else (lambda age: 0.55),
                       (lambda age: max(0.0, 1.0 - age / 0.5)) if side == 0 else None)
    r7_fx.break_up(root, r7_fx.Standing(lift), fh, n, col, pcol, smoke, fire, rise=0.9, blast_z=4.0)


def sidecar(variant):
    cues = [dict(at=0.0, sound="vent", loop=True), dict(at=0.15, sound="radio-guidance-internal"),
            dict(at=MASTS[0], sound="servo")]
    if variant == "glitch":
        cues.append(dict(at=REVEAL["glitch"] + 0.05, sound="radio-countdown-hold"))
        cues.append(dict(at=HOLD[0] + HOLD[1], sound="servo"))
    if variant == "failure":
        cues.append(dict(at=HARD, sound="explosion-debris"))
        cues.append(dict(at=HARD + 0.15, sound="radio-cutoff"))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=DURATION[variant], revealAt=REVEAL[variant], cues=cues)


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in DURATION:
        path = CLIPS / f"{CLIP}-{v}.json"
        path.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8")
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
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / "sputnik-countdown" / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=CLIP)
