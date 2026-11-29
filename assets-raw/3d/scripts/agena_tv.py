"""The Agena target vehicle's deployment (`agena-deployment`, Gemini's docking flights): Ranger's (ranger_space.py) with the
Agena D's target docking adapter (a cone) under the shroud in place of the Ranger, so the shroud opens on the docking cone.
Its pad clips and ascent are the Atlas-Agena's (the look's rules: `atlas-agena-*`, `ranger-3-ascent`). (shots/gemini.md)

    blender -b --python assets-raw/3d/scripts/agena_tv.py -- <variant> [first last] [--still t] | --sidecars
"""
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import launch_clip  # noqa: E402
import ranger_space as rs  # noqa: E402

FPS = 30
CLIP = "agena-deployment"


def tda(col, parent):
    """The target docking adapter on the Agena's nose: a short cylinder, its cone and lights."""
    silver = common.material("tda-silver", (0.72, 0.72, 0.7), roughness=0.3, metallic=1.0)
    root = common.empty("tda", col, parent)
    common.mesh_object("tda-body", common.lathe([(0.0, 0.0), (0.76, 0.0), (0.7, 0.4), (0.55, 0.4), (0.35, 0.55), (0.6, 1.0), (0.62, 1.05),
                                                 (0.0, 1.05)], 48), col, silver, root, smooth_angle=30)
    return root


rs.PAYLOAD = dict(build=tda, root="tda", key_open=lambda f, u: None, shroud_r=None)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--sidecars" in argv:
        rs.CLIPS.mkdir(parents=True, exist_ok=True)
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{CLIP}-{v}.json"
            p.write_text(json.dumps(rs.deploy_sidecar(CLIP, v), indent=1) + "\n", encoding="utf-8")
            print("wrote", p)
        return
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(rs.D(CLIP)[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    rs.build_deploy(variant, n)
    sc.frame_start, sc.frame_end = 0, n
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / CLIP / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=CLIP)


main()
