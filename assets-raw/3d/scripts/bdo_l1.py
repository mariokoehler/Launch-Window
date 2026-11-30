"""bd_orbit.py for `soyuz-l1-earth-orbit-stack` (shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/bdo_l1.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_SOYUZ"] = "l1"
os.environ["LW_BD_CLIP"] = "soyuz-l1-earth-orbit-stack"
runpy.run_path(str(Path(__file__).resolve().parent / "bd_orbit.py"), run_name="__main__")
