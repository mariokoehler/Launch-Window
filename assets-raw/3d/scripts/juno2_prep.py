"""`juno2-launch-preparations`: Explorer's launch_prep_clip.py with the Juno II (Pioneer 4's rocket), as its own script for
render_parallel.py (shots/pioneer-4.md).

    blender -b --python assets-raw/3d/scripts/juno2_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ["LW_JUNO"] = "juno2"
os.environ["LW_CLIP"] = "juno2-launch-preparations"
sys.path.insert(0, str(HERE))
import pad_fx  # noqa: E402
from mathutils import Vector  # noqa: E402

import craft_models  # noqa: E402

pad_fx.VENT_AT = Vector((-1.3, -0.3, 13.9))       # the Jupiter's oxygen vent, near its tank's top, on its wider body
if craft_models.JUNO2_ON:                          # (the model's tank: its top at 10.24 m)
    pad_fx.VENT_AT = Vector((-1.36, -0.3, 10.0))
runpy.run_path(str(HERE / "launch_prep_clip.py"), run_name="__main__")
