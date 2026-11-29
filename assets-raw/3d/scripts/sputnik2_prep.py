"""`sputnik-2-launch-preparations`: sputnik_prep.py's clip with Sputnik 2's fairing on the R-7, as its own script for
render_parallel.py. The story is Sputnik 1's (shots/sputnik-2.md, steps 1-4).

    blender -b --python assets-raw/3d/scripts/sputnik2_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_R7_UPPER"] = "sputnik2"
os.environ["LW_CLIP"] = "sputnik-2-launch-preparations"
runpy.run_path(str(Path(__file__).resolve().parent / "sputnik_prep.py"), run_name="__main__")
