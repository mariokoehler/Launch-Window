"""bd_orbit.py for `lk-700-earth-orbit-tl` (shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/bdo_lk700.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_SOYUZ"] = "lk700"
os.environ["LW_BD_CLIP"] = "lk-700-earth-orbit-tl"
runpy.run_path(str(Path(__file__).resolve().parent / "bd_orbit.py"), run_name="__main__")
