"""Vostok's later clips (`vostok-suborbital-flight`, `-reentry-trim`, `-retro-shutdown`, `-duration-level-i`, `-ii`,
`-rendezvous`): mercury_space.py's capsule clips (the same drawn timings) with the Vostok (its sphere and instrument
module, vostok_ship.py) through its CRAFT hook, and the retro-shutdown its own: the TDU burning and cut off (1.4 s).
Glitch: it cuts off late (2.8 s). Failure: it never cuts off. (shots/vostok.md)

    blender -b --python assets-raw/3d/scripts/vx_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/vostok_extra.py -- --sidecars
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402
import vostok_ship  # noqa: E402

FPS = 30


ms.RV_SIDE = 3.2                                          # (the joint flight's overshoot passes clear: the module 2.4 m across)
ms.RV_CAM = ((4.0, -20.0, 3.5), (4.5, 0.0, 0.6))         # (drawn back for the bigger craft: the first wholly in frame; the user, 2026-12-09)


def craft(col, name="vostok"):
    root, sphere, module = vostok_ship.build(col, name=name)
    return root


ms.CRAFT = craft
ms.JET_AT = Vector((0.75, 0.0, 0.9))
ms.CAM_SCALE = 1.9

SD_CUT = {"success": 1.4, "glitch": 2.8, "failure": None}


def build_shutdown(variant, n):
    def extra(cap, pcol, n):
        excol = common.collection("exhaust")
        noz = bpy.data.objects["vostok-tdu"]
        ex = common.empty("tdu-exit", excol, noz, (0, 0, -0.45))
        exhaust.flame(ex, excol, nozzle_r=0.28, length=4.0, name="tdu-flame")
        cut = SD_CUT[variant]
        for f in range(n + 1):
            t = f / FPS
            on = cut is None or t < cut
            rs.key_flame(ex, f, (1.0 + 0.05 * math.sin(f * 3.1)) if on else 0.0, 1.0)
    puffs = {"success": [1.4], "glitch": [2.8, 3.3], "failure": []}
    ms.orbit_clip(variant, n, ms.hold(ms.RETRO_M), puffs, extra=extra)


CLIPS_OF = {"suborbital": "vostok-suborbital-flight", "trim": "vostok-reentry-trim", "shutdown": "vostok-retro-shutdown",
            "duration1": "vostok-duration-level-i", "duration2": "vostok-duration-level-ii", "rendezvous": "vostok-rendezvous"}
if vostok_ship.VOSKHOD:                     # the Voskhod's (vh_*.py): the same clips by its names, its drawn timings
    CLIPS_OF = {k: c.replace("vostok-", "voskhod-") for k, c in CLIPS_OF.items() if k != "duration2"}
BUILD = {"suborbital": ms.build_suborbital, "trim": ms.build_trim, "shutdown": build_shutdown, "duration1": ms.build_duration,
         "duration2": ms.build_duration, "rendezvous": ms.build_rendezvous}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for clip in CLIPS_OF.values():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = rs.drawn(clip, v)
            if clip == CLIPS_OF["rendezvous"]:
                d["duration"] = ms.RV_D[v]                     # (mercury_space's slow approach and gentle stop: longer than drawn)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(rs.D(clip)[variant] * FPS))
    if which == "rendezvous":
        n = int(round(ms.RV_D[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    BUILD[which](variant, n)
    sc.frame_start, sc.frame_end = 0, n
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
