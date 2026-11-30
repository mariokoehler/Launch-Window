"""`apollo-modules-separation` (#155; shots/apollo.md): vostok_flight.py's modules' separation (the Soyuz family's: the same drawn
timings) with Apollo's command module in front and the service module behind (apollo_space.py's CSM).

    blender -b --python assets-raw/3d/scripts/aps_sep.py -- <variant> [first last] [--still t] | --sidecars
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

import apollo_space  # noqa: E402
import common  # noqa: E402
import saturn5  # noqa: E402
import vostok_flight as vf  # noqa: E402

CLIP = "apollo-modules-separation"


def _sep_ship():
    """The CSM along +X: the command module in front, the service module (with its engine and quads) behind."""
    root = apollo_space.csm(common.collection("vostok", clear=False))
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
    bpy.context.view_layer.update()
    return root, bpy.data.objects["sat5-csm"], bpy.data.objects["apcsm-sm"], saturn5.SM[1] - saturn5.SM[0]


vf.SEP_SHIP = _sep_ship
c, d, side, b = vf.CLIPS_OF["separate"] if "separate" in vf.CLIPS_OF else vf.CLIPS_OF_ALL["separate"]


def _build(variant, n, shot):
    """vostok_flight's, the camera drawn back for the CSM (about twice the Vostok's length)."""
    b(variant, n, shot)
    from mathutils import Vector
    cam = bpy.context.scene.camera
    cam.animation_data_clear()
    loc, aim = Vector((5.5, -19.0, 3.4)), Vector((3.0, 0.0, 0.4))
    cam.location = loc
    cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()


vf.CLIPS_OF["separate"] = (CLIP, d, side, _build)
if "--sidecars" in sys.argv:
    for v in ("success", "glitch", "failure"):
        (vf.CLIPS / f"{CLIP}-{v}.json").write_text(json.dumps(side(v), indent=1) + "\n", encoding="utf-8")
else:
    vf.main("separate")
