"""`soyuz-deployment` (#171; shots/soyuz.md): the 7K-OK leaving the R-7's Block I, lk_space.py's deployment (the LK off its Block
I: the same drawn timings) with the 7K-OK in the LK's place, its panels unfolding once it is clear.

    blender -b --python assets-raw/3d/scripts/ok_deploy.py -- <variant> [first last] [--still t] | --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "ok"
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import launch_clip  # noqa: E402
import lk_space  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402
import soyuz  # noqa: E402

CLIP = "soyuz-deployment"
FPS = 30


def craft(col, name="soyuz"):
    return soyuz.build(col, "ok", name="soyuz")[0]


def build(variant, n):
    ms.CRAFT = craft
    lk_space.build_deploy(variant, n)
    go = {"success": lk_space.DP_PART, "glitch": lk_space.DP_RETRY, "failure": None}[variant]
    for p in soyuz.panels("soyuz"):                       # the panels open once it is clear (none in the failure)
        for f in range(n + 1):
            u = 0.0 if go is None else launch_clip.smooth((f / FPS - go - 0.6) / 1.2)
            p.rotation_euler.y = math.radians(90) * (1 - u)
            p.keyframe_insert("rotation_euler", frame=f)


if "--sidecars" in sys.argv:
    for v in ("success", "glitch", "failure"):
        (rs.CLIPS / f"{CLIP}-{v}.json").write_text(json.dumps(rs.drawn(CLIP, v), indent=1) + "\n", encoding="utf-8")
else:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(rs.D(CLIP)[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    build(variant, n)
    sc.frame_start, sc.frame_end = 0, n
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / CLIP / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=CLIP)
