"""`soyuz-transfer-cross` (#186; shots/soyuz.md): Soyuz 4 and 5's crossing, lk_crew.py's (the LOK to the LK: the same drawn timings)
between two 7K-OKs docked nose to nose: out of one orbital module's side hatch, along the outside, into the other's.

    blender -b --python assets-raw/3d/scripts/ok_cross.py -- <variant> [first last] [--still t] | --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "ok"
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import common  # noqa: E402
import lk_crew  # noqa: E402
import ranger_space as rs  # noqa: E402
import soyuz  # noqa: E402

CLIP = "soyuz-transfer-cross"


def soyuz_pair(col, name="pair"):
    """Two 7K-OKs nose to nose along +Z, the passive one's hatch named as lk_crew's LK hatch (`lk-hatch`)."""
    root = common.empty(name, col)
    a = soyuz.build(col, "ok", root, name="soyuz")[0]
    bpy.context.view_layer.update()
    nose = max((o.matrix_world @ Vector(c)).z for o in a.children_recursive if o.type == "MESH" and not o.hide_render
               for c in o.bound_box) - a.matrix_world.translation.z
    b = soyuz.build(col, "ok", root, name="sb")[0]
    hp = bpy.data.objects.get("sb-om-hatchpt")
    if hp is None:
        b.matrix_basis = Matrix.Translation((0, 0, 2 * nose)) @ Matrix.Rotation(math.pi, 4, "X")
        common.empty("lk-hatch", col, bpy.data.objects["sb-om"], (0.0, 1.2, 1.05))      # (the far side flipped: same side as ours)
        return root
    import craft_models                                   # the 7K-OK's model: the probe 0.25 m into the passive ship's drogue,
    bpy.context.view_layer.update()                       # both hatches open, the far one where its model's is
    nb = max((o.matrix_world @ Vector(c)).z for o in b.children_recursive if o.type == "MESH" and not o.hide_render
             for c in o.bound_box) - b.matrix_world.translation.z
    b.matrix_basis = Matrix.Translation((0, 0, nose + nb - 0.25)) @ Matrix.Rotation(math.pi, 4, "X")
    common.empty("lk-hatch", col, bpy.data.objects["sb-om"], tuple(hp.location))
    for nm in ("soyuz", "sb"):
        craft_models.soyuz7k_hatch(nm, 1.0)
    return root


lk_crew.pair = soyuz_pair
lk_crew.CLIPS_OF["to_lk"] = CLIP
if "--sidecars" in sys.argv:
    for v in ("success", "glitch", "failure"):
        (rs.CLIPS / f"{CLIP}-{v}.json").write_text(json.dumps(rs.drawn(CLIP, v), indent=1) + "\n", encoding="utf-8")
else:
    lk_crew.main("to_lk")
