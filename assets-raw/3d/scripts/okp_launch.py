"""`soyuz-launch`: sputnik_launch.py's clip with the Soyuz-L (the R-7 with the Block I, the LK under the Molniya's fairing; r7.py's "lk"
upper), as its own script for render_parallel.py (shots/lk.md).

    blender -b --python assets-raw/3d/scripts/lkp_launch.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_R7_UPPER"] = "soyuz"
os.environ["LW_CLIP"] = "soyuz-launch"
runpy.run_path(str(Path(__file__).resolve().parent / "sputnik_launch.py"), run_name="__main__")
