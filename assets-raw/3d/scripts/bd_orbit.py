"""A Soyuz-family craft on the Block D in its parking orbit, before the injection (shots/soyuz.md): mercury_space.py's orbit
(the same drawn timings) with zond5_flight.py's orbit stack (the Block D and the craft; the third stage gone), the craft by
`LW_SOYUZ` and the clip by `LW_BD_CLIP`: `soyuz-l1-earth-orbit-stack`, `soyuz-lok-earth-orbit-stage`, `lk-700-earth-orbit-tl`.

    blender -b --python assets-raw/3d/scripts/bdo_<kind>.py -- <variant> [first last] [--still t] | --sidecars
"""
import json
import os
import sys
from pathlib import Path

KIND = os.environ.setdefault("LW_SOYUZ", "l1")
os.environ.setdefault("LW_PROTON", "lk700" if KIND == "lk700" else "l1")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

import common  # noqa: E402
import launch_clip  # noqa: E402
import mercury_space as ms  # noqa: E402
import proton  # noqa: E402
import ranger_space as rs  # noqa: E402
import zond5_flight as zf  # noqa: E402

FPS = 30
CLIP = os.environ["LW_BD_CLIP"]
if KIND == "lk700":
    zf.PAYLOAD_BUILD = lambda col, parent: __import__("lk700").build(col, parent, name="lk7")


def craft(col, name="bdstack"):
    """The stack along +Z (the Block D's base at the root), for mercury_space's attitudes."""
    root = zf.orbit_stack()
    for o in list(bpy.data.objects):
        if o.name.startswith("proton-s3") and o.type == "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    holder = common.empty(name, col)
    root.parent = holder
    root.matrix_parent_inverse = Matrix()
    root.matrix_basis = Matrix.Translation((0, 0, -proton.BLOCKD[0]))
    return holder


ms.CRAFT = craft
ms.CAM_SCALE = 3.8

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
    ms.build_orbit(variant, n)
    sc.frame_start, sc.frame_end = 0, n
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / CLIP / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=CLIP)
