"""Apollo's ascent (`apollo-ascent`): pegasus_ascent.py's (the Saturn I's climb, its staging and tower jettison) with the Saturn V
through apollo_pad.py's stand-ins: the S-IC falls away, the S-II's J-2s light (drawn as one flame *(five)*), the escape tower
goes; the cameras drawn back for a rocket twice as tall (shots/apollo.md).

    blender -b --python assets-raw/3d/scripts/apollo_ascent.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("LW_SAT_PREFIX", "apollo")      # ("gemini-da": the direct ascent's tests, saturn5.TOP)
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import apollo_pad  # noqa: E402  (its stand-ins installed in sat1_fx and pegasus_pad)
import common  # noqa: E402
saturn5 = apollo_pad.saturn5                          # (the Nova's with LW_SAT5_KIND=nova)


def _build(col):
    root = saturn5.build(col, name="sat1")
    bpy.data.objects["sat1-s1"].name = "sat1-s1-stage"
    upper = common.empty("sat1-s4-stage", col, root)      # the S-II and all above it: what goes on after the staging
    for nm in ("sat1-s2", "sat1-s4", "sat1-sla", "sat1-csm"):
        bpy.data.objects[nm].parent = upper
    j2 = bpy.data.objects["sat1-j2-0"]
    j2.name = "sat1-s4-chamber0"
    j2.hide_render = False
    if saturn5.craft_models.SATURN5_ON and j2.type == "MESH":   # (the model's own J-2: ours only the flame's anchor)
        j2.data = bpy.data.meshes.new("sat1-s4-chamber0-none")
    return root


apollo_pad.sat5.build = _build
apollo_pad.sat5.J2 = True
apollo_pad.sat5.HAS_LES = saturn5.TOP is None         # (the direct-ascent craft has no escape tower)

import pegasus_ascent  # noqa: E402

pegasus_ascent.saturn1 = apollo_pad.sat5
pegasus_ascent.MID = 66.0 if apollo_pad.S == 2.0 else 86.0        # (the upper stages' middle: the Nova's further up)
pegasus_ascent.CAM = tuple(v * apollo_pad.S if hasattr(v, "length") else v for v in pegasus_ascent.CAM)
pegasus_ascent.main()
