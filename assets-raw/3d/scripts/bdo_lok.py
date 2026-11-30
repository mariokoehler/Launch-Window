"""bd_orbit.py for `soyuz-lok-earth-orbit-stage` (shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/bdo_lok.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_SOYUZ"] = "lok"
os.environ["LW_BD_CLIP"] = "soyuz-lok-earth-orbit-stage"
runpy.run_path(str(Path(__file__).resolve().parent / "bd_orbit.py"), run_name="__main__")
